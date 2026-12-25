# 文本、数字、图片与 SF Symbols

## 文本

- 系统文本控件默认自然书写方向和自然对齐。Core Text / TextKit 会处理双向混排，不要自己反转字符串。
- 三段及以上的段落按**段落自身语言**对齐：阿语段落靠右，英语段落靠左，即使界面是 RTL。一两行的短文本跟随界面方向。列表内各项保持一致对齐。
- 阿语和希伯来语没有大写，旁边若是全大写拉丁文，HIG 建议 RTL 文本大约加大 2 pt 以平衡视觉。
- 电话号码、卡号、验证码等具体数字内部顺序永不反转。表示进度、计数或有意义序列的数字顺序可以随阅读方向反转，但字形本身不翻转。
- 百分号、货币符号、负号的位置随 locale 变化，希伯来语和阿语也不相同。用 formatter / `formatted()`，不要手工拼接。
- 面向用户的字符串用 `String(localized:)` 或 SwiftUI `Text` 插值，让数字按 locale 选择拉丁数字或阿拉伯-印度数字。用户可在部分地区改数字偏好。

## 图片资源

Asset Catalog 的 Direction：
- **Fixed**：两种方向共用，不镜像。大多数照片、Logo、对勾用这个。
- **Mirrors**：按开发语言选择对应的 Mirrors 项，系统算法镜像。
- **Both**：分别提供 LTR / RTL 图。用于多部件方向不一致、阴影不能反、或对勾不能翻的复杂图标。

不要翻转：照片、普通插画、Logo、对勾等通用标志、时钟、乐谱、图表坐标轴、多数真实物体。方向与阅读顺序强相关、且镜像会改变含义时，制作独立版本而不是硬翻。

## SF Symbols

- 系统符号会按本地化提供 RTL 或文字变体。自定义 symbol 需在模板里考虑方向。
- 名称含 `forward` / `backward` 的符号会随阅读方向翻转；含 `left` / `right` 的符号保持物理方向。
- 帮助问号在阿语中有本地化外形，优先用 SF Symbols 而不是自己画拉丁问号。
- 喇叭声波、前进箭头等“向前运动”图标通常应翻转。表示真实朝向的图标不翻。

## UIKit / SwiftUI / AppKit 对照

| 需求 | UIKit | SwiftUI | AppKit |
| --- | --- | --- | --- |
| 运行时标记图片在 RTL 翻转 | `imageFlippedForRightToLeftLayoutDirection()` | `flipsForRightToLeftLayoutDirection(true)` | Asset Direction 或 `NSImageRep.layoutDirection` |
| 阅读方向箭头 | `chevron.forward` 等 | 同 SF Symbols | 同 SF Symbols |
| 物理方向箭头 | `chevron.left` / `chevron.right` | 同左 | 同左 |
