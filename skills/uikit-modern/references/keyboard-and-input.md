# Keyboard And Input

Use this reference when text fields, text views, search bars, or inline editors must stay visible and predictable while the keyboard appears, changes size, or moves across scenes.

## When To Use
- A screen contains editable controls near the bottom of the viewport.
- Scroll views need to keep the active field visible during editing.
- Manual frame shifting or notification-only keyboard code is causing overlap regressions.

## Preferred Modern Choices
- Use `UIKeyboardLayoutGuide` for keyboard-safe bottom constraints. This is the iOS 15 baseline.
- Coordinate keyboard movement with scroll views through content inset or focused-item visibility updates.
- Move first responder deliberately during submit, next, or validation transitions.
- Prefer directional anchors and layout guides when expressing the surrounding input layout.
- Keep notification-based fallback code only when a legacy container cannot express the layout with the guide.

## Example

```swift
final class ComposerViewController: UIViewController {
    private let textField = UITextField()
    private let sendButton = UIButton(type: .system)

    override func viewDidLoad() {
        super.viewDidLoad()
        view.addSubview(textField)
        view.addSubview(sendButton)

        textField.translatesAutoresizingMaskIntoConstraints = false
        sendButton.translatesAutoresizingMaskIntoConstraints = false

        NSLayoutConstraint.activate([
            textField.leadingAnchor.constraint(equalTo: view.layoutMarginsGuide.leadingAnchor),
            textField.trailingAnchor.constraint(equalTo: sendButton.leadingAnchor, constant: -12),
            sendButton.trailingAnchor.constraint(equalTo: view.layoutMarginsGuide.trailingAnchor),
            sendButton.centerYAnchor.constraint(equalTo: textField.centerYAnchor),
            textField.bottomAnchor.constraint(equalTo: view.keyboardLayoutGuide.topAnchor, constant: -12)
        ])
    }
}
```

On iOS 27.1 and later, default `UIView.layoutMargins` are zero. If this screen needs the view controller’s system minimum margins, set `preservesSuperviewLayoutMargins = true` on the relevant subview or constrain to `view.layoutMarginsGuide` from the controller’s root view.

## Scroll View Coordination
- If the active editor lives inside a scroll view, ensure the focused rect can scroll above the keyboard-safe area.
- Keep insets and scroll indicators in sync if manual adjustments are still required.
- Avoid fighting the system by animating both constraints and manual frame changes at the same time.

## Layout Defaults
- Prefer `leadingAnchor` and `trailingAnchor` over left and right anchors.
- Prefer `UILayoutGuide` for non-rendering spacing or alignment helpers instead of adding empty `UIView` instances.

## First Responder Transitions
- Use the return key and explicit next or submit behavior to move focus predictably.
- Resign first responder on dismissal or scene deactivation only when doing so does not discard user intent.

## Fallback Strategies
- Use keyboard notifications only when the layout cannot be expressed with a keyboard guide, such as legacy container structures that are not yet modernized.
- Keep fallback code localized to one coordinator or controller instead of scattering notification handlers everywhere.

## Common Traps
- Pinning input bars to the safe area and expecting the keyboard to avoid them automatically.
- Updating `view.frame.origin.y` directly, which fights rotation, sheets, and multitasking.
- Forgetting scroll indicator insets when content inset changes.
- Forcing first responder changes during validation failures and creating focus loops.
- Assuming default `layoutMargins` still inset content on iOS 27.1 and later.
