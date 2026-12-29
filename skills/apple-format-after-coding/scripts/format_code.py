#!/usr/bin/env python3
"""可独立迁移的 Objective-C / Objective-C++ / Swift 格式化与只读检查入口。"""

import argparse
import difflib
import errno
import os
from pathlib import Path
import re
import shutil
import shlex
import subprocess
import sys
import tempfile


SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SWIFTFORMAT = SKILL_ROOT / "assets" / "default.swiftformat"
# 内置 Swift 规则含 nestedIf 等 0.64 才提供的能力，低于此版本不能套用默认配置。
MIN_SWIFTFORMAT_VERSION = (0, 64, 0)
EXTENSIONS = {".m", ".mm", ".h", ".swift"}
# 只排除通用依赖和构建目录，不包含任何业务项目前缀或命名规则。
EXCLUDED_PARTS = {
    ".git", ".build", ".swiftpm", "pods", "carthage", "vendor",
    "node_modules", "build", "deriveddata",
}


class FormatError(Exception):
    """将路径、配置和格式化错误统一转换成明确的非零退出。"""


class MissingRuntime(FormatError):
    """缺少可执行工具或其解释器时跳过，不阻塞其他语言的处理。"""


def run(command, root):
    """所有外部参数以数组传递，避免路径中的空格或命令字符被解释。"""
    try:
        return subprocess.run(command, cwd=root, capture_output=True)
    except OSError as error:
        if error.errno in {errno.ENOENT, errno.ENOEXEC, errno.EACCES}:
            raise MissingRuntime(f"无法运行 {command[0]}：{error}") from error
        raise FormatError(f"无法执行 {command[0]}：{error}") from error


def project_root(value):
    """默认定位当前 Git 项目；普通目录也可以独立使用。"""
    if value:
        root = Path(value).expanduser().resolve()
    else:
        root = Path.cwd().resolve()
        if shutil.which("git"):
            result = run(["git", "rev-parse", "--show-toplevel"], root)
            if result.returncode == 0:
                root = Path(os.fsdecode(result.stdout).strip()).resolve()
    if not root.is_dir():
        raise FormatError(f"项目根目录不存在：{root}")
    return root


def collect_files(values, root):
    """仅接受显式文件，不递归扫描，不追踪符号链接或越过项目边界。"""
    files = []
    seen = set()
    for value in values:
        candidate = Path(value).expanduser()
        candidate = Path(os.path.abspath(candidate if candidate.is_absolute() else root / candidate))
        try:
            relative = candidate.relative_to(root)
        except ValueError as error:
            raise FormatError(f"文件超出项目根目录：{value}") from error
        if any(part.lower() in EXCLUDED_PARTS for part in relative.parts):
            print(f"跳过依赖或构建目录：{relative}")
            continue
        if candidate.suffix not in EXTENSIONS:
            print(f"跳过不支持的扩展名：{relative}")
            continue
        # 同时拒绝文件自身和中间目录的符号链接，避免修改链接目标。
        if any(part.is_symlink() for part in [candidate, *candidate.parents] if part != root and root in part.parents):
            raise FormatError(f"不处理符号链接路径：{relative}")
        if not candidate.is_file():
            raise FormatError(f"不是现存文件，请排除已删除文件或目录：{relative}")
        if candidate not in seen:
            seen.add(candidate)
            files.append(candidate)
    return files


def locate_tool(kind, root):
    """只查找当前文件类型需要的工具；环境变量可覆盖工具路径。"""
    variable = "SWIFTFORMAT" if kind == "swift" else "CLANG_FORMAT"
    override = os.environ.get(variable)
    name = "swiftformat" if kind == "swift" else "clang-format"
    if override:
        resolved = shutil.which(os.path.expanduser(override))
        if not resolved:
            raise MissingRuntime(f"{variable} 指向不存在或不可执行的工具：{override}")
        return resolved
    resolved = shutil.which(name)
    if resolved:
        return resolved
    if kind == "clang" and shutil.which("xcrun"):
        result = run(["xcrun", "--find", name], root)
        if result.returncode == 0:
            resolved = shutil.which(os.fsdecode(result.stdout).strip())
            if resolved:
                return resolved
    # 兼容常见 macOS 安装位置，但不依赖某个用户或 Xcode 安装路径。
    candidates = [Path("/opt/homebrew/bin") / name, Path("/usr/local/bin") / name]
    if kind == "swift":
        candidates.append(Path.home() / ".local/share/mise/installs/swiftformat/latest/swiftformat")
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    raise MissingRuntime(f"缺少 {name}")


