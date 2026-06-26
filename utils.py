import os
import time
from pathlib import Path

def get_workspace_root() -> Path:
    """Returns the absolute path of the isolated workspace directory."""
    workspace = Path.cwd().resolve() / "workspace"
    workspace.mkdir(parents=True, exist_ok=True)
    return workspace

def normalize_and_validate_path(path_str: str) -> Path:
    """
    Normalizes a path and ensures it is within the workspace root.
    Raises ValueError if it attempts to access outside the workspace.
    """
    workspace_root = get_workspace_root()
    
    # Resolve the path to absolute, handling '..' and '.'
    target_path = Path(path_str)
    if not target_path.is_absolute():
        target_path = workspace_root / target_path
        
    resolved_path = target_path.resolve()
    
    # Check if the resolved path starts with the workspace root
    try:
        resolved_path.relative_to(workspace_root)
    except ValueError:
        raise ValueError(f"Access denied: Path '{path_str}' is outside the current workspace ({workspace_root}).")
        
    return resolved_path

def format_execution_time(seconds: float) -> str:
    """Formats seconds into a readable string."""
    if seconds < 1.0:
        return f"{seconds * 1000:.0f}ms"
    return f"{seconds:.2f}s"

class Timer:
    """Context manager for timing execution."""
    def __init__(self):
        self.start_time = 0.0
        self.duration = 0.0
        
    def __enter__(self):
        self.start_time = time.perf_counter()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.duration = time.perf_counter() - self.start_time
