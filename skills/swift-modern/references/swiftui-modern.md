# SwiftUI Modern

Use this file when the task is about SwiftUI state, lists, toolbars, documents, or layout on current Apple platforms.

## When to use
- Designing SwiftUI screens that own local or shared state.
- Updating toolbars, lists, grids, or documents for the 2027 releases.
- Deciding between SwiftUI containers and a UIKit host in a UIKit-first app.

## Preferred modern choices
- Prefer `@Observable` models and explicit ownership over `ObservableObject` for new SwiftUI state when the deployment target is iOS 17 or later. On the iOS 15 baseline, keep `ObservableObject` until the target can move to iOS 17.
- Prefer system containers such as `NavigationStack`, `TabView`, lists, and arrangement views before custom layout math.
- Drive layout from size classes and the current container size. Do not use idiom or interface orientation as the layout source of truth.
- Keep SwiftUI as a secondary UI layer in UIKit-first apps unless the screen is a new standalone flow and the deployment target allows it.

## 2027 release changes
- After building with Xcode 27, `@State` uses the `State()` macro. Class values stored in `@State` initialize once per view lifetime.
- `ContentBuilder` is the unified builder replacing several type-specific builders such as `ToolbarContentBuilder`.
- Toolbars can use `visibilityPriority(_:)`, `ToolbarOverflowMenu`, `topBarPinnedTrailing`, and `toolbarMinimizationBehavior(_:for:)`.
- Reordering works beyond `List` with `reorderable()` and `reorderContainer(for:isEnabled:move:)`.
- Swipe actions can be attached outside `List` with `swipeActions` and `swipeActionsContainer()`.
- `AsyncImage` caches downloads with standard HTTP caching. Customize with a `URLRequest` or `asyncImageURLSession(_:)`.
- New document apps should prefer `ReadableDocument` and `WritableDocument`. `FileDocument` is deprecated.
- Alerts and confirmation dialogs support item-binding presentation, similar to sheets.
- A tab can use the `prominent` role to stay in a separate trailing position.
- Menu item symbol images are hidden by default in many contexts. Use `.labelStyle(.titleAndIcon)` when the image must stay visible.
- On iOS 27.1 and later, use `ArrangementView`, `ReservedRegion`, and `onHingeChange` for iPhone Duo layouts. Query reserved regions with the `layoutDirectionBehavior` that matches whether the surrounding layout already mirrors for RTL.

## Common traps
- Recreating an `@Observable` model in a child view instead of anchoring it in the owner.
- Assuming `@State` class initialization still happens eagerly on every view value recreation.
- Building new document flows on `FileDocument`.
- Manually mirroring a custom `Layout` after SwiftUI already flipped coordinates.
- Using `GeometryReader` first when reserved regions, size classes, or arrangement views already describe the available space.
