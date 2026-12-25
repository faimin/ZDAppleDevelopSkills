---
name: apple-rtl
description: Use when adapting or debugging right-to-left (RTL) UI on Apple platforms — Arabic, Hebrew, mirrored layout, flipped arrows, bidirectional text, in-app language switching, SF Symbols directionality, reserved regions on iPhone Duo, or mismatched leading/trailing vs left/right. Covers iOS, iPadOS, macOS, tvOS, watchOS, visionOS, Mac Catalyst, UIKit, AppKit, and SwiftUI.
---

# Apple RTL 适配

系统框架会自动镜像标准布局。需要人工处理的是自定义布局、方向语义、双向文本、图标是否翻转，以及应用内即时切换语言。本 skill 覆盖全部 Apple 平台，不只 iOS。

## When to Use
- 阿拉伯语、希伯来语或其他 RTL 本地化下，导航、列表、输入、混排文本或图标方向异常。
- 应用内即时切换语言，或系统「每 App 语言」与业务语言状态不一致。
- 自定义 `layoutSubviews`、SwiftUI `Layout`、手动 frame、手势、动画或第三方控件未跟随阅读方向。
- 需要判断图标、播放控件、空间方向控件、图表、照片或标志是否应翻转。
- 双向文本选择、数字/百分比/货币格式，或 iOS 26+ Natural Selection 相关缺陷。
- iPhone Duo / 折叠屏的 reserved region 在 RTL 下与自定义布局错位。

## Operating Rules
- 阅读顺序上的起止用 `leading` / `trailing` 和 directional insets。物理左右有固定含义时才用 `left` / `right`。
- 在正在布局或绘制的那个对象上读取方向。不要缓存一次应用级方向给所有页面用。
- 普通内容跟随环境方向。播放控件保持媒体时间轴。空间方向控件保持物理轴。仅在内容本身必须固定方向时强制 LTR/RTL。
- 文本默认 `.natural`。段落语言决定多行对齐；单行/双行跟随界面方向。不要反转数字内部的字形顺序。
- 大多数图片、照片、标志、对勾、时钟和真实物体不要翻转。表示前进/返回、阅读顺序或界面方向的图标才翻转或使用本地化变体。
- 不要把全局 `semanticContentAttribute` 当成语言开关。即时切换应覆盖环境方向，并保留控件自身语义。
- 不要手写 `AppleLanguages` 来切换系统语言路径。优先系统每 App 语言；必须即时切换时，同步资源、环境方向和刷新。

## Task Workflow
1. 确认平台和 UI 框架：UIKit、AppKit、SwiftUI，或混用。
2. 确认语言切换路径：跟随系统 / 每 App 语言 / 应用内即时切换。即时切换时读 [应用内语言切换](references/in-app-language.md)。
3. 按框架读取方向，再判断是环境错误、语义错误，还是手动镜像错误。
4. 先改约束、边距、图标资源和文本对齐；只有自定义绘制、手势或动画才手写方向分支。
5. 用真实 RTL 本地化和一种 LTR 本地化对照验收；需要隔离布局时再用 RTL 伪语言。

## Topic Router
| Topic | Reference |
| --- | --- |
| 应用内即时切换、每 App 语言、trait / environment 覆盖 | `references/in-app-language.md` |
| UIKit 方向、语义、约束、集合视图、文本选择 | `references/uikit.md` |
| AppKit 方向、Mirror、工具栏、图片方向 | `references/appkit.md` |
| SwiftUI `layoutDirection`、镜像行为、自定义 Layout | `references/swiftui.md` |
| 文本、数字、图片资源、SF Symbols | `references/text-and-images.md` |
| iOS / iPadOS / macOS / tvOS / watchOS / visionOS / Catalyst / iPhone Duo | `references/platforms.md` |

## Direction Lookup
| Scope | UIKit | AppKit | SwiftUI |
| --- | --- | --- | --- |
| App 级方向 | `UIApplication.shared.userInterfaceLayoutDirection` | `NSApp.userInterfaceLayoutDirection` | 跟随 locale；需要时读环境 |
| 当前环境方向 | `traitCollection.layoutDirection` | 视图的 `userInterfaceLayoutDirection` | `@Environment(\.layoutDirection)` |
| 当前内容最终方向 | `effectiveUserInterfaceLayoutDirection` | 当前 `NSView.userInterfaceLayoutDirection` | 当前环境值；自定义 Layout 由系统翻转 x |

