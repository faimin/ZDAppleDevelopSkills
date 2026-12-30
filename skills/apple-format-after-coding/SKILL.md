---
name: apple-format-after-coding
description: "在任意 Apple 平台的 Objective-C、Objective-C++ 或 Swift 项目完成编码后，仅对本轮实际修改或新增的 .m/.mm/.h/.swift 文件做全文件格式化和风格检查。覆盖 iOS、iPadOS、macOS、tvOS、watchOS、visionOS 和 Mac Catalyst。自带脚本与默认配置，优先沿用项目配置；缺少 shell、Python 或格式化工具时跳过对应步骤，不阻塞编码任务。"
---

# 编码后格式化

使用 skill 自带资源完成编码收尾，适用于不同 Apple 平台项目。它不依赖某个仓库、业务命名、固定安装路径或第三方 Python 包；不是其他编程语言的通用格式化器。

## 文件范围

- 遵循目标项目适用的 `AGENTS.md` 等本地规则。修改代码前记录已有工作区状态，并维护本轮实际修改、新增和重命名后的文件清单；Git 的全部未提交改动不能直接视为本轮产物。
- 范围包含 Objective-C（`.m`）、**Objective-C++（`.mm`）**、两者使用的头文件（`.h`）及 Swift（`.swift`）；文件必须仍然存在。Objective-C++ 使用 clang-format，保留 C++ 与 Objective-C 混合语法。排除无关文件、删除文件、依赖目录，以及未获授权修改的生成产物。已有用户修改与本轮修改位于同一文件时，保留其内容与语义。
- 只传入明确的文件路径，不传目录或通配符。路径相对 `--root` 指定的项目根目录；绝对路径也必须位于根目录内。含空格路径单独引用。
- 没有目标文件就跳过。自带脚本无文件参数时只输出提示，永远不会自动扫描 Git 改动或递归格式化项目。

## 执行流程

先从本 `SKILL.md` 的实际位置定位同级 `scripts/` 和 `assets/`，不要假设 skill 安装在固定用户目录。以下 `<skill-dir>`、`<project-root>` 和文件路径均替换为实际值。

**先确认调用所需的运行环境。缺少 shell、Python 或格式化器时直接跳过对应步骤或文件，并说明缺少什么；不安装环境、不请求安装确认、不阻塞主任务。** 入口支持 POSIX `sh`，不要求 Bash；没有可用 shell 时直接跳过格式化和检查。无法启动的脚本不能自行检测 shell 缺失，这一步由使用 skill 的代理在调用前处理。

```bash
# 可选预检：只检查对应文件类型所需的工具，并显示配置来源。
sh "<skill-dir>/scripts/format.sh" --doctor --root "<project-root>" -- "Sources/ChangedFile.m" "Sources/ChangedFile.mm" "Sources/ChangedFile.swift"

# 修改完成后做全文件格式化，再用同一清单进行只读检查。
sh "<skill-dir>/scripts/format.sh" --root "<project-root>" -- "Sources/ChangedFile.m" "Sources/ChangedFile.mm" "Sources/ChangedFile.swift"
sh "<skill-dir>/scripts/check_style.sh" --root "<project-root>" -- "Sources/ChangedFile.m" "Sources/ChangedFile.mm" "Sources/ChangedFile.swift"
```

1. 若项目明确要求自己的格式化门禁，优先执行该入口；项目无此要求时使用上述自带脚本。本 skill 的环境缺失跳过约定同样适用，不伪造项目门禁通过结果。
2. 对有可用运行环境的显式文件清单执行格式化和检查。后续再次修改源码时，对受影响文件重新执行。检查模式调用真实格式化器：Objective-C / Objective-C++ 比较格式化结果；Swift 使用 SwiftFormat 原生 `--lint`，检查过程不写源文件。
3. 复查目标文件的 diff、新增内容及已暂存差异（如适用）；在 Git 项目中，对目标文件执行 `git diff --check -- <文件列表>`。确认格式化没有改变业务语义、字符串值或注释含义，且保留了用户原有修改。
4. 处理本轮相关的格式问题后复查；按代码变化需要完成相应构建或功能验证。不要仅因格式变化增加无关测试或执行全量构建。

环境要求 RTK 时，为上述命令加 `rtk proxy`；RTK 不是 skill 的运行依赖。脚本不自动暂存或提交文件。

