# AppleDevelopSKILLS

Apple development AI agent skills for UIKit-first, Swift/Objective-C mixed projects. Covers iOS and other Apple platforms where the matching skill says so.

## 在 Apple 项目中让所有 AI 自动使用这些 Skills

`AGENTS.md` 是 Claude、Codex、Gemini 等主流 AI 编程工具共同读取的项目配置文件。在项目根目录放置一份即可，所有 Agent 都会自动加载 skill 路由规则。

### 一键初始化（推荐）

```bash
# 在任意 iOS 项目根目录执行
~/ZDAppleDevelopSkills/scripts/init-ios-project.sh
# 或指定路径
~/ZDAppleDevelopSkills/scripts/init-ios-project.sh ~/MyApp
```

脚本会检测是否为 iOS 项目（`.xcodeproj` / `.xcworkspace` / `Podfile` / `Package.swift`），然后将 `templates/ios-project/AGENTS.md` 复制到目标目录。

### 手动复制

```bash
cp ~/ZDAppleDevelopSkills/templates/ios-project/AGENTS.md /path/to/your/ios/project/
```

### 只针对 Claude Code（单 Agent）

在 `~/.claude/CLAUDE.md` 末尾追加：

```markdown
## Apple Project Skills
When the working directory is an Apple project (contains .xcodeproj, .xcworkspace, Podfile, or .swift/.m/.mm/.h files),
proactively invoke the relevant skills: uikit-modern, objective-c-patterns, swift-modern, project-structure-architecture, apple-format-after-coding, apple-rtl.
```

---

## 安装

### 方式一：AgentSkills CLI（推荐）

```bash
agentskills install faimin/ZDAppleDevelopSkills
```

### 方式二：手动安装（Claude Code）

```bash
# 克隆仓库
git clone https://github.com/faimin/ZDAppleDevelopSkills

# 复制到 Claude Code 全局 skills 目录
cp -r ZDAppleDevelopSkills/skills/* ~/.claude/skills/
```

### 方式三：软链接（跟随仓库更新，git pull 即生效）

```bash
git clone https://github.com/faimin/ZDAppleDevelopSkills ~/ZDAppleDevelopSkills

for skill in uikit-modern objective-c-patterns swift-modern project-structure-architecture apple-format-after-coding apple-rtl; do
    ln -sf ~/ZDAppleDevelopSkills/skills/$skill ~/.claude/skills/$skill
done
```

## 使用方式

Skills 在 Claude Code 处理匹配任务时自动加载。也可在对话中通过 `Skill` 工具显式触发：

| 任务方向 | Skill |
| --- | --- |
| UIKit 页面 / 列表 / 键盘 / 导航 / scene / iOS 27 适配 | `uikit-modern` |
| Objective-C / block / runtime / 混编 / iOS 27 UIKit 边界 | `objective-c-patterns` |
| Swift 语言 / 并发 / Combine / SwiftUI / Swift Testing | `swift-modern` |
| 架构 / 目录结构 / 包管理 / 三方库 / 页面通信 | `project-structure-architecture` |
| 编码后格式化 / Objective-C++ / 风格检查 | `apple-format-after-coding` |
| RTL / 阿拉伯语 / 希伯来语 / 镜像布局 / 应用内语言切换 | `apple-rtl` |

当前仓库实际内置上述 6 个 skill。`AGENTS.md` Section 5 只覆盖仓库内路由，完整能力以各 skill 的 `SKILL.md` 为准。

---

## Skills 说明

当前仓库内置 6 个 Apple / iOS Skills，位于 `skills/`：

### 1. `uikit-modern`

聚焦 UIKit，覆盖 iOS 15 到 iOS 27 的现代写法。当前默认最低支持 iOS 15。简单稳定的 `UITableView` 仍可保留。

适用场景：

- `UICollectionView` 优先的列表/网格页面
- `DiffableDataSource`、`CompositionalLayout`、list/content configurations
- `UIKeyboardLayoutGuide`
- scene / navigation / presentation
- 旧 UIKit 页面现代化重构
- iOS 27 scene lifecycle、launch screen、可缩放 iPhone、iPhone Mirroring、iPhone Duo

典型提问方式：

- "这个列表页该用 `UITableView` 还是 `UICollectionView`？"
- "如何把旧的 `reloadData` 改成 diffable data source？"
- "键盘遮挡输入框怎么用新 API 处理？"
- "用 iOS 27 SDK 构建后启动失败，是不是还在走 App Delegate 生命周期？"

