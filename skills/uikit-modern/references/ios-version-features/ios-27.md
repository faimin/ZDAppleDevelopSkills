# iOS 27 UIKit Notes

## Major Additions
- Beginning in iOS 27, apps built with the latest SDK must adopt the UIKit scene-based life cycle or they fail to launch. See [Transitioning to the UIKit scene-based life cycle](https://developer.apple.com/documentation/uikit/transitioning-to-the-uikit-scene-based-life-cycle).
- iPhone apps are fully resizable on iPad and in iPhone Mirroring on Mac. Layout should follow size classes and scene or view geometry.
- `UICollectionViewCompositionalLayoutSectionProvider` closures participate in automatic observation tracking.
- Navigation bars can minimize while scrolling. Control this with `UINavigationItem.navigationBarMinimization`, which replaces `barMinimizeBehavior` and `barMinimizationSafeAreaAdjustment`.
- iPhone apps can opt into a sidebar with `tabBarController.sidebar.preferredPlacement = .sidebar`. Check `sidebar.isAvailable`. Use `prominentTabIdentifier` to keep one tab visible when the tab bar collapses.
- `UIScene.extendStateRestoration` and `UIScene.completeStateRestoration` extend state restoration across background-to-foreground transitions.
- Starting with iOS 27.1, iPhone Duo layouts use `UIArrangementViewController`, `UIView.ReservedRegion`, `UIHingeInteraction`, and vertical bar traits such as `verticalBarEdge`.
- Starting with iOS 27.1, the default `layoutMargins` of a `UIView` are zero. A subview inherits a view controller’s system minimum margins only when `preservesSuperviewLayoutMargins` is `true`.

## Recommended Usage
- Migrate app-delegate UI lifecycle callbacks to `UISceneDelegate` / `UIWindowSceneDelegate`. After adoption, UIKit no longer calls the old app-delegate foreground and background methods.
- Replace `UIScreen.main` with the screen from `window.windowScene`, replace screen scale with `traitCollection.displayScale`, and replace screen bounds with the view, superview, or `windowScene.effectiveGeometry`.
- Use size classes instead of `userInterfaceIdiom` or interface orientation. An iPhone app running on iPad or in iPhone Mirroring can stay in the phone idiom while the window is fully resizable.
- Let standard bars adopt the current Liquid Glass appearance, then re-evaluate any previous override of `UIScrollEdgeEffect` `.automatic`.
- Prefer system containers such as tab bars, navigation stacks, split views, and `UIArrangementViewController` before writing custom fold or mirroring layout math.
- For custom Duo layouts, query `reservedRegions(kind:options:)` for `.occlusion` and `.division`, and keep interactive content out of those frames.

## Migration Notes
- Build with the iOS 27 SDK first, then audit scene lifecycle, launch screen, and adaptivity before restyling bars.
- Apps built with the iOS 27 SDK must include a launch screen. `Info.plist` needs one of `UILaunchStoryboardName`, `UILaunchStoryboards`, `UILaunchScreen`, or `UILaunchScreens`.
- External noninteractive display scenes are no longer offered automatically. Register `UISceneAccessory.externalNonInteractive` when the app still needs that content.
- Menu element images are hidden by default in some iPadOS and macOS menu contexts. Use `UIMenuElement.preferredImageVisibility` when an image must remain visible.
- Presented view controllers inherit traits by walking the presentation superview chain. Custom `UIPresentationController` subclasses that assumed a direct presentation-controller trait jump may need to update trait propagation.
- `canOpenURL:` is deprecated. Attempt to open the URL and handle failure. Prefer Universal Links over custom URL schemes.
- Deprecated `UIApplication` status bar accessors can return NaN or null when built with the iOS 27 SDK. Use scene and trait APIs instead.
- Drag sessions can start without a user gesture when Siri loads content. Do not present modal UI or start drag animations from `dragInteraction(_:sessionWillBegin:)`.

## Compatibility Risks
- Keeping app-delegate lifecycle code after building with the iOS 27 SDK can prevent launch.
- Using idiom or orientation for layout produces the wrong interface in iPhone Mirroring, where the reported orientation can stay portrait while the window aspect ratio changes.
- Reading `UIScreen.main.bounds` is wrong when the scene is not on the main screen.
- Assuming `layoutMargins` still provide the old default inset will collapse spacing on iOS 27.1 and later.
- Custom bars that are not hosted by a navigation or tab container may fail to participate in vertical bar presentation on iPhone Duo.

Sources:
- https://developer.apple.com/documentation/updates/uikit
- https://developer.apple.com/documentation/uikit/transitioning-to-the-uikit-scene-based-life-cycle
- https://developer.apple.com/documentation/ios-ipados-release-notes/ios-ipados-27-release-notes
- https://developer.apple.com/videos/play/wwdc2026/278/
- https://developer.apple.com/documentation/technologyoverviews/preparing-your-app-for-iphone-duo
- https://developer.apple.com/documentation/ios-ipados-release-notes/ios-ipados-27_2-release-notes
Last verified: 2026-12-25
