# MVCC Snapshot Isolation with Branching Savepoints

You are implementing a simplified in-memory database that supports transactions with branching savepoints.

## Semantics

A transaction is an isolated unit of work that can build a complex history of writes before committing them to the global state. Unlike standard linear savepoints, this system supports "Forking Branches". 

- `begin(tx_id)`: Starts a new transaction. Every transaction automatically begins with a root branch named `"main"`. The current active branch for this transaction is `"main"`.
- `write(tx_id, branch_name, key, value)`: Writes a key-value pair to the specified branch of the transaction. A transaction may write to *any* of its existing branches at any time, not just the current one.
- `fork_branch(tx_id, parent_branch, new_branch)`: Creates a new branch named `new_branch` as a child of `parent_branch`. This does not change the current active branch.
- `switch_branch(tx_id, branch_name)`: Sets the current active branch for the transaction to `branch_name`.
- `read(tx_id, key)`: Resolves the value of a key based on the current active branch. It checks the current branch for the key. If not found, it checks the parent branch, and so on, traversing up the tree to `"main"`. If it's not in the path to the root, it falls back to the global committed state. If it doesn't exist globally, it returns `None`. Note that a child's write shadows an ancestor's write. Sibling branches are completely isolated from each other.
- `commit(tx_id)`: Commits the transaction. It merges all writes from the current active branch AND its ancestors (the path to the root) into the global state. Any branches that are NOT ancestors of the current active branch are discarded and their writes are ignored. The transaction is then removed from active transactions.

## Task
Implement the `Database` class in `environment/db.py`. Ensure that you properly maintain isolation between sibling branches and handle dynamic write propagation to children when an ancestor is updated.
