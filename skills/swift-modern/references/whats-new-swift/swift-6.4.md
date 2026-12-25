# Swift 6.4

## Major Changes
According to the official Swift 6.4 release announcement and WWDC26, this release makes everyday app code clearer while deepening interoperability and package builds. Key additions include:

- optional `some` and `any` types without extra parentheses, such as `some Rocket?`
- `@diagnose` for source-level warning control on a declaration
- `anyAppleOS` availability and `#if os(anyAppleOS)` for aligned Apple platform versions
- async calls inside `defer`, plus `withTaskCancellationShield` for short cleanup regions that must finish after cancellation
- a warning when a concurrency task silently ignores a thrown error
- `weak let` to help `Sendable` checking, and `~Sendable` to state that a type is not sendable
- `@Observable` fine-grained change notifications
- Swift Testing interoperability with XCTest assertions, `CustomTestReflectable`, repeatable test cases, and `Transferable` attachments
- Swift Build as the default SwiftPM build platform
- `Subprocess` 1.0
- `ProgressManager` async support in Foundation

## Why It Matters
Xcode 27 ships Swift 6.4. For app teams, the practical impact is clearer availability attributes, safer cancellation cleanup, better test migration, and fewer optional-existential parentheses. Library and tooling authors also get SwiftPM build unification and broader C, C++, Java, Wasm, and Embedded Swift support.

## Migration Notes
- Use `@available(anyAppleOS 27, *)` when the same OS version applies across the Apple platforms you ship.
- Use `@diagnose` to silence or elevate a warning on one declaration instead of changing project-wide warning flags.
- Put short, must-finish cleanup in `withTaskCancellationShield`, and keep the shielded region small.
- Prefer `weak let` over `@unchecked Sendable` when the only blocker was a weak stored property.
- When migrating tests, XCTest assertions called from Swift Testing now report as issues, and `#expect` can be used from XCTest helpers.
- Treat SwiftPM’s Swift Build default as the current package build baseline when evaluating CI.

## Compatibility Risks
- Cancellation shields can hide real cancellation bugs if used as a general escape hatch.
- `@diagnose` can hide deprecation or strict-memory warnings that should have been fixed.
- `anyAppleOS` is convenient only when the availability really lines up; carve-outs still need platform-specific attributes.
- Swift 6.5 is in development and is not part of this baseline.

Sources:
- https://www.swift.org/blog/swift-6.4-released/
- https://developer.apple.com/videos/play/wwdc2026/262/
- https://developer.apple.com/documentation/xcode-release-notes/xcode-27-release-notes
Last verified: 2026-12-25