### 2. `objective-c-patterns`

处理 Objective-C 语言与传统 Apple 模块中的核心模式问题。当前默认最低支持 iOS 15。

适用场景：

- block、ARC、循环引用、`EXC_BAD_ACCESS`
- runtime、swizzle、forwarding、associated object
- category 设计边界
- KVC / KVO / ReactiveObjC (RAC)
- 队列、锁和遗留异步回调
- Objective-C 与 Swift 混编边界
- ObjC 编码规范（getter 写法、`({})` 初始化、delegate 防护）
- iOS 27 scene lifecycle、launch screen、已弃用 UIKit API

典型提问方式：

- "这个 block 为什么会循环引用？"
- "这里要不要 swizzle？"
- "category 里放这段逻辑合适吗？"
- "ObjC 工程用 iOS 27 SDK 构建后，前后台回调还放在 App Delegate 里可以吗？"

### 3. `swift-modern`

处理 Swift 4.2–6.4 范围内的现代 Swift 开发问题。当前默认最低支持 iOS 15。

适用场景：

- Swift 语法升级、迁移、版本差异
- `async/await`、actor、`Sendable`、并发隔离
- Combine、Codable、`@Observable`
- Swift Testing
- Swift 与 Objective-C 互操作
- SwiftUI 状态、toolbar、list、document，以及 2027 平台变化

典型提问方式：

- "这段 Swift 代码应该用 Concurrency 还是 Combine？"
- "Swift 6.4 下这个 `Sendable` 报错怎么处理？"
- "Codable 同时兼容 `String` 和 `Int` 怎么建模？"
- "新 SwiftUI 页面该继续用 `ObservableObject`，还是改 `@Observable`？"

### 4. `project-structure-architecture`

负责 Apple 工程层面的决策。当前默认最低支持 iOS 15。

适用场景：

- 工程目录结构设计
- Feature-first 分层
- Objective-C 模块默认 MVP，Swift UIKit 模块默认 MVI
- SwiftUI 模块按复杂度选 MVVM 或 MVI
- TCA（应用级）、Clean Architecture、Coordinator
- 页面通信与导航路由
- SPM / CocoaPods 选择
- 三方库选型，优先 Apple 系统框架
- 模块边界、资源 bundle

典型提问方式：

- "这个 Apple 工程应该怎么分目录？"
- "这个 ObjC 模块适合 MVP 还是 MVVM？"
- "这个 Swift UIKit 模块适合 MVI 还是 MVVM？"
- "SPM 和 CocoaPods 这里该怎么选？"

### 5. `apple-format-after-coding`

编码完成后，仅对本轮实际修改或新增的 Objective-C（`.m`）、Objective-C++（`.mm`）、头文件（`.h`）和 Swift（`.swift`）做全文件格式化与只读风格检查。覆盖 iOS、iPadOS、macOS、tvOS、watchOS、visionOS 和 Mac Catalyst。

- 自带格式化脚本、检查脚本、默认配置和自测，可直接用于其他项目；默认配置基于原 NightParty `.clang-format` 和 `.swiftformat`，移除通用 Swift 默认配置固定的语言版本，关闭 clang-format `ColumnLimit` 和 SwiftFormat `--maxwidth`，超长行不再按列宽自动换行，单独成段的 `//` 注释后固定一个空格并删除多余空格，并额外启用 SwiftFormat `wrapIfStatementBodies`、`wrapGuardStatementBodies`、`wrapLoopBodies`。
- 优先沿用项目配置；项目未提供配置时使用 skill 内置配置。
- 只处理显式文件清单，不自动扫描整个工作区。
- 缺少 shell、Python、clang-format 或 SwiftFormat 时跳过对应步骤或文件，说明原因，不安装环境、不阻塞编码任务。使用内置默认 Swift 配置时要求 SwiftFormat 0.64.0+；版本不够同样跳过对应 Swift 文件，并标明未检查。
- 跳过项标记为未检查，不会报告为检查通过。

典型提问方式：

- “使用 `$apple-format-after-coding` 格式化本轮修改的代码，并检查结果。”

完整流程见 [SKILL.md](skills/apple-format-after-coding/SKILL.md)，运行依赖与诊断见 [dependencies.md](skills/apple-format-after-coding/references/dependencies.md)。

### 6. `apple-rtl`

