# AppKit RTL

适用于 macOS。AppKit 没有 UIKit 的 `semanticContentAttribute`。方向由 `NSView.userInterfaceLayoutDirection` 和 Interface Builder 的 Mirror 控制。

## 读取与覆盖方向

- App 级方向：`NSApp.userInterfaceLayoutDirection`（只读）。
- 视图方向：`NSView.userInterfaceLayoutDirection`（macOS 10.8+，可写）。默认跟随 App 方向。
- 普通 `NSView` **不会**因为你改了这个属性就自动镜像子视图。自定义视图必须自己按该值布局和绘制。`NSControl` 及多数标准控件会尊重该值。

## Interface Builder

- `NSControl` 有 Layout 和 Mirror。日常用 Mirror：`Automatically` 在 RTL 下翻转，`Never` 保持物理方向。
- 非 `NSControl` 的 `NSView` 不能靠 IB 的 Mirror，需要代码设置方向或 Auto Layout。
- Auto Layout 使用 leading/trailing。需要绝对左右时关闭 “Respect language direction”。

## 控件差异

- 标准按钮、分段控件、滑杆、进度条、outline view 会自动镜像。
- 文本对齐：Mirror 为 Automatically 且方向为 RTL 时，left/right 对齐的含义会对调，因此 left 相当于 leading。需要固定物理对齐时先确认 Mirror 和方向。
- 图标相对标题的位置用 `imagePosition`。阅读顺序用 leading/trailing 语义的位置值；物理左右才用 left/right。
- `NSToolbar` 在较旧实践中不会总是自动反转 item 顺序。自定义工具栏要在 RTL 下核对顺序。优先使用系统会自动适配的标准工具栏配置。
- `NSTableView` 列顺序在部分旧代码里需要手动处理。先用当前系统行为验证，只有确认未自动镜像时才反转列。
- `NSTextView.selectedRanges` 早已用多区间表示选择，天然适合双向文本。

## 图片

AppKit 没有 `imageFlippedForRightToLeftLayoutDirection()`。可选路径：
1. Asset Catalog 的 Direction：Fixed / Mirrors / Both。
2. `NSImageRep.layoutDirection`（macOS 10.12+）：`unspecified` 不镜像，`leftToRight` / `rightToLeft` 表示素材本身的方向，系统在相反界面方向下镜像。
3. 无法算法镜像时提供独立 RTL 图。
4. 仅在理解坐标系后才用变换手动翻转，并处理 `isFlipped`。

## 自定义绘制

在 `draw(_:)` 或手动布局中读取 `userInterfaceLayoutDirection`。原点仍是视图坐标系，不要假设“leading 永远是 minX”。若视图 `isFlipped` 为 false，还要同时处理垂直坐标，不要把 RTL 和 flipped 混为一谈。
