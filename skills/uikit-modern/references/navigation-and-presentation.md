# Navigation And Presentation

Use this reference when choosing between push, sheet, popover, or replacement presentation flows in a modern UIKit app.

## When To Use
- A new screen needs a clear relationship to the current context.
- Modal behavior, sheet detents, or popover anchoring is under discussion.
- Navigation stack bugs appear after mixing push and modal flows.
- Tab bars, sidebars, navigation-bar minimization, or iPhone Duo vertical bars affect the screen chrome.

## Preferred Choices
- Push for drill-down navigation inside an existing hierarchy.
- Present a sheet for focused tasks, editing, creation flows, or temporary branching work.
- Use a popover for anchored secondary content on supported contexts.
- Keep navigation-stack ownership clear. A child should not push onto an arbitrary stack it does not own.
- Use `UISheetPresentationController` detents as the iOS 15 baseline.

## Example

```swift
func presentFilters(from presenter: UIViewController) {
    let controller = FiltersViewController()
    controller.modalPresentationStyle = .pageSheet

    if let sheet = controller.sheetPresentationController {
        sheet.detents = [.medium(), .large()]
        sheet.prefersGrabberVisible = true
    }

    presenter.present(controller, animated: true)
}
```

## Push Vs Sheet Vs Popover
- Push: the next screen is part of the same navigation story.
- Sheet: the user is performing a task that can be dismissed and resumed from the current context.
- Popover: the user needs quick anchored detail or controls without taking over the full flow.

## iOS 27 Bars And Sidebars
- Control navigation-bar minimization with `navigationItem.navigationBarMinimization`.
- On iPhone, opt into a sidebar with `tabBarController.sidebar.preferredPlacement = .sidebar` only when the product wants that representation. Check `sidebar.isAvailable` before assuming the sidebar is showing.
- Use `prominentTabIdentifier` when one tab must stay visible while the tab bar collapses during scrolling.
- Host toolbar items on a navigation controller or tab container so iPhone Duo can present bars vertically. Custom `UIToolbar`, `UINavigationBar`, or `UITabBar` instances may not participate.
- Read `verticalBarEdge` when custom layout must avoid a vertical bar. Keep hardware-aligned vertical bars on the system-chosen edge instead of forcing them to the opposite side for RTL.

## Stack Integrity Rules
- Do not push the same semantic destination repeatedly without checking whether it is already on top.
- Avoid presenting from stale controllers that are no longer visible.
- Dismiss or delegate modal completion cleanly before mutating the underlying navigation stack.

## Availability And Fallback
- `UISheetPresentationController` detents and grabber configuration are baseline APIs on iOS 15.
- Avoid building custom fake detents unless the product requirement is explicit.

## Common Traps
- Using a modal where users expect the back gesture and stack history.
- Presenting a sheet from a controller that is already being dismissed.
- Pushing from deep child views that do not own routing decisions.
- Ignoring sheet configuration and then reimplementing medium-height behavior manually.
- Using idiom checks to decide between tab bar and sidebar instead of size class and the system sidebar availability APIs.