处理 Apple 全平台的 RTL（从右到左）界面适配与排查，覆盖 iOS、iPadOS、macOS、tvOS、watchOS、visionOS 和 Mac Catalyst。

适用场景：

- 阿拉伯语、希伯来语界面的布局镜像、导航方向和图标翻转
- UIKit / AppKit / SwiftUI 的方向读取、leading/trailing 与控件语义
- 应用内即时语言切换，以及系统每 App 语言
- 双向文本、数字格式、SF Symbols 方向性
- iPhone Duo reserved regions 与 RTL 自定义布局

典型提问方式：

- “这个设置页在阿拉伯语下返回箭头反了，该改约束还是图标？”
- “应用内切换到希伯来语后，系统控件还是 LTR，怎么覆盖方向？”
- “SwiftUI 自定义 Layout 在 RTL 下为什么左右反了两次？”

### 与 `AGENTS.md` 的分工

- `AGENTS.md`：仓库级规则、工作流、安全约束、Skill 路由规则、平台能力参考
- `skills/`：可复用的 Apple / iOS 领域知识与决策规则

通用规范沉淀到对应 Skill，不要堆回 `AGENTS.md`。当前 6 个内置 skill 都以 `skills/<name>/SKILL.md` 为权威说明。

------
------

## TOOLS

- [cc-switch](https://github.com/farion1231/cc-switch): 快速切换AI
- [cc-connect](https://github.com/chenhg5/cc-connect): 在任何聊天工具里，远程操控你的本地 AI Agent
- [ccx](https://github.com/BenedictKing/ccx): CCX是Claude、OpenAI Chat Codex Responses和Gemini的高性能AI API代理和协议翻译网关。它提供了一个统一的入口点、内置的网络管理、故障转移、多密钥管理、渠道编排和模型路由。
- [AgentSkills](https://github.com/chrlsio/agent-skills) - agent skills管理器
- [rtk](https://github.com/rtk-ai/rtk) - 降低LLM token消耗
- [caveman](https://github.com/JuliusBrussee/caveman) - 降低token
- [graphify](https://github.com/safishamsi/graphify) - 项目结构图

## MCP

- [cupertino](https://github.com/mihaelamj/cupertino) ： 本地苹果官方文档MCP
- [apple-docs-mcp](https://github.com/kimsungwhee/apple-docs-mcp): 苹果官方文档MCP
- [string-catalog-mcp](https://github.com/onmyway133/string-catalog-mcp): Xcode国际化
- [lanhu-context-mcp](https://github.com/refinist/lanhu-context-mcp)

## SKILLS

### 工程Skill

- [superpowers](https://github.com/obra/superpowers): 一套行之有效的软件开发方法论
- [Trellis](https://github.com/mindfold-ai/Trellis): superpowers轻量替代品
- [gstack](https://github.com/garrytan/gstack)
- [Get Shit Done](https://github.com/gsd-build/get-shit-done): 项目管理系统，快速创建一个项目
- [gsd-sp-enhancement](https://github.com/yiixiahulun/gsd-sp-enhancement)
- [andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills)

### UI Skill

- [ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill): 让AI写出来的UI更美观

### Tools Skill

- [app-store-connect-cli-skills](https://github.com/rudrankriyam/app-store-connect-cli-skills)
- [xcode-cli-skill](https://github.com/dazuiba/xcode-cli-skill): Xcode CLI Agent技能

### 开发Skill

- [swift-ios-skills](https://github.com/dpearson2699/swift-ios-skills): iOS开发skills
- [Swift-UIKit-Skill](https://github.com/Lakr233/Swift-UIKit-Skill)
- [ios-dev-skills](https://github.com/12207480/ios-dev-skills)
- [Super Skills](https://github.com/onmyway133/skills)
- [Swift-Concurrency-Agent-Skill](https://github.com/AvdLee/Swift-Concurrency-Agent-Skill): Swift并发编程Agent技能
- [SwiftUI-Agent-Skill](https://github.com/AvdLee/SwiftUI-Agent-Skill): SwiftUI Agent技能
- [SwiftUI-Agent-Skill](https://github.com/twostraws/SwiftUI-Agent-Skill): SwiftUI Agent技能
- [UIKit-Agent-Skill](https://github.com/tornikegomareli/UIKit-Agent-Skill)
- [dotclaude](https://github.com/FradSer/dotclaude)
- [MixMax Skills](https://github.com/MiniMax-AI/skills)
- [zipic skill](https://github.com/okooo5km/Skills4U/tree/main/skills/zipic)
