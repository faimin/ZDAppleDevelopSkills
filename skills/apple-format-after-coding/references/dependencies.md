# 运行依赖与迁移

整个 `apple-format-after-coding/` 目录可以复制到其他机器的全局 skills 目录；自带 POSIX shell 入口、Python 实现、两份默认配置和自测脚本。资源通过脚本位置解析，不依赖安装路径、当前仓库或 Git。

## 外部工具

可执行文件随操作系统、处理器架构及项目版本要求变化，因此不打包当前机器的二进制文件，也不复制 Homebrew、mise 或 Xcode 安装目录。仅使用目标机器已有的下列工具；缺失时跳过对应步骤，不安装、不请求安装确认。

| 工具 | 使用条件 | 查找与覆盖方式 |
| --- | --- | --- |
| POSIX shell | 调用 `.sh` 入口 | 系统 `sh`；不要求 Bash。无可用 shell 时直接跳过 |
| Python 3.8+ | 所有格式化和检查 | 默认 `python3`；入口支持 `PYTHON3=/absolute/path/python3` |
| clang-format | 处理 Objective-C `.m`、Objective-C++ `.mm` 和头文件 `.h` | `CLANG_FORMAT` → `PATH` → `xcrun --find` → 常见 Homebrew 路径 |
| SwiftFormat | 处理 `.swift`；使用内置默认配置时需 **0.64.0+** | `SWIFTFORMAT` → `PATH` → 常见 Homebrew 或 mise 路径 |
| Git | 可选，推断当前项目根目录和复查 diff | `PATH`；无 Git 时当前目录作为默认根目录，也可显式传 `--root` |

Python 实现仅使用标准库，不需要 `pip install`。RTK、Node.js、CocoaPods、Swift 编译器都不是脚本本身的必需依赖。

`CLANG_FORMAT`、`SWIFTFORMAT`、`PYTHON3` 只能指定一个可执行文件路径或命令名，不能包含额外命令行参数。格式化配置分别通过 `--clang-config`、`--swift-config` 传入。显式设置了不存在或不可执行的工具时，跳过对应处理并报告该覆盖值，不会悄悄换工具。

默认配置来自原 NightParty `.clang-format` 和 `.swiftformat`。除移除 Swift 固定的 `--swiftversion 5.10`，把 clang-format `ColumnLimit` 设为 `0` 以关闭超长行自动换行，把 `SpacesInLineCommentPrefix.Maximum` 设为 `1` 以删除 `//` 后多余空格，用注释关闭 SwiftFormat `--maxwidth 120`，以及额外启用 SwiftFormat `wrapIfStatementBodies`、`wrapGuardStatementBodies`、`wrapLoopBodies` 外，保留原有规则、选项、排除列表、注释及未启用的备忘规则，无需访问原仓库即可使用。格式化具体项目时仍优先使用该项目自己的配置。默认 Swift 规则还包括 MARK、声明组织、访问控制和冗余代码清理，不能缩减成纯排版规则。

通用默认配置不替项目指定 Swift 版本。目标项目可以通过自己的 `.swiftformat` 或 `.swift-version` 声明版本；未声明版本时，SwiftFormat 可能输出提示并跳过部分依赖版本的规则，脚本继续执行其余格式化与检查，不擅自推断或追加语言版本。

完整配置使用 Apple clang-format **21.0.0**、SwiftFormat **0.64.8** 验证。内置 `default.swiftformat` 声明 `--min-version 0.64.0`，因为 `nestedIf` 等已启用规则需要 SwiftFormat 0.64.0+。脚本在套用默认配置前读取 `swiftformat --version`；版本低于 0.64.0 或无法解析时，跳过这些 Swift 文件并报告当前版本，不安装工具，也不删除规则以兼容旧版。项目自带配置或显式 `--swift-config` 不受这道默认门槛约束，仍按该配置自身要求执行；不兼容选项会原样报错。clang-format 仍须支持完整配置中的全部选项，包括 `ReflowComments: Always`、`InsertNewlineAtEOF`、`InsertBraces`。不能只凭支持 `InsertBraces` 就宣称兼容完整 clang-format 配置。

## 环境缺失时的约定

- 无可用 shell：使用 skill 的代理在调用前判断，跳过全部格式化和检查。无法启动的 shell 脚本不能自行判断这一情况。
- 无 Python、指定 Python 无法启动或版本低于 3.8：shell 入口输出跳过原因，返回 `0`，不修改任何文件。
- 无 clang-format：跳过 Objective-C、Objective-C++ 和头文件；Swift 继续处理。
- 无 SwiftFormat：跳过 Swift；Objective-C / Objective-C++ 继续处理。
- 使用内置默认 Swift 配置，但 SwiftFormat 低于 0.64.0 或无法确认版本：跳过这些 Swift 文件；项目配置下的 Swift 文件和其他语言继续处理。
- 工具文件存在但不可执行、其解释器缺失或二进制格式不受支持：按运行环境缺失跳过该语言。
- 所有目标都跳过时返回 `0` 并明确输出“未执行格式化或检查”；部分跳过时报告跳过数量，不能把这些文件列为检查通过。
- 配置不兼容、源码解析失败和实际风格违规仍按错误或检查失败返回，不归为依赖缺失。

不要为完成格式化而安装 shell、Python、格式化器，或启动安装确认流程。继续完成原编码任务，并在最终结果中列出跳过项。本次真实工具验证在 macOS 完成。

## 诊断与自测

从 skill 目录运行以下命令；在其他位置执行时把脚本路径替换成实际路径。

```bash
# 无文件参数的 doctor 检查两种格式化器；不会修改项目。
sh scripts/format.sh --doctor

# 带文件时只检查所需格式化器，并输出该文件采用的配置。
sh scripts/format.sh --doctor --root "/path/to/project" -- "Sources/Example.mm"

# 标准库自测：在临时目录运行，不修改调用项目。
python3 scripts/test_format_code.py
```

已经具备运行环境且需要直接调用 Python 入口时，可以使用：

```bash
python3 scripts/format_code.py format --root "/path/to/project" -- "Sources/Example.swift"
python3 scripts/format_code.py check --root "/path/to/project" -- "Sources/Example.swift"
```
