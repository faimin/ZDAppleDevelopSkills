# iOS 15 UIKit Notes

iOS 15 is the current default minimum deployment target. Xcode 26 and Xcode 27 list iOS 15 as the lowest deployment target for App Store Connect uploads. Xcode 27 supports iOS 15 through iOS 27. Starting April 2027, App Store Connect requires iOS and iPadOS apps to target iOS 15 or later.

## Major Additions
- `UIKeyboardLayoutGuide` gave UIKit a constraint-based way to keep controls clear of the keyboard.
- UIKit continued its configuration-driven direction with `UIButton.Configuration` and stronger button and menu composition patterns.
- Sheet presentation became a mainstream controller pattern through `UISheetPresentationController` and standard detents.
- `reconfigureItems(_:)` became available for same-identity content refreshes in diffable data sources.

## Recommended Usage
- Prefer `UIKeyboardLayoutGuide` over frame shifting or notification-only keyboard handling.
- Use configuration-driven buttons and menus so standard controls adapt better to system appearance and state changes.
- Favor standard sheet presentation over custom half-sheet containers for editing and focused tasks.
- Use `reconfigureItems(_:)` when the identifier stays the same and only the displayed content changed.

## Migration Notes
- When raising an older screen to the current iOS 15 baseline, replace keyboard-notification layout and manual cell reuse first.
- Replace one-off button styling code with configuration-based styling gradually; do not mix multiple state systems in the same control tree.

## Compatibility Risks
- Menu and button configuration logic can become inconsistent if part of the screen still mutates subviews directly.
- Custom modal containers age poorly once standard sheets and keyboard-safe guides are available.