def explicit_config(value, root):
    """配置参数相对项目根目录解析；拼写错误不能悄悄回退为默认配置。"""
    if not value:
        return None
    path = Path(value).expanduser()
    path = (path if path.is_absolute() else root / path).resolve()
    if not path.is_file():
        raise FormatError(f"配置文件不存在：{path}")
    return path


def config_for(path, kind, root, override):
    """按文件查找最近的项目配置，搜索范围止于项目根目录。"""
    if override:
        return override
    names = (".swiftformat",) if kind == "swift" else (".clang-format", "_clang-format")
    directory = path.parent
    while True:
        for name in names:
            candidate = directory / name
            if candidate.is_file():
                return candidate
        if directory == root:
            break
        directory = directory.parent
    return DEFAULT_SWIFTFORMAT if kind == "swift" else SKILL_ROOT / "assets" / "default.clang-format"


def uses_bundled_swift_default(config):
    """只有内置默认配置才强制 0.64+；项目配置继续按自身声明执行。"""
    return Path(config).resolve() == DEFAULT_SWIFTFORMAT.resolve()


def parse_tool_version(text):
    """从工具 --version 输出里取出第一段数字版本，例如 0.64.8。"""
    match = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text)
    if not match:
        return None
    return tuple(int(part or 0) for part in match.groups())


def probe_tool_version(tool, root):
    """读取格式化器版本。命令失败视为工具执行错误；成功但解析不到版本时返回空。"""
    result = run([tool, "--version"], root)
    output = (result.stdout + result.stderr).decode("utf-8", errors="replace")
    if result.returncode:
        show_diagnostics(result)
        raise FormatError(f"工具版本检查失败：{tool}")
    return parse_tool_version(output), output.strip()


def bundled_swift_version_ok(version):
    """默认配置要求 SwiftFormat 达到 0.64.0。"""
    return version is not None and version >= MIN_SWIFTFORMAT_VERSION


def tool_command(tool, path, kind, config, root, output=None, lint=False):
    """复用格式化器原生解析能力，避免自制正则拆坏字符串与注释。"""
    if kind == "clang":
        return [tool, f"--style=file:{config}", str(path)]
    # 相对配置路径让 SwiftFormat 按工作目录解析排除规则，避免 macOS
    # /var 与 /private/var 的路径别名导致配置中的 exclude 失效。
    command = [tool, str(path), "--config", os.path.relpath(config, root), "--cache", "ignore"]
    if uses_bundled_swift_default(config):
        # 内置配置位于 skill 目录，其相对排除路径须以目标项目为基准。
        # 读取原配置中的排除值交给 SwiftFormat 原生匹配，不复制或改写规则。
        for line in config.read_text(encoding="utf-8").splitlines():
            if line.lstrip().startswith("--exclude"):
                tokens = shlex.split(line, comments=True)
                if tokens and tokens[0] == "--exclude":
                    command.extend(tokens)
    if lint:
        command.append("--lint")
    elif output is not None:
        command.extend(["--output", str(output)])
    return command


def show_diagnostics(result):
    """保留工具诊断与警告，不吞掉无法解析源码或配置的错误。"""
    if result.stderr:
        print(result.stderr.decode("utf-8", errors="replace"), end="", file=sys.stderr)


