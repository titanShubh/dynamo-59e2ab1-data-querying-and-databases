from typing import Optional, Any

class Database:
    def __init__(self):
        self.global_state = {}
        self.txs = {}
        
    def begin(self, tx_id: str) -> None:
        self.txs[tx_id] = {
            "current_branch": "main",
            "branches": {"main": {"parent": None, "writes": {}}}
        }
        
    def write(self, tx_id: str, branch: str, key: str, val: Any) -> None:
        self.txs[tx_id]["branches"][branch]["writes"][key] = val
        
    def fork_branch(self, tx_id: str, parent: str, new_branch: str) -> None:
        self.txs[tx_id]["branches"][new_branch] = {"parent": parent, "writes": {}}
        
    def switch_branch(self, tx_id, branch: str) -> None:
        self.txs[tx_id]["current_branch"] = branch
        
    def read(self, tx_id: str, key: str) -> Optional[Any]:
        tx = self.txs[tx_id]
        curr = tx["current_branch"]
        while curr is not None:
            if key in tx["branches"][curr]["writes"]:
                return tx["branches"][curr]["writes"][key]
            curr = tx["branches"][curr]["parent"]
        return self.global_state.get(key, None)
        
    def commit(self, tx_id: str) -> None:
        tx = self.txs[tx_id]
        curr = tx["current_branch"]
        path = []
        while curr is not None:
            path.append(curr)
            curr = tx["branches"][curr]["parent"]
        path.reverse() # root to leaf to ensure children overwrite parents correctly
        
        for branch in path:
            for k, v in tx["branches"][branch]["writes"].items():
                self.global_state[k] = v
        
        del self.txs[tx_id]
