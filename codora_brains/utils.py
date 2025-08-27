import os

def ensure_directory(path: str) -> None:
    """Ensure a directory exists"""
    try:
        os.makedirs(path, exist_ok=True)
    except Exception as e:
        print(f"[Error] Failed to create directory {path}: {str(e)}")
        raise

def write_file(path: str, content: str) -> None:
    """Write content to a file"""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(content)
        print(f"[Utils] Wrote file: {path}")
    except Exception as e:
        print(f"[Error] Failed to write file {path}: {str(e)}")
        raise