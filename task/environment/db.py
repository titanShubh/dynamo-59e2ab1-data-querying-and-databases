from typing import Optional, Any

class Database:
    def __init__(self):
        # Implement global state and active transactions
        pass
        
    def begin(self, tx_id: str) -> None:
        """Starts a transaction with a root branch 'main'."""
        pass
        
    def write(self, tx_id: str, branch: str, key: str, val: Any) -> None:
        """Writes a key-value pair to a specific branch."""
        pass
        
    def fork_branch(self, tx_id: str, parent: str, new_branch: str) -> None:
        """Creates a new branch as a child of an existing branch."""
        pass
        
    def switch_branch(self, tx_id: str, branch: str) -> None:
        """Switches the current active context to the specified branch."""
        pass
        
    def read(self, tx_id: str, key: str) -> Optional[Any]:
        """Reads a key using path-to-root visibility from the current branch."""
        pass
        
    def commit(self, tx_id: str) -> None:
        """Commits the active branch and its ancestors to global state."""
        pass
