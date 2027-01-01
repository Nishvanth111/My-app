import hashlib
import re
from pathlib import Path
from typing import Protocol

ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "csv", "json", "glb", "gltf", "stl", "obj", "step", "stp"}
CAD_CONVERSION_REQUIRED = {"step", "stp"}


class StorageProvider(Protocol):
    def save(self, key: str, content: bytes) -> str: ...
    def read(self, key: str) -> bytes: ...


class LocalFilesystemStorage:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, key: str, content: bytes) -> str:
        target = (self.root / key).resolve()
        if not target.is_relative_to(self.root.resolve()):
            raise ValueError("Invalid storage path traversal attempt")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        return str(target)

    def read(self, key: str) -> bytes:
        target = (self.root / key).resolve()
        if not target.is_relative_to(self.root.resolve()) or not target.exists():
            raise FileNotFoundError(f"Stored object not found: {key}")
        return target.read_bytes()


def sanitize_filename(filename: str) -> str:
    base = Path(filename).name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base).strip("._")
    return cleaned or "uploaded_file"


def validate_file_upload(filename: str, size_bytes: int, max_bytes: int) -> str:
    if size_bytes <= 0:
        raise ValueError("Uploaded file is empty")
    if size_bytes > max_bytes:
        raise ValueError(f"File exceeds maximum allowed size of {max_bytes} bytes")
    ext = Path(filename).suffix.lower().lstrip(".")
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: .{ext or 'none'}")
    return ext


def compute_sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()
