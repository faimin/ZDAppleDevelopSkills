#!/usr/bin/env python3
"""在临时项目中验证可迁移性、真实格式化结果和文件范围保护。"""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

# 自测不在 skill 目录生成缓存，也不依赖 pytest 等外部测试包。
sys.dont_write_bytecode = True
import format_code


class PortableFormattingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.available = {}
        for kind in ("clang", "swift"):
            try:
                cls.available[kind] = format_code.locate_tool(kind, Path.cwd())
            except format_code.FormatError:
                cls.available[kind] = None

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-format-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve() / "项目 with spaces"
        self.root.mkdir()
        self.environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

    def require(self, *kinds):
        for kind in kinds:
            if not self.available[kind]:
                self.skipTest(f"真实工具不可用：{kind}")
            self.environment["SWIFTFORMAT" if kind == "swift" else "CLANG_FORMAT"] = self.available[kind]

    def source(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def invoke(self, mode, *files, extra=(), engine=None):
        return subprocess.run(
            [sys.executable, str(engine or Path(format_code.__file__)), mode,
             "--root", str(self.root), *extra, "--", *map(str, files)],
            cwd=self.temporary.name, env=self.environment, capture_output=True, text=True,
        )

    def assert_code(self, result, expected=0):
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)

    def test_empty_list_does_not_scan_or_require_tools(self):
        path = self.source("Unrelated.m", "void f(){a();b();}")
        self.environment.update(CLANG_FORMAT="/missing/clang", SWIFTFORMAT="/missing/swift")
        self.assert_code(self.invoke("format"))
        self.assertEqual(path.read_text(), "void f(){a();b();}")

    def test_explicit_files_spaces_and_only_required_dependency(self):
        self.require("clang")
        self.environment["SWIFTFORMAT"] = "/missing/unneeded-tool"
        target = self.source("Sources/A file $(touch SHOULD_NOT_EXIST).m", "void f(){a();b();}\n")
        untouched = self.source("Sources/Unrelated.m", "void g(){x();y();}")
        self.assert_code(self.invoke("format", target.relative_to(self.root), target))
        self.assertIn("    a();\n    b();", target.read_text())
        self.assertEqual(untouched.read_text(), "void g(){x();y();}")
        self.assertFalse((self.root / "SHOULD_NOT_EXIST").exists())
        self.assert_code(self.invoke("check", target))

    def test_check_is_read_only_and_detects_objc_style(self):
        self.require("clang")
        path = self.source("Dirty.m", "void f(){a();b();}\n")
        original = path.read_bytes()
        self.assert_code(self.invoke("check", path), 1)
        self.assertEqual(path.read_bytes(), original)

    def test_argument_separator_preserves_dash_prefixed_file_names(self):
        self.require("clang")
        path = self.source("--doctor.m", "void f(){a();b();}\n")
        self.assert_code(self.invoke("format", path.name))
        self.assertIn("\n    a();\n    b();", path.read_text())
        self.assert_code(self.invoke("check", path.name))

    def test_file_arguments_without_separator_work_with_root_option(self):
        self.require("clang")
        path = self.source("Example.m", "void f(){a();b();}\n")
        # 无分隔符时也允许选项与文件列表交错，兼容用户直接手写的命令。
        result = subprocess.run(
            [sys.executable, str(Path(format_code.__file__)), "format", "--root", str(self.root), str(path)],
            env=self.environment, capture_output=True, text=True,
        )
        self.assert_code(result)
        self.assertIn("\n    a();\n    b();", path.read_text())

    def test_excluded_dependency_directory_is_not_modified(self):
        path = self.source("Nested/Pods/Library.m", "void f(){a();b();}")
        self.environment["CLANG_FORMAT"] = "/missing/unneeded-tool"
        self.assert_code(self.invoke("format", path))
        self.assertEqual(path.read_text(), "void f(){a();b();}")

    def test_directory_missing_and_external_paths_are_rejected(self):
        outside = Path(self.temporary.name) / "Outside.m"
        outside.write_text("void f(){a();}")
        directory = self.root / "Directory.m"
        directory.mkdir()
        for path in (outside, directory, self.root / "Missing.m"):
            with self.subTest(path=path):
                self.assert_code(self.invoke("format", path), 2)
        self.assertEqual(outside.read_text(), "void f(){a();}")

    def test_symbolic_file_and_directory_are_rejected(self):
        source = self.source("Real.m", "void f(){a();}")
        linked_file = self.root / "Link.m"
        linked_file.symlink_to(source)
        real_directory = self.root / "Actual"
        real_directory.mkdir()
        linked_directory = self.root / "Linked"
        linked_directory.symlink_to(real_directory, target_is_directory=True)
        self.source("Actual/Inner.m", "void f(){a();}")
        self.assert_code(self.invoke("format", linked_file), 2)
        self.assert_code(self.invoke("format", linked_directory / "Inner.m"), 2)

    def test_nearest_project_config_and_explicit_override(self):
        self.require("clang")
        self.source(".clang-format", "BasedOnStyle: LLVM\nIndentWidth: 2\n")
        self.source("Nested/.clang-format", "BasedOnStyle: LLVM\nIndentWidth: 6\n")
        self.source("Custom.conf", "BasedOnStyle: LLVM\nIndentWidth: 8\n")
        text = "void f(){\na();\nb();\n}\n"
        outer = self.source("Outer.m", text)
        inner = self.source("Nested/Inner.m", text)
        self.assert_code(self.invoke("format", outer, inner))
        self.assertIn("\n  a();", outer.read_text())
        self.assertIn("\n      a();", inner.read_text())
        self.assert_code(self.invoke("format", inner, extra=("--clang-config", "Custom.conf")))
        self.assertIn("\n        a();", inner.read_text())

    def test_swift_native_split_preserves_raw_strings_and_comments(self):
        self.require("swift")
        self.environment["CLANG_FORMAT"] = "/missing/unneeded-tool"
        text = '// 中文说明：字符串与嵌套注释里的分号必须保留。\nfunc demo() {\nlet text = #"a;b"#; print(text) /* a;b /* c;d */ */; print("done")\n}\n'
        path = self.source("Example.swift", text)
        self.assert_code(self.invoke("check", path), 1)
        self.assertEqual(path.read_text(), text)
        self.assert_code(self.invoke("format", path))
        formatted = path.read_text()
        self.assertIn('#"a;b"#', formatted)
        self.assertIn('/* a;b /* c;d */ */', formatted)
        self.assertNotIn('; print', formatted)
        self.assert_code(self.invoke("check", path))
        self.assert_code(self.invoke("format", path))
        self.assertEqual(path.read_text(), formatted)

    def test_swift_project_configuration_is_not_overridden(self):
        self.require("swift")
        self.source(".swiftformat", "--rules semicolons\n--semicolons inline\n")
        path = self.source("Example.swift", 'print("a"); print("b")\n')
        self.assert_code(self.invoke("format", path))
        self.assertEqual(path.read_text(), 'print("a"); print("b")\n')
        self.assert_code(self.invoke("check", path))

    def test_swift_default_wraps_control_statement_bodies(self):
        self.require("swift")
        # 默认配置启用 if / guard / 循环体换行，单行控制体应拆成独立行。
        path = self.source(
            "Room.swift",
            "class Room {\n    init(observesRoomEvents: Bool, running: Bool) {\n        super.init()\n        if observesRoomEvents { setup() }\n        guard observesRoomEvents else { return }\n        while running { setup() }\n    }\n\n    func setup() {}\n}\n",
        )
        self.assert_code(self.invoke("check", path), 1)
        self.assert_code(self.invoke("format", path))
        formatted = path.read_text()
        self.assertIn("if observesRoomEvents {\n            setup()\n        }", formatted)
        self.assertIn("guard observesRoomEvents else {\n            return\n        }", formatted)
        self.assertIn("while running {\n            setup()\n        }", formatted)
        self.assertNotIn("if observesRoomEvents { setup() }", formatted)
        self.assertNotIn("guard observesRoomEvents else { return }", formatted)
        self.assertNotIn("while running { setup() }", formatted)
        self.assert_code(self.invoke("check", path))
        self.assert_code(self.invoke("format", path))
        self.assertEqual(path.read_text(), formatted)

    def test_full_swift_default_restores_cleanup_and_declaration_rules(self):
        self.require("swift")
        # 检查此前精简版没有的行为：重复 import、访问控制、类型简写、MARK 和 isEmpty。
        path = self.source("Example.swift", 'import Foundation\nimport Foundation\n\ninternal struct Example {\ninternal var values: Array<Int> = [1,2]\ninternal func empty() -> Bool { return values.count == 0 }\n}\n')
        original = path.read_bytes()
        self.assert_code(self.invoke("check", path), 1)
        self.assertEqual(path.read_bytes(), original)
        self.assert_code(self.invoke("format", path))
        formatted = path.read_text()
        self.assertEqual(formatted.count("import Foundation"), 1)
        self.assertNotIn("internal ", formatted)
        self.assertIn("values: [Int]", formatted)
        self.assertIn("// MARK: Properties", formatted)
        self.assertIn("// MARK: Functions", formatted)
        self.assertIn("values.isEmpty", formatted)
        self.assert_code(self.invoke("check", path))
        self.assert_code(self.invoke("format", path))
        self.assertEqual(path.read_text(), formatted)

    def test_full_clang_default_restores_comment_spacing_and_final_newline(self):
        self.require("clang")
        # 默认配置要求 `//` 后固定一个空格：缺了要补上，多了要删掉。
        path = self.source(
            "Example.m",
            "@implementation Example\n- (void)run {\n//comment\n\n//  extra-spaces\n\n//  注释\nif (ready) return;\n}\n@end",
        )
        self.assert_code(self.invoke("format", path))
        formatted = path.read_text()
        self.assertIn("// comment", formatted)
        self.assertIn("// extra-spaces", formatted)
        self.assertNotIn("//  extra-spaces", formatted)
        self.assertIn("// 注释", formatted)
        self.assertNotIn("//  注释", formatted)
        self.assertIn("@implementation Example\n\n", formatted)
        self.assertIn("\n\n@end\n", formatted)
        self.assert_code(self.invoke("check", path))

    def test_clang_default_does_not_wrap_overlong_lines(self):
        self.require("clang")
        # 默认 clang-format 关闭列宽上限，超过原 100 列的语句和注释应保持原行。
        long_call = '[self doSomethingWithFirstArgument:@"aaaaaaaaaaaaaaaaaaaaaaaa" secondArgument:@"bbbbbbbbbbbbbbbbbbbbbbbb" thirdArgument:@"cccccccccccccccccccccccc"];'
        long_comment = "// " + ("comment-token " * 12).strip()
        path = self.source(
            "LongLine.m",
            f"@implementation Example\n- (void)run {{\n    {long_call}\n    {long_comment}\n}}\n@end\n",
        )
        self.assertGreater(len(long_call), 100)
        self.assertGreater(len(long_comment), 100)
        self.assert_code(self.invoke("format", path))
        formatted = path.read_text()
        self.assertIn(long_call, formatted)
        self.assertIn(long_comment, formatted)
        self.assertTrue(any(line.strip() == long_call for line in formatted.splitlines()))
        self.assertTrue(any(line.strip() == long_comment for line in formatted.splitlines()))
        self.assert_code(self.invoke("check", path))

    def test_swift_default_does_not_wrap_overlong_lines(self):
        self.require("swift")
        # 默认 SwiftFormat 注释关闭 maxwidth，超过原 120 列的语句和注释应保持原行。
        long_call = 'let value = someVeryLongFunctionName(firstArgument: "aaaaaaaaaaaaaaaaaaaaaaaa", secondArgument: "bbbbbbbbbbbbbbbbbbbbbbbb", thirdArgument: "cccccccccccccccccccccccc")'
        long_comment = "// " + ("comment-token " * 12).strip()
        path = self.source(
            "LongLine.swift",
            f"func demo() {{\n    {long_call}\n    {long_comment}\n}}\n",
        )
        self.assertGreater(len(long_call), 120)
        self.assertGreater(len(long_comment), 120)
        self.assert_code(self.invoke("format", path))
        formatted = path.read_text()
        self.assertIn(long_call, formatted)
        self.assertIn(long_comment, formatted)
        self.assertTrue(any(line.strip() == long_call for line in formatted.splitlines()))
        self.assertTrue(any(line.strip() == long_comment for line in formatted.splitlines()))
        self.assert_code(self.invoke("check", path))

    def test_bundled_swift_exclusions_apply_to_target_project(self):
        self.require("swift")
        # 默认配置从全局目录读取，排除规则仍须针对调用项目而非 skill 的 assets。
        for name in ("fastlane/Ignored.swift", "Feature/UNTESTED_TODO/Ignored.swift"):
            with self.subTest(path=name):
                path = self.source(name, 'print("a"); print("b")\n')
                original = path.read_bytes()
                self.assert_code(self.invoke("format", path))
                self.assertEqual(path.read_bytes(), original)
                self.assert_code(self.invoke("check", path))

    def test_swift_project_config_can_override_bundled_exclusions(self):
        self.require("swift")
        self.source(".swiftformat", "--rules semicolons\n--semicolons never\n")
        path = self.source("fastlane/Included.swift", 'print("a"); print("b")\n')
        self.assert_code(self.invoke("format", path))
        self.assertEqual(path.read_text(), 'print("a")\nprint("b")\n')
        self.assert_code(self.invoke("check", path))

    def test_swift_config_exclusion_is_respected(self):
        self.require("swift")
        self.source(".swiftformat", "--rules semicolons\n--semicolons never\n--exclude Ignored.swift\n")
        path = self.source("Ignored.swift", 'print("a"); print("b")\n')
        original = path.read_bytes()
        self.assert_code(self.invoke("format", path))
        self.assertEqual(path.read_bytes(), original)
        self.assert_code(self.invoke("check", path))

    def test_formatter_failure_does_not_write_prepared_results(self):
        self.require("clang")
        objc = self.source("First.m", "void f(){a();b();}\n")
        swift = self.source("Second.swift", 'print("a"); print("b")\n')
        original = objc.read_bytes()
        failing_tool = self.source("broken-swiftformat", f'#!{sys.executable}\nimport sys\nprint("deliberate tool failure", file=sys.stderr)\nsys.exit(42)\n')
        failing_tool.chmod(0o755)
        self.environment["SWIFTFORMAT"] = str(failing_tool)
        result = self.invoke("format", objc, swift)
        self.assert_code(result, 2)
        self.assertIn("deliberate tool failure", result.stderr)
        self.assertEqual(objc.read_bytes(), original)

    def test_invalid_configuration_does_not_change_source(self):
        self.require("clang")
        self.source(".clang-format", "DefinitelyNotAnOption: true\n")
        path = self.source("Example.m", "void f(){a();b();}\n")
        original = path.read_bytes()
        self.assert_code(self.invoke("format", path), 2)
        self.assertEqual(path.read_bytes(), original)

    def test_clang_ignore_does_not_empty_excluded_files(self):
        self.require("clang")
        self.source(".clang-format-ignore", "Ignored.m\n")
        path = self.source("Ignored.m", "void f(){a();b();}\n")
        original = path.read_bytes()
        self.assert_code(self.invoke("format", path))
        self.assertEqual(path.read_bytes(), original)
        self.assert_code(self.invoke("check", path))

    def test_objc_header_and_objcpp_are_supported(self):
        self.require("clang")
        header = self.source("Example.h", "void f(int x);\n")
        # 同一文件混用模板、lambda 和 Objective-C 消息，验证真实 Objective-C++ 输入。
        objcpp = self.source("Example.mm", '#include <vector>\nvoid f(int x){std::vector<int> values{1,2};auto size=[&](){return values.size();};id value=@"hello";[value description];if(x) return;}\n')
        self.assert_code(self.invoke("format", header, objcpp))
        self.assertIn("if (x) {\n", objcpp.read_text())
        self.assertIn("std::vector<int>", objcpp.read_text())
        self.assertIn('[value description];', objcpp.read_text())
        self.assert_code(self.invoke("check", header, objcpp))

    def test_missing_required_tool_skips_format_and_check_without_changes(self):
        path = self.source("Example.m", "void f(){a();b();}\n")
        original = path.read_bytes()
        self.environment["CLANG_FORMAT"] = "/missing/required-tool"
        for mode in ("format", "check"):
            result = self.invoke(mode, path)
            self.assert_code(result)
            self.assertIn("跳过", result.stdout)
            self.assertNotIn("风格检查通过", result.stdout)
        self.assertEqual(path.read_bytes(), original)

    def fake_swiftformat(self, version, name="old-swiftformat"):
        # 伪造可执行 SwiftFormat：只回报指定版本，格式化时原样回写，便于观察是否被版本门槛拦住。
        tool = self.source(
            name,
            "#!{python}\n"
            "import sys\n"
            "from pathlib import Path\n"
            "args = sys.argv[1:]\n"
            "if '--version' in args:\n"
            "    print({version!r})\n"
            "    raise SystemExit(0)\n"
            "if '--output' in args:\n"
            "    source = Path(args[0])\n"
            "    Path(args[args.index('--output') + 1]).write_bytes(source.read_bytes())\n"
            "raise SystemExit(0)\n".format(python=sys.executable, version=version),
        )
        tool.chmod(0o755)
        return tool

    def test_old_swiftformat_skips_bundled_default_without_changes(self):
        self.require("clang")
        objc = self.source("Example.mm", "void f(){a();b();}\n")
        swift = self.source("Example.swift", 'print("a"); print("b")\n')
        original = swift.read_bytes()
        self.environment["SWIFTFORMAT"] = str(self.fake_swiftformat("0.61.0"))
        result = self.invoke("format", objc, swift)
        self.assert_code(result)
        self.assertIn("低于默认配置要求的 0.64.0", result.stdout)
        self.assertIn("因运行环境跳过 1 个", result.stdout)
        self.assertNotIn("风格检查通过", result.stdout)
        self.assertIn("\n    a();\n    b();", objc.read_text())
        self.assertEqual(swift.read_bytes(), original)
        check = self.invoke("check", objc, swift)
        self.assert_code(check)
        self.assertNotIn("风格检查通过", check.stdout)
        doctor = self.invoke("format", swift, extra=("--doctor",))
        self.assert_code(doctor)
        self.assertIn("当前 0.61.0 不满足", doctor.stdout)

    def test_old_swiftformat_still_runs_project_configuration(self):
        # 项目自带配置不受默认 0.64 门槛限制，旧版本也要按项目规则执行。
        self.source(".swiftformat", "--rules semicolons\n--semicolons never\n")
        path = self.source("Example.swift", 'print("a"); print("b")\n')
        self.environment["SWIFTFORMAT"] = str(self.fake_swiftformat("0.61.0", "project-swiftformat"))
        result = self.invoke("format", path)
        self.assert_code(result)
        self.assertNotIn("低于默认配置要求的 0.64.0", result.stdout)
        self.assertIn("format: Example.swift", result.stdout)

    def test_missing_swiftformat_keeps_swift_and_formats_objcpp(self):
        self.require("clang")
        objcpp = self.source("Example.mm", "void f(){a();b();}\n")
        swift = self.source("Example.swift", 'print("a"); print("b")\n')
        original = swift.read_bytes()
        self.environment["SWIFTFORMAT"] = "/missing/swiftformat"
        result = self.invoke("format", objcpp, swift)
        self.assert_code(result)
        self.assertIn("因运行环境跳过 1 个", result.stdout)
        self.assertIn("\n    a();\n    b();", objcpp.read_text())
        self.assertEqual(swift.read_bytes(), original)
        result = self.invoke("check", objcpp, swift)
        self.assert_code(result)
        self.assertNotIn("风格检查通过", result.stdout)

    def test_missing_clang_does_not_prevent_swift_formatting(self):
        self.require("swift")
        objcpp = self.source("Example.mm", "void f(){a();b();}\n")
        swift = self.source("Example.swift", 'print("a"); print("b")\n')
        original = objcpp.read_bytes()
        self.environment["CLANG_FORMAT"] = "/missing/clang-format"
        self.assert_code(self.invoke("format", objcpp, swift))
        self.assertEqual(objcpp.read_bytes(), original)
        self.assertNotIn('; print', swift.read_text())

    def test_partial_skip_does_not_hide_real_style_violation(self):
        self.require("clang")
        objcpp = self.source("Example.mm", "void f(){a();b();}\n")
        swift = self.source("Example.swift", 'print("a"); print("b")\n')
        self.environment["SWIFTFORMAT"] = "/missing/swiftformat"
        self.assert_code(self.invoke("check", objcpp, swift), 1)

    def test_both_missing_tools_and_doctor_skip_without_modification(self):
        objc = self.source("Example.m", "void f(){a();b();}\n")
        swift = self.source("Example.swift", 'print("a"); print("b")\n')
        self.environment.update(CLANG_FORMAT="/missing/clang", SWIFTFORMAT="/missing/swift")
        originals = (objc.read_bytes(), swift.read_bytes())
        result = self.invoke("format", objc, swift)
        self.assert_code(result)
        self.assertIn("全部目标因缺少运行环境跳过", result.stdout)
        self.assertEqual((objc.read_bytes(), swift.read_bytes()), originals)
        self.assert_code(self.invoke("format", extra=("--doctor",)))

    def test_tool_with_missing_interpreter_is_skipped(self):
        path = self.source("Example.mm", "void f(){a();b();}\n")
        original = path.read_bytes()
        tool = self.source("unavailable-runtime", "#!/missing/tool-interpreter\n")
        tool.chmod(0o755)
        self.environment["CLANG_FORMAT"] = str(tool)
        for mode in ("format", "check"):
            result = self.invoke(mode, path)
            self.assert_code(result)
            self.assertIn("跳过", result.stdout)
            self.assertNotIn("风格检查通过", result.stdout)
        self.assertEqual(path.read_bytes(), original)

    def test_shell_entrypoints_skip_missing_or_unsupported_python(self):
        shell = shutil.which("sh")
        if not shell:
            self.skipTest("没有可用 POSIX shell")
        path = self.source("Example.mm", "void f(){a();b();}\n")
        original = path.read_bytes()
        # 用返回失败的解释器模拟版本探测不通过，不依赖安装旧版 Python。
        unsupported = self.source("old-python", f'#!{sys.executable}\nimport sys\nsys.exit(1)\n')
        unsupported.chmod(0o755)
        for python in ("/missing/python3", str(unsupported)):
            self.environment["PYTHON3"] = python
            for name in ("format.sh", "check_style.sh"):
                with self.subTest(python=python, script=name):
                    result = subprocess.run(
                        [shell, str(format_code.SKILL_ROOT / "scripts" / name), "--root", str(self.root), "--", str(path)],
                        env=self.environment, capture_output=True, text=True,
                    )
                    self.assert_code(result)
                    self.assertIn("跳过：Python 3.8+ 运行环境不可用", result.stdout)
        self.assertEqual(path.read_bytes(), original)

    def test_swift_parse_error_does_not_change_source(self):
        self.require("swift")
        path = self.source("Broken.swift", "func broken( {\n")
        original = path.read_bytes()
        self.assert_code(self.invoke("format", path), 2)
        self.assertEqual(path.read_bytes(), original)

    def test_skill_can_be_relocated_and_posix_entrypoints_work(self):
        self.require("clang")
        shell = shutil.which("sh")
        if not shell:
            self.skipTest("没有可用 POSIX shell")
        destination = Path(self.temporary.name) / "moved skill"
        shutil.copytree(format_code.SKILL_ROOT, destination, ignore=shutil.ignore_patterns("__pycache__"))
        path = self.source("Example.m", "void f(){a();b();}\n")
        for script in ("format.sh", "check_style.sh"):
            result = subprocess.run(
                [shell, str(destination / "scripts" / script), "--root", str(self.root), "--", str(path)],
                cwd=self.temporary.name, env=self.environment, capture_output=True, text=True,
            )
            self.assert_code(result)
            self.assertIn(str(destination / "assets" / "default.clang-format"), result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
