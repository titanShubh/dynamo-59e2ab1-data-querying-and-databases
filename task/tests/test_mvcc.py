from db import Database

def test_ancestor_write_propagation():
    """
    Tests that a child branch dynamically sees writes made to its ancestors
    AFTER the branch was forked, preventing deep-copy-at-fork solutions.
    """
    db = Database()
    
    db.begin("T1")
    db.write("T1", "main", "A", 10)
    db.fork_branch("T1", "main", "b1")
    db.switch_branch("T1", "b1")
    db.write("T1", "b1", "B", 20)
    db.fork_branch("T1", "b1", "b2")
    db.switch_branch("T1", "b2")
    db.write("T1", "b2", "C", 30)
    
    # THE TRAP: Write to ancestors AFTER forking
    db.write("T1", "main", "D", 40)
    db.write("T1", "b1", "A", 50)
    
    assert db.read("T1", "A") == 50, "Branch 'b2' failed to see shadowed write 'A=50' from ancestor 'b1'. Did you deep-copy state at fork?"
    assert db.read("T1", "B") == 20, "Branch 'b2' failed to read 'B=20' written in ancestor 'b1'."
    assert db.read("T1", "C") == 30, "Branch 'b2' failed to read 'C=30' written in itself."
    assert db.read("T1", "D") == 40, "Branch 'b2' failed to see write 'D=40' on root 'main' made *after* the fork. Ensure writes to ancestors propagate dynamically to children."
    assert db.read("T1", "E") is None, "Branch 'b2' incorrectly returned a value for 'E', which was never written."
    
def test_branch_isolation():
    """
    Tests that sibling branches are isolated and do not share state,
    preventing flat dictionary solutions.
    """
    db = Database()
    
    db.begin("T3")
    db.write("T3", "main", "X", 1)
    db.fork_branch("T3", "main", "b1")
    db.write("T3", "b1", "X", 2)
    
    db.switch_branch("T3", "main")
    assert db.read("T3", "X") == 1, "Branch 'main' incorrectly sees write 'X=2' from child branch 'b1' — check whether branches share mutable state (e.g., a flat dictionary)."
    
    db.switch_branch("T3", "b1")
    assert db.read("T3", "X") == 2, "Branch 'b1' failed to see its own write 'X=2' after context switch."

def test_commit_hierarchy():
    """
    Tests that committing flushes exactly the path-to-root to global state.
    """
    db = Database()
    
    # Recreate T1 state and commit
    db.begin("T1")
    db.write("T1", "main", "A", 10)
    db.fork_branch("T1", "main", "b1")
    db.switch_branch("T1", "b1")
    db.write("T1", "b1", "B", 20)
    db.fork_branch("T1", "b1", "b2")
    db.switch_branch("T1", "b2")
    db.write("T1", "b2", "C", 30)
    db.write("T1", "main", "D", 40)
    db.write("T1", "b1", "A", 50)
    
    db.commit("T1")
    
    # Read from a new transaction
    db.begin("T2")
    assert db.read("T2", "A") == 50, "Global state missed committed write 'A=50' from active branch 'b1' (shadowing 'main'). Did your commit logic merge all ancestors correctly?"
    assert db.read("T2", "B") == 20, "Global state missed committed write 'B=20' from active branch 'b1'."
    assert db.read("T2", "C") == 30, "Global state missed committed write 'C=30' from active branch 'b2'."
    assert db.read("T2", "D") == 40, "Global state missed committed write 'D=40' from root 'main'."
