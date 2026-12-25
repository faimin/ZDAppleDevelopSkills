# SwiftUI RTL

适用于 iOS、iPadOS、macOS、tvOS、watchOS 和 visionOS。

## 默认行为

- 系统按 locale 设置环境 `layoutDirection`。
- `HStack`、`Label`、leading/trailing alignment、标准控件会自动镜像。
- 自定义 `Layout` 的 `placeSubviews` 按 LTR 坐标放置即可：原点在左上，x 向右。RTL 下框架会自动翻转每个子视图的 x。不要再手动交换一次。
- `bounds.origin` 不一定是 `(0, 0)`。先按 bounds 计算，不要把 leading 写死成 0。

## 读取与覆盖

```swift
@Environment(\.layoutDirection) private var layoutDirection

var body: some View {
    content
        // 仅当该子树必须保持物理方向时覆盖，例如文本对齐按钮组。
        .environment(\.layoutDirection, .leftToRight)
}
```

焦点移动命令（`onMoveCommand`）在 macOS / tvOS 上给出的是物理方向。阅读顺序上的上一项/下一项要按 `layoutDirection` 对调左右。

## 镜像与固定

- `flipsForRightToLeftLayoutDirection(_:)`（iOS 13+ / macOS 10.15+ 等）在 RTL 下水平镜像视图内容。只用于确实需要镜像的图标或装饰，不要套在整页或含文字的视图上。
- `layoutDirectionBehavior(_:)`（iOS 17+ / macOS 14+ / tvOS 17+ / watchOS 10+）声明视图或 `Shape` 在方向变化时是 `.mirrors`、`.fixed`，还是 `.mirrors(in:)`。
- 文本多行对齐用 `multilineTextAlignment(.leading/.trailing)`。单行文本的框会紧贴文字，对齐的是整个文本视图，不是行内文字。

## Reserved regions 与 RTL

iOS 27.1+ 等系统上，`GeometryProxy.reservedRegions(kind:options:layoutDirectionBehavior:)` 默认 `.mirrors`，返回的 frame 已按 RTL 镜像，可直接给会自动翻转的自定义 Layout 使用。若你的定位逻辑不随布局方向翻转，传入 `.fixed` 取未镜像坐标。

## 不要做的事

- 不要用绝对 `.padding(.left)` / `alignment: .left` 表达阅读顺序。
- 不要在 `HStack` 里按 RTL 手动 `reversed()`，除非该顺序本身是数据语义而不是布局方向。
- 不要把 `flipsForRightToLeftLayoutDirection(true)` 用在包含文字的按钮上，文字会被镜像。
