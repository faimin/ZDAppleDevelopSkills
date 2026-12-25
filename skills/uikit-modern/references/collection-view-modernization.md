# Collection View Modernization

Use this reference when moving list or grid UI away from `reloadData`, hand-managed arrays, and large delegate-driven mutation paths.

## When To Use
- A table or collection view is doing frequent inserts, deletes, reorders, or mixed-content updates.
- Cell configuration logic is spread across `cellForItemAt`, `willDisplay`, and custom reset code.
- A list now needs sections, headers, accessories, swipe actions, or a later path to grid layouts.
- You want one surface that can cover list-style and grid-style presentation without separate infrastructure.

## Preferred Modern Choices
- For new complex list and grid work, prefer `UICollectionView`.
- Prefer `UICollectionViewDiffableDataSource` and `NSDiffableDataSourceSnapshot` over manual index-path bookkeeping.
- Use list-style collection views for settings, inbox, sidebar, and grouped list surfaces.
- Replace ad hoc registration with `UICollectionView.CellRegistration`.
- Replace broad `reloadData` calls with diffable snapshot application.
- Keep `UITableView` when the screen is a simple, stable list and there is no clear modernization payoff.
- On the current iOS 15 baseline, list configurations, cell registrations, and content or background configurations are available by default.

## Migration Path
1. Keep the old screen behavior, but define stable item identifiers first.
2. Move cell creation into registrations.
3. Introduce a diffable data source while preserving the visible layout.
4. Convert simple vertical lists to `UICollectionLayoutListConfiguration`.
5. Adopt compositional layout only where custom structure is needed.

## Example

```swift
final class MessagesViewController: UIViewController {
    enum Section: Hashable {
        case inbox
    }

    struct Message: Hashable {
        let id: UUID
        let title: String
        let preview: String

        func hash(into hasher: inout Hasher) {
            hasher.combine(id)
        }

        static func == (lhs: Message, rhs: Message) -> Bool {
            lhs.id == rhs.id
        }
    }

    private lazy var collectionView = UICollectionView(
        frame: .zero,
        collectionViewLayout: makeLayout()
    )

    private var dataSource: UICollectionViewDiffableDataSource<Section, Message>?

    override func viewDidLoad() {
        super.viewDidLoad()
        view.addSubview(collectionView)
        collectionView.frame = view.bounds
        collectionView.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        configureDataSource()
    }

    private func makeLayout() -> UICollectionViewLayout {
        let configuration = UICollectionLayoutListConfiguration(appearance: .insetGrouped)
        return UICollectionViewCompositionalLayout.list(using: configuration)
    }

    private func configureDataSource() {
        let registration = UICollectionView.CellRegistration<UICollectionViewListCell, Message> {
            cell, _, message in
            var content = cell.defaultContentConfiguration()
            content.text = message.title
            content.secondaryText = message.preview
            cell.contentConfiguration = content
        }

        dataSource = UICollectionViewDiffableDataSource<Section, Message>(
            collectionView: collectionView
        ) { collectionView, indexPath, message in
            collectionView.dequeueConfiguredReusableCell(
                using: registration,
                for: indexPath,
                item: message
            )
        }
    }

    func render(messages: [Message]) {
        var snapshot = NSDiffableDataSourceSnapshot<Section, Message>()
        snapshot.appendSections([.inbox])
        snapshot.appendItems(messages, toSection: .inbox)
        dataSource?.apply(snapshot, animatingDifferences: true)
    }
}
```

## When Table Views Remain Acceptable
- The UI is a straightforward single-column list with stable behavior.
- Existing table view code is already correct, readable, and cheap to maintain.
- Features like orthogonal sections, mixed grids, or modern list accessories are not needed.

## Availability Note
- Current skill guidance treats iOS 15 as the default minimum. Do not add iOS 13 registration fallbacks unless the task is explicitly maintaining unsupported legacy code.

## Common Traps
- Moving to `UICollectionView` but still calling `reloadData` for every state change.
- Keeping index-path-based business logic after adopting diffable identifiers.
- Letting mutable display fields like `title` or `preview` define item identity.
- Leaving tap handling on arbitrary subviews when collection selection or `UIControl` would express intent more clearly.
- Building custom cells for standard list rows that could use content configurations.
- Replacing a stable `UITableView` only for fashion, not for a concrete maintenance or feature gain.
