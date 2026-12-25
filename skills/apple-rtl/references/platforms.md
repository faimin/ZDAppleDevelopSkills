# 平台差异

HIG 写明 RTL 基础原则适用于 iOS、iPadOS、macOS、tvOS、visionOS 和 watchOS。实现时按平台补齐框架和输入差异。

## iOS / iPadOS
- 主路径是 UIKit 或 SwiftUI。每 App 语言从 iOS 13 起可用。
- 验收旋转、分屏、Slide Over、Stage Manager 和附加窗口。
- iPhone Duo：系统导航栏、工具栏、标签栏会随阅读方向调整；与硬件对齐的竖向 bar 保持与机身结构的相对位置，不要为了 RTL 强行改到对侧。自定义布局读取 reserved regions 时，注意 SwiftUI 默认返回已镜像坐标；UIKit 的 `reservedRegions(kind:options:)` 返回视图坐标，需要按当前布局是否已镜像来决定是否再转换。
- iOS 27 的可缩放窗口里，布局用 size class 和场景几何，不要用 orientation 或 idiom。

## macOS
- AppKit 与 SwiftUI 可混用。窗口工具栏、菜单栏、侧边栏和交通灯在系统界面中会随 RTL 调整。
- 每 App 语言在系统设置的应用程序列表中。改完需重启 App。
- 键盘左右键是物理方向；阅读顺序导航要按 `layoutDirection` 解释。

## Mac Catalyst
- API 以 UIKit 为主，`traitOverrides`、语义属性和 `imageFlippedForRightToLeftLayoutDirection()` 可用。
- 同时按 macOS 窗口、菜单和指针习惯验收。

## tvOS
- UIKit / SwiftUI。tvOS 11 起支持阿拉伯语和希伯来语。
- 焦点引擎的左右移动是物理方向。自定义焦点或评分控件要把左右映射到阅读顺序。
- 跟随系统语言，没有 iOS 式每 App 语言页。

## watchOS
- 以 SwiftUI 为主。`layoutDirection`、`layoutDirectionBehavior`、`flipsForRightToLeftLayoutDirection` 可用。
- 大量 UIKit RTL API 标记为 watchOS 不可用，包括 `traitCollection.layoutDirection`、`effectiveUserInterfaceLayoutDirection`、`traitOverrides`。
- 伴侣 App 语言跟随配对 iPhone 的每 App 语言。
- Digital Crown 是垂直输入，不要把它当成左右阅读方向。

## visionOS
- SwiftUI 为主，也可使用部分 UIKit。窗口、ornament 和空间布局中，表示真实空间方向的控件不要随阅读方向翻转。
- 界面阅读顺序仍按 RTL 镜像。验收共享空间中的窗口装饰和关闭/导航控件。
- 跟随系统语言。

## 测试
- Xcode scheme 的 App Language 可选 Right-to-Left Pseudolanguage，用于在开发语言下检查镜像，但文案、字体和资源仍要用真实阿语/希伯来语验收。
- 测试计划可为 RTL 语言单独加配置。
- 至少覆盖：系统语言 RTL、每 App 语言 RTL、应用内即时切换（若产品支持）、切回 LTR。
