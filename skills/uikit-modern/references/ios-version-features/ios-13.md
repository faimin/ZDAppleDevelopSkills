# iOS 13 UIKit Notes

These notes are historical. Xcode 26 and Xcode 27 list iOS 15 as the lowest deployment target for App Store Connect uploads, and starting April 2027 App Store Connect requires iOS and iPadOS apps to target iOS 15 or later. Do not write new iOS 13 fallbacks for current iOS 15 baseline work.

## Major Additions
- `UICollectionViewCompositionalLayout` established the modern collection-view layout baseline for lists, grids, and mixed sections.
- `UICollectionViewDiffableDataSource` and `NSDiffableDataSourceSnapshot` introduced snapshot-driven updates and stable item identity.
- The scene lifecycle split app lifecycle from window-scene lifecycle, which changed how UIKit apps manage activation, windows, and presentation roots.

## Recommended Usage
- Use these notes only when reading older code that still mentions iOS 13 APIs.
- Current screens should assume compositional layout, diffable identity, and scene lifecycle as already available.

## Compatibility Risks
- Assuming a single window or a single foreground scene causes lifecycle and presentation bugs.
- Treating diffable identity as display state instead of stable identity still breaks animations.
- Mixing old delegate mutation with snapshots leads to hard-to-debug list state drift.