`UIView.userInterfaceLayoutDirection(for:)` 按**应用级**方向解析语义。局部 trait 已被覆盖时，用 `userInterfaceLayoutDirection(for:relativeTo:)`，并传入该视图环境方向。

## Reproduction Checklist
- [ ] 真实 RTL 语言与一种 LTR 语言对照，不只强制 RTL。
- [ ] 前后导航、返回箭头、列表/横向滚动、输入和阿语混排拉丁字母/数字/标点。
- [ ] 播放控件、对齐按钮、方向键等保持物理或时间轴方向。
- [ ] 从 LTR 切到 RTL 再切回后，图标、约束和缓存文案可恢复。
- [ ] 系统组件、第三方控件、附加窗口和新 scene 使用同一语言状态。
- [ ] 安全区、键盘、旋转、分屏或窗口尺寸变化后位置正确。
- [ ] 需要时记录环境方向、内容语义和最终方向，再决定改哪一层。

## Quick Diagnostics
| Symptom | Likely issue | Reference |
| --- | --- | --- |
| 整页仍是 LTR，只有文案变成阿语 | 只切了资源，没有覆盖环境方向 | `references/in-app-language.md` |
| 环境已是 RTL，个别控件方向反了 | 绝对约束、错误语义、手动镜像或第三方控件 | 对应框架 reference |
| 返回箭头方向对，播放按钮也被翻了 | 自定义图片被无条件 `imageFlipped...` 或 SF Symbol 用了 `.forward` | `references/text-and-images.md` |
| 混排文本选择删错字 | 仍使用单一 `selectedRange`，或访问了 `layoutManager` 退回 TextKit 1 | `references/uikit.md` |
| macOS 工具栏或表格列未镜像 | 自定义 `NSToolbar` / `NSTableView` 未按 App 方向处理 | `references/appkit.md` |
| SwiftUI 自定义布局在 RTL 下左右反了两次 | `placeSubviews` 后又按 `layoutDirection` 手动翻转 | `references/swiftui.md` |
| iPhone Duo 遮挡区在 RTL 对不齐 | 自定义布局未翻转，却用了已镜像的 reserved region 坐标 | `references/platforms.md` |
| 双向选区删错字或只改了 `selectedRange` | 仍使用已弃用的单一选区 API | `references/uikit.md` |

## Common Mistakes
- 用 `leftAnchor` / `rightAnchor` 表达阅读顺序，或用 leading/trailing 表达物理左右。
- 启动时读一次 `UIApplication.shared.userInterfaceLayoutDirection`，之后页面切换语言仍用旧值。
- 对所有自定义图片调用翻转 API，导致 Logo、对勾、相机或播放符号被镜像。
- SwiftUI 自定义 `Layout` 里手动交换 leading/trailing，与系统自动翻转叠加。
- AppKit 里只改 `NSControl` 的 Mirror，却在自定义 `NSView` 绘制里忽略 `userInterfaceLayoutDirection`。
- 把 `UIView.appearance().semanticContentAttribute` 设成全局 RTL，导致系统控件和安全区异常。
- 用 `String(format:)` 或手工拼接 `%` / 货币符号，忽略 locale 的数字、百分号位置和双向隔离。

## Sources
- [Apple HIG — Right to left](https://developer.apple.com/design/human-interface-guidelines/right-to-left)
- [WWDC22 Get it right (to left)](https://developer.apple.com/videos/play/wwdc2022/10107/)
- [WWDC25 Enhance your app’s multilingual experience](https://developer.apple.com/videos/play/wwdc2025/222/)
- [Preparing your app for iPhone Duo](https://developer.apple.com/documentation/technologyoverviews/preparing-your-app-for-iphone-duo)
- [WWDC26 Modernize your UIKit app](https://developer.apple.com/videos/play/wwdc2026/278/)
- 原始实践笔记：[songgeb《iOS App支持设置RTL语言的实践》](https://juejin.cn/post/7699298755564240936)
