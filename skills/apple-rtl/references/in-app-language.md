# 应用内语言与方向切换

## 选择切换方式

| 平台 | 系统语言入口 | 说明 |
| --- | --- | --- |
| iOS / iPadOS | 设置 > App > 语言（iOS 13+） | 改语言后 App 会重启。可用 `UIApplication.openSettingsURLString` 跳转，并用状态恢复还原上下文。`UIPrefersShowingLanguageSettings` 可让语言项始终显示。 |
| macOS | 系统设置 > 语言与地区 > 应用程序 | 改语言后需重启该 App。 |
| watchOS | 跟随配对 iPhone 的每 App 语言 | 伴侣 iPhone App 的语言设置会同步到 watch App。 |
| tvOS / visionOS | 跟随系统语言 | 没有与 iOS 对等的每 App 语言设置页。 |
| Mac Catalyst | 按 iOS 每 App 语言模型，同时受 macOS 语言设置影响 | 验收时分别检查 iPad 与 Mac 语言入口。 |

产品接受跳转设置并重启时，优先系统入口，不要手写 `AppleLanguages`。Apple 在 WWDC19 明确不建议在代码里手动改应用语言，因为字体回退和系统组件语言匹配由系统处理。

已明确要求应用内立即切换时，分别处理本地化资源、界面环境方向和控件内容语义。

## 资源、环境和刷新

1. 以应用选中的语言为统一输入，持久化后从项目现有入口选择本地化文本、图片和服务端内容。语言变化后重新加载旧页面已绑定的资源。日期、数字和地区格式沿用产品既有策略，分别检查语言和格式偏好。
2. 从应用实际使用的本地化确定方向。优先用 `Locale.Language(identifier:).characterDirection`（iOS 16+ / macOS 13+）；更早系统可用已弃用的 `Locale.characterDirection(forLanguage:)` 或 `NSLocale.characterDirection(forLanguage:)`。
3. 选择需要共享方向的最近公共祖先。需要覆盖同一场景的主界面和附加窗口时，在 UIKit 上覆盖该 `UIWindowScene`。只影响局部时可选具体窗口、控制器、视图或呈现控制器。新建的 scene 和各自的窗口也要获得当前语言状态。
4. 更新可见界面并触发布局。按项目现有方式保留当前导航路径和编辑状态。方向覆盖刚设置时，下层视图可能尚未更新 trait。在布局阶段读取局部方向，或者注册方向 trait 变化并使依赖方向的布局失效。

局部覆盖和资源切换不会更改 `UIApplication.shared.userInterfaceLayoutDirection` 或 `NSApp.userInterfaceLayoutDirection`，也不会切换系统进程的语言。系统控件、系统提供的文案和以应用级方向为输入的第三方控件，可能和业务界面的语言或方向不同。逐一验证需要依赖的组件。

用户语言偏好优先读 `Locale.preferredLocales`（iOS 26+ / macOS 26+ 等）；该值已计入每 App 语言覆盖。`Locale.preferredLanguages` 目前仍可用且文档未标记弃用，但 Apple 在 WWDC25 表示未来可能弃用。

## UIKit 方向覆盖

以下示例假设 App 已决定界面方向。用同一个语言状态同步资源和覆盖值。保留项目原有的非方向 trait 覆盖。

```swift
import UIKit

@available(iOS 17.0, tvOS 17.0, *)
@MainActor
func updateSceneDirection(
    _ direction: UITraitEnvironmentLayoutDirection?,
    in scene: UIWindowScene
) {
    if let direction {
        // 按场景统一覆盖后代的环境方向。visionOS 上 UIWindowScene 同样提供 traitOverrides。
        scene.traitOverrides.layoutDirection = direction
    } else {
        // 移除方向覆盖后恢复继承，同时保留其他 trait 覆盖。
        scene.traitOverrides.remove(UITraitLayoutDirection.self)
    }
}
```

`traitOverrides` 也存在于 `UIView`、`UIViewController`、`UIWindow` 和 `UIPresentationController`。只改局部时，覆盖最近的目标对象，不要无故抬到 scene。

