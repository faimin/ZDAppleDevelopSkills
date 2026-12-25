# iOS 27 UIKit 边界

Objective-C 语言本身没有被弃用。当前默认最低支持 iOS 15。用 iOS 27 SDK 构建时，下面这些 UIKit 约束会直接打到 Objective-C 工程。

## 启动与生命周期

- 从 iOS 27 起，用最新 SDK 构建的 App 必须采用 scene-based life cycle，否则无法启动。
- 采用 scene 之后，UIKit 不再调用 `applicationDidBecomeActive:`、`applicationWillResignActive:`、`applicationDidEnterBackground:`、`applicationWillEnterForeground:`。
- 不要 swizzle 这些 app-delegate 回调来承接前台逻辑；把工作移到对应的 `UISceneDelegate` 方法。
- 用 iOS 27 SDK 构建时，`Info.plist` 必须包含 launch screen：`UILaunchStoryboardName`、`UILaunchStoryboards`、`UILaunchScreen` 或 `UILaunchScreens`。

```objective-c
// 窗口挂到当前 scene，而不是假设只有一个全局 window。
- (void)scene:(UIScene *)scene
willConnectToSession:(UISceneSession *)session
      options:(UISceneConnectionOptions *)connectionOptions {
    UIWindowScene *windowScene = (UIWindowScene *)scene;
    self.window = [[UIWindow alloc] initWithWindowScene:windowScene];
    self.window.rootViewController = [RootViewController new];
    [self.window makeKeyAndVisible];
}
```

## 布局

- 不要用 `UIScreen.mainScreen`、`statusBarOrientation`、`userInterfaceIdiom` 做布局。
- 用当前 view / superview 尺寸、size class，以及 `windowScene.effectiveGeometry`。
- iOS 27.1 起，`UIView` 默认 `layoutMargins` 为 0。子视图要继承控制器边距时，设置 `preservesSuperviewLayoutMargins = YES`。

## 文本与 URL

- 双向文本选择使用 `selectedRanges`。`selectedRange` 在当前 SDK 已弃用。
- `canOpenURL:` 已弃用。直接 `openURL:options:completionHandler:` 并处理失败；能用 Universal Links 时不要依赖自定义 scheme 预检查。

## 观察

- 新代码优先 Observation 或带类型的 notification message。
- 遗留 KVO 仍可用，但不要和绕过 setter 的 ivar 写入混用。
