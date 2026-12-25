# UIKit RTL

适用于 iOS、iPadOS、tvOS、visionOS 和 Mac Catalyst。watchOS 上多数 UIKit RTL API 不可用，优先 SwiftUI。

## 方向与语义

- `semanticContentAttribute` 描述内容语义，不描述当前语言。默认 `.unspecified` 跟随环境。`.playback` 用于播放控件，`.spatial` 用于物理方向控件，`.forceLeftToRight` / `.forceRightToLeft` 仅用于内容本身固定方向。
- 自定义布局在 `layoutSubviews` 读取**该视图**的 `effectiveUserInterfaceLayoutDirection`。不要假设该值会自动代表所有子视图；有特殊语义的子视图要单独查。
- `layoutMargins` 是物理边。RTL 布局边距用 `directionalLayoutMargins`（iOS 11+）。
- 约束用 `leadingAnchor` / `trailingAnchor`。`NSDirectionalEdgeInsets`、`NSDirectionalRectEdge` 同样按阅读方向解析。

## 按钮与导航

- `UIButton.Configuration.imagePlacement` 使用 `NSDirectionalRectEdge`。阅读顺序上的图标位置用 `.leading` / `.trailing`；物理左右用 `.left` / `.right` 仅在确有空间含义时。
- `UINavigationController` 会自动调整 push/pop 动画和返回按钮方向。不要再手动镜像系统返回按钮。
- `UIPageViewController` 会自动反转翻页方向和滑动含义。自定义分页或 `UISwipeGestureRecognizer` 时，按阅读方向解释 `.left` / `.right`，手势本身仍是物理方向。

## 集合视图与自定义布局

- `UICollectionViewFlowLayout` 默认不会自动翻转水平坐标系。自定义 layout 若按开发语言的 x 轴摆放，覆盖 `flipsHorizontallyInOppositeLayoutDirection` 返回 `true`，让 bounds.origin 落在 leading 边。
- Compositional layout 的 `contentInsets` 使用 `NSDirectionalEdgeInsets`。
- 横向滚动列表在 RTL 下从右侧开始。不要用绝对 `contentOffset.x == 0` 假设“第一项在左边”。

## 文本

- `UILabel` / `UITextField` / `UITextView` 默认自然书写方向和自然对齐。需要尾部对齐时用代码设置，Interface Builder 没有单独的 trailing 按钮。
- iOS 16+ 的 `UITextView` 默认 TextKit 2。访问 `layoutManager` 会退回 TextKit 1，并关闭 Natural Selection 等 TextKit 2 能力。自定义排版用 `textLayoutManager`。
- iOS 26+ 双向文本选择使用 `selectedRanges`。`selectedRange` 在当前 SDK 已弃用，且只能表达单一连续区间。删除选区时按 `selectedRanges` 从后往前删。
- 实现 `UITextViewDelegate` 时，优先 `textView(_:shouldChangeTextInRanges:replacementText:)` 和 `textView(_:editMenuForTextInRanges:suggestedActions:)`。
- iOS 26+ 系统文本视图会按内容动态决定段落书写方向。自定义文本引擎需自行根据内容判断方向。

## 图片

- `imageFlippedForRightToLeftLayoutDirection()` 只是把 `flipsForRightToLeftLayoutDirection` 设为 `true`，不会立刻生成一张已翻转的位图。真正翻转发生在 `UIImageView` 处于 RTL 环境时。
- `withHorizontallyFlippedOrientation()` 会立刻改 `imageOrientation`，与 RTL 无关，不要拿来做语言镜像。

## iOS 27 布局与 Duo

- 布局决策用 size class 和当前视图尺寸，不要用 `userInterfaceIdiom` 或 interface orientation。
- iOS 27.1+ 自定义布局用 `reservedRegions(kind:options:)` 读取 `.occlusion` 和 `.division`。UIKit 返回的是视图坐标，不会像 SwiftUI 那样带 `layoutDirectionBehavior` 参数。RTL 下若自定义布局自己按 x 轴定位，先确认坐标是否已经跟随阅读方向，避免再镜像一次。
- 竖向 bar 的 `verticalBarEdge` 返回 `.leading` 或 `.trailing`。阅读顺序相关的自定义控件按 leading/trailing 对齐；与机身结构对齐的竖向 bar 保持系统给出的边缘。

## 验收时额外检查

- 即时切换后系统键盘、分享面板、日期选择器可能仍跟随系统语言。
- 全局 appearance 改语义后，检查安全区、导航栏和系统弹层。
- Mac Catalyst 使用 UIKit API，但窗口、菜单和触控板手势按 macOS 习惯验收。
