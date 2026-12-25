# iOS 14 UIKit Notes

These notes are historical. The current default minimum is iOS 15, so list configurations, cell registrations, and content or background configurations are baseline APIs rather than optional upgrades.

## Major Additions
- `UICollectionLayoutListConfiguration` added list-style collection views as a first-class UIKit pattern.
- `UICollectionView.CellRegistration` and supplementary registrations reduced manual reuse plumbing.
- `UIListContentConfiguration` and `UIBackgroundConfiguration` moved UIKit further toward configuration-driven cells and views.

## Recommended Usage
- Prefer list-style `UICollectionView` screens over new `UITableView` work when you need grouped lists, accessories, and a future path to mixed layouts.
- Use registrations and content or background configurations instead of hand-resetting labels, image views, and backgrounds during reuse.
- Keep cell subclasses focused on truly custom layouts rather than standard list rows.

## Compatibility Risks
- Mixing configuration-driven cells with old ad hoc mutation patterns can leave reused state inconsistent.
- Treating list configuration as purely cosmetic misses its structural value for standard spacing, accessories, and swipe behavior.