在 iOS 10–16，父容器使用 `setOverrideTraitCollection(_:forChild:)` 设置直接子控制器的 trait 覆盖。传入已有的其他覆盖项，再把方向放到最后。移除语言覆盖时恢复此前的覆盖值，无其他覆盖时传 `nil`。这个 API 的作用域随该子控制器的层级，独立窗口和其他容器需要各自接入。这些旧 API 已在 iOS 17 标记弃用。

```swift
import UIKit

@available(iOS, introduced: 10.0, obsoleted: 17.0)
@MainActor
func updateChildDirection(
    _ direction: UITraitEnvironmentLayoutDirection?,
    in container: UIViewController,
    for child: UIViewController,
    baseOverride: UITraitCollection?
) {
    guard let direction else {
        // 移除语言覆盖时恢复容器原有的覆盖值。
        container.setOverrideTraitCollection(baseOverride, forChild: child)
        return
    }

    // 将方向覆盖放在最后，保留已有的其他 trait 值。
    let directionOverride = UITraitCollection(layoutDirection: direction)
    let overrides = [baseOverride, directionOverride].compactMap { $0 }
    container.setOverrideTraitCollection(
        UITraitCollection(traitsFrom: overrides),
        forChild: child
    )
}
```

`baseOverride` 来自容器中已有的覆盖配置。把子控制器的整个 `traitCollection` 当成基线会固定本应继续继承的值。切换至应用内选定的 LTR 语言时应显式设置 `.leftToRight`。用户回到跟随系统时才移除应用内方向覆盖。

iOS 17+ 监听方向变化用 `registerForTraitChanges([UITraitLayoutDirection.self], ...)`，不要依赖已过时的全局刷新假设。

## SwiftUI 方向覆盖

```swift
import SwiftUI

struct LanguageRoot<Content: View>: View {
    let direction: LayoutDirection
    let content: Content

    var body: some View {
        // 应用内即时切换时，根视图同时注入语言环境和布局方向。
        content
            .environment(\.layoutDirection, direction)
    }
}
```

局部需要保持物理方向时，只覆盖该子树的 `layoutDirection`。不要在每个叶子视图重复覆盖。

## AppKit 即时切换注意点

`NSView.userInterfaceLayoutDirection` 默认跟随 `NSApp.userInterfaceLayoutDirection`。应用内即时切换且不重启时，系统 App 级方向可能仍是启动语言。需要：
- 重载本地化资源；
- 在自定义视图和需要固定方向的控件上显式设置 `userInterfaceLayoutDirection`；
- 刷新菜单、工具栏和窗口内容。

标准 AppKit 控件在系统语言路径下会自动镜像。应用内即时切换不是系统支持的一等路径，必须逐个窗口验收。

## 验收场景

| 场景 | 检查结果 |
| --- | --- |
| 系统保持 LTR，App 内选 RTL，然后切回 LTR | 资源和布局一起更新。定向控件保留语义，导航位置及输入状态保留。 |
| 系统为 RTL，App 内选 LTR，再恢复跟随系统 | 选中 LTR 时显式覆盖。恢复继承后环境回到系统方向，旧缓存的文案和图标刷新。 |
| 切换前已打开模态页，切换后新建场景或附加窗口 | 已有和新建界面都按各自覆盖范围更新。检查自定义弹层、系统组件和第三方控件。 |
| 旋转、场景尺寸变化或目标设备的不同窗口形态 | 检查安全区、导航和内容的位置。定位问题时记录受影响视图的环境方向、语义和最终方向。 |
| watchOS 伴侣 App 改语言 | iPhone 每 App 语言变更后，手表界面语言和方向一起更新。 |

## Apple 资料

- 系统每 App 语言：[WWDC19 Creating Great Localized Experiences with Xcode 11](https://developer.apple.com/videos/play/wwdc2019/403/)；[WWDC24 Build multilingual-ready apps](https://developer.apple.com/videos/play/wwdc2024/10185/)；[Apple Localization](https://developer.apple.com/localization/)。
- 系统匹配 App 本地化的规则：[QA1828 How iOS Determines the Language For Your App](https://developer.apple.com/library/archive/qa/qa1828/_index.html)。
- UIKit trait：[WWDC23 Unleash the UIKit trait system](https://developer.apple.com/videos/play/wwdc2023/10057/)。
- 语言发现与 locale：[WWDC25 Enhance your app’s multilingual experience](https://developer.apple.com/videos/play/wwdc2025/222/)。