def process(args):
    root = project_root(args.root)
    files = collect_files(args.files, root)
    if not files and not args.doctor:
        print("没有显式指定可处理的源码文件，未执行格式化或检查。")
        return 0
    kinds = {"swift" if path.suffix == ".swift" else "clang" for path in files}
    if args.doctor and not kinds:
        kinds = {"swift", "clang"}
    tools = {}
    skipped_kinds = set()
    # 缺少一种工具只跳过对应文件，其他有环境的语言继续处理。
    for kind in sorted(kinds):
        try:
            tools[kind] = locate_tool(kind, root)
        except MissingRuntime as error:
            skipped_kinds.add(kind)
            print(f"跳过 {kind}：{error}；未执行格式化或检查。")
    if not tools:
        print("全部目标因缺少运行环境跳过；未执行格式化或检查。")
        return 0
    overrides = {
        "clang": explicit_config(args.clang_config, root),
        "swift": explicit_config(args.swift_config, root),
    }
    swift_version = None
    swift_version_text = ""
    if "swift" in tools:
        try:
            swift_version, swift_version_text = probe_tool_version(tools["swift"], root)
        except MissingRuntime as error:
            skipped_kinds.add("swift")
            print(f"跳过 swift：{error}；未执行格式化或检查。")
    if args.doctor:
        for kind, tool in tools.items():
            if kind in skipped_kinds:
                continue
            try:
                result = run([tool, "--version"], root)
            except MissingRuntime as error:
                skipped_kinds.add(kind)
                print(f"跳过 {kind}：{error}；未完成环境检查。")
                continue
            show_diagnostics(result)
            if result.returncode:
                raise FormatError(f"工具版本检查失败：{tool}")
            print(f"{kind}: {tool}\n{result.stdout.decode('utf-8', errors='replace').strip()}")
            if kind == "swift":
                current = swift_version_text or "未知"
                if bundled_swift_version_ok(swift_version):
                    print("默认 Swift 配置要求 SwiftFormat 0.64.0+：满足")
                else:
                    print(f"默认 Swift 配置要求 SwiftFormat 0.64.0+：当前 {current} 不满足；使用默认配置的 Swift 文件将跳过")
        for path in files:
            kind = "swift" if path.suffix == ".swift" else "clang"
            if kind in skipped_kinds:
                print(f"跳过文件：{path.relative_to(root)}（运行环境不可用）")
                continue
            config = config_for(path, kind, root, overrides[kind])
            if kind == "swift" and uses_bundled_swift_default(config) and not bundled_swift_version_ok(swift_version):
                print(f"跳过文件：{path.relative_to(root)}（SwiftFormat 版本低于默认配置要求）")
                continue
            print(f"配置 {path.relative_to(root)}: {config}")
        return 0

    pending = []
    violations = set()
    skipped_paths = set()
    version_skip_announced = False
    # 先为所有目标生成结果；任一工具失败时，尚未写入任何源文件。
    # 临时目录前缀跟 skill 目录名一致，便于排查残留文件。
    with tempfile.TemporaryDirectory(prefix="apple-format-after-coding-") as temporary:
        for index, path in enumerate(files):
            kind = "swift" if path.suffix == ".swift" else "clang"
            if kind in skipped_kinds:
                skipped_paths.add(path)
                print(f"跳过文件：{path.relative_to(root)}（运行环境不可用）")
                continue
            config = config_for(path, kind, root, overrides[kind])
            # 仅内置默认配置检查 0.64+；项目配置不额外抬高版本门槛。
            if kind == "swift" and uses_bundled_swift_default(config) and not bundled_swift_version_ok(swift_version):
                skipped_paths.add(path)
                if not version_skip_announced:
                    current = swift_version_text or "未知"
                    if swift_version is None:
                        print(f"跳过 swift：无法确认 SwiftFormat 版本是否满足默认配置要求的 0.64.0（当前输出：{current}）；未执行格式化或检查。")
                    else:
                        print(f"跳过 swift：SwiftFormat {current} 低于默认配置要求的 0.64.0；未执行格式化或检查。")
                    version_skip_announced = True
                print(f"跳过文件：{path.relative_to(root)}（SwiftFormat 版本低于默认配置要求）")
                continue
            print(f"{args.mode}: {path.relative_to(root)} [配置: {config}]")
            original = path.read_bytes()
            output = Path(temporary) / f"{index}.swift"
            try:
                result = run(tool_command(tools[kind], path, kind, config, root, output, args.mode == "check"), root)
            except MissingRuntime as error:
                # 工具存在但其解释器缺失时，同样跳过该语言，丢弃尚未写入的结果。
                skipped_kinds.add(kind)
                pending = [item for item in pending if ("swift" if item[0].suffix == ".swift" else "clang") != kind]
                violations.discard(kind)
                skipped_paths.update(
                    item for item in files
                    if ("swift" if item.suffix == ".swift" else "clang") == kind
                )
                print(f"跳过 {kind}：{error}；未执行格式化或检查。")
                continue
            show_diagnostics(result)
            if kind == "swift" and args.mode == "check":
                if result.stdout:
                    print(result.stdout.decode("utf-8", errors="replace"), end="")
                if result.returncode == 1:
                    violations.add(kind)
                elif result.returncode:
                    raise FormatError(f"SwiftFormat 检查失败：{path}")
                continue
            if result.returncode:
                raise FormatError(f"格式化器执行失败（退出码 {result.returncode}）：{path}")
            if kind == "swift" and not output.exists():
                print(f"跳过工具配置排除的文件：{path.relative_to(root)}")
                continue
            formatted = output.read_bytes() if kind == "swift" else result.stdout
            # clang-format 忽略 .clang-format-ignore 中的文件时返回成功和空输出。
            # 非空输入对应空输出不能直接写回，否则会清空被排除的源码。
            if kind == "clang" and original and not formatted:
                print(f"跳过工具配置排除或未输出结果的文件：{path.relative_to(root)}")
                continue
            if formatted == original:
                continue
            if args.mode == "check":
                violations.add(kind)
                diff = difflib.unified_diff(
                    original.decode("utf-8", errors="replace").splitlines(keepends=True),
                    formatted.decode("utf-8", errors="replace").splitlines(keepends=True),
                    fromfile=str(path.relative_to(root)), tofile="格式化结果",
                )
                sys.stdout.writelines(diff)
            else:
                pending.append((path, original, formatted))

    # 格式化运行期间若有人编辑目标文件，停止而不是覆盖新内容。
    for path, original, _ in pending:
        if path.read_bytes() != original:
            raise FormatError(f"检测到并发修改，未写入格式化结果：{path}")
    for path, _, formatted in pending:
        # 原文件写入可保留权限、扩展属性及硬链接语义；不修改暂存区。
        path.write_bytes(formatted)
    if violations:
        print("风格检查未通过；源文件未修改。")
        return 1
    skipped = len(skipped_paths)
    if skipped:
        # 返回 0 表示允许主任务继续，不代表被跳过的文件通过检查。
        print(f"处理结束：目标 {len(files)} 个，因运行环境跳过 {skipped} 个，写入 {len(pending)} 个文件；跳过项未检查。")
    else:
        print(f"{'格式化完成' if args.mode == 'format' else '风格检查通过'}：目标 {len(files)} 个，写入 {len(pending)} 个文件。")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("format", "check"))
    parser.add_argument("--root", help="项目根目录；默认当前 Git 根目录或当前目录")
    parser.add_argument("--clang-config", help="显式指定 clang-format 配置")
    parser.add_argument("--swift-config", help="显式指定 SwiftFormat 配置")
    parser.add_argument("--doctor", action="store_true", help="只检查工具、版本及目标文件的配置来源")
    parser.add_argument("files", nargs="*", help="相对项目根目录或绝对路径；不接受目录")
    # 兼容不同 Python 版本对可变位置参数与选项交错的处理；
    # 显式拆出 -- 后的路径，确保以短横线开头的文件名不会被当成选项。
    arguments = sys.argv[1:]
    if "--" in arguments:
        separator = arguments.index("--")
        args = parser.parse_intermixed_args(arguments[:separator])
        args.files.extend(arguments[separator + 1:])
    else:
        args = parser.parse_intermixed_args(arguments)
    try:
        return process(args)
    except (FormatError, OSError) as error:
        print(f"错误：{error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