## 配置与工具

配置优先级：显式 `--clang-config` / `--swift-config` → 从每个源码文件向上查找到项目根目录内最近的配置 → skill 自带 `assets/default.clang-format` / `assets/default.swiftformat`。显式配置的相对路径也相对项目根目录。

- 支持 `.clang-format`、`_clang-format`、`.swiftformat`。采用最近一份配置，不自行合并多层 SwiftFormat 配置。项目配置完整优先，不额外强加默认规则。
- 使用内置 `assets/default.swiftformat` 时要求 SwiftFormat **0.64.0+**。版本过低或无法确认版本时跳过这些 Swift 文件，说明当前版本和要求版本，不安装工具，也不删规则迁就旧版本。项目自带 `.swiftformat` 或显式 `--swift-config` 时，不额外套用这道版本门槛。
- 默认配置迁移自原 NightParty `.clang-format` 和 `.swiftformat`。原先被注释的备忘规则仍保持关闭。clang-format 默认关闭列宽上限，超长行不再因超过最大字符数自动换行；Swift 默认配置移除了固定语言版本，用注释关闭 `--maxwidth 120`，并额外启用 `wrapIfStatementBodies`、`wrapGuardStatementBodies`、`wrapLoopBodies`，把单行 `if` / `guard` / 循环体拆成多行。
- Objective-C / Objective-C++ 保留 4 空格缩进、控制体大括号、协议列表与调用参数布局、定义块空行、文件末尾换行，以及注释间距规则。单独成段的 `//` 注释后固定一个空格，多余空格会删掉；连续多行 `//` 仍保留相对缩进。超长代码和注释不按固定列宽折行。
- Swift 保留 4 空格缩进，以及 MARK、声明组织、访问控制、冗余代码清理、参数与属性换行等原有规则。默认配置关闭固定行宽，超长代码和注释不按固定列宽折行；仍启用 `wrapIfStatementBodies`、`wrapGuardStatementBodies`、`wrapLoopBodies`，单行 `if` / `guard` / `while` / `for` / `repeat` 体拆成多行。默认配置不指定 `--swiftversion`，不替目标项目选择 Swift 版本；项目未声明版本时，SwiftFormat 可能提示并跳过部分依赖版本的规则，继续执行其余检查。完整默认配置会整理代码结构，不仅调整空格和换行；项目有自己的配置时仍完全优先使用项目配置。
- Swift 默认通过 SwiftFormat 原生 `--semicolons never` 拆分一行多语句，使用它的解析器保护字符串、插值和注释。无需单独的 Python OSPL 拆分器。项目配置允许分号时尊重项目选择。
- 使用内置 Swift 配置时，其原始 `Pods,**/UNTESTED_TODO,vendor,fastlane` 排除列表以目标项目根目录为基准交给 SwiftFormat 匹配；不会因为配置被移动到 skill 的 `assets/` 目录而失效。项目配置优先时不额外叠加这份排除列表。
- 默认跳过 `Pods`、`Carthage`、`vendor`、`node_modules`、`.build`、`.swiftpm`、`build`、`DerivedData`、`.git` 目录；拒绝符号链接路径、目录参数和项目根目录外的文件。
- 脚本仅查找实际所需的格式化工具。缺少 clang-format 时跳过 Objective-C / Objective-C++，缺少 SwiftFormat 或默认配置所需版本不够时跳过对应 Swift 文件，其他环境可用的文件继续处理。运行时、版本与覆盖方式见 [references/dependencies.md](references/dependencies.md)。无需把 skill 文件复制进目标项目。

## 失败与交付

退出码：`0` 表示完成、无目标或因环境缺失跳过；`1` 表示实际运行的风格检查未通过；`2` 表示路径、配置或已启动工具的执行错误。**返回 0 不代表被跳过的文件通过检查。** 不得把配置错误、语法错误或风格违规当作环境缺失跳过。格式化先在临时目录生成所有结果，遇到执行错误时不写源文件；检查模式保持源文件只读。

交付时说明实际处理范围、格式化与检查结果，以及因环境缺失跳过的文件和具体原因。跳过后继续完成原编码任务，不追加安装流程或确认请求；区分“检查通过”“未执行检查”和“功能验证通过”。
