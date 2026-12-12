import re
import shutil
from pathlib import Path
from typing import Optional

from .db import CONTENT_DIR, PENDRIVE_DATA_DIR


def storage_segment(value: str) -> str:
    segment = re.sub(r"[^\w-]+", "-", value.strip().casefold()).strip("_-")
    return segment or "unnamed"


def module_storage_dir(subject: str, level: str, module_id: str, module_title: str) -> Path:
    root = CONTENT_DIR.resolve()
    pendrive_root = PENDRIVE_DATA_DIR.resolve()
    if not root.is_relative_to(pendrive_root):
        raise ValueError("Subject storage root is outside pendrive storage")
    subject_segment = storage_segment(subject)
    if subject_segment == "presentations":
        subject_segment = "subject-presentations"
    module_dir = (
        root
        / subject_segment
        / "levels"
        / storage_segment(level)
        / "modules"
        / f"{storage_segment(module_title)}-{storage_segment(module_id)}"
    ).resolve()
    if not module_dir.is_relative_to(root):
        raise ValueError("Module storage path is outside pendrive storage")
    return module_dir


def module_storage_relative_path(subject: str, level: str, module_id: str, module_title: str) -> str:
    return module_storage_dir(subject, level, module_id, module_title).relative_to(CONTENT_DIR.resolve()).as_posix()


def ensure_module_directories(subject: str, level: str, module_id: str, module_title: str) -> Path:
    module_dir = module_storage_dir(subject, level, module_id, module_title)
    (module_dir / "videos").mkdir(parents=True, exist_ok=True)
    (module_dir / "presentations").mkdir(parents=True, exist_ok=True)
    return module_dir


def relocate_module_directory(
    module_id: str,
    old_subject: str,
    old_level: str,
    old_title: str,
    new_subject: str,
    new_level: str,
    new_title: str,
) -> Optional[tuple[Path, Path]]:
    old_dir = module_storage_dir(old_subject, old_level, module_id, old_title)
    new_dir = module_storage_dir(new_subject, new_level, module_id, new_title)
    if old_dir == new_dir or not old_dir.exists():
        return None
    if new_dir.exists():
        raise FileExistsError(f"Module storage directory already exists: {new_dir}")
    new_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(old_dir), str(new_dir))
    return old_dir, new_dir


def rollback_module_directory_move(move: Optional[tuple[Path, Path]]) -> None:
    if move is None:
        return
    old_dir, new_dir = move
    if new_dir.exists() and not old_dir.exists():
        old_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(new_dir), str(old_dir))


def resolve_media_path(
    subject: str,
    level: str,
    module_id: str,
    module_title: str,
    relative_file: Optional[str],
    file_name: Optional[str],
    legacy_dir: Path,
) -> Path:
    module_dir = module_storage_dir(subject, level, module_id, module_title)
    if relative_file:
        relative_path = Path(relative_file)
        if relative_path.is_absolute() or ".." in relative_path.parts:
            raise ValueError("Media path is outside its module directory")
        if len(relative_path.parts) > 1:
            candidate = (module_dir / relative_path).resolve()
            if candidate.is_relative_to(module_dir) and candidate.is_file():
                return candidate

    filename = Path(file_name or "").name
    legacy_root = legacy_dir.resolve()
    legacy_file = (legacy_root / filename).resolve()
    if filename and legacy_file.is_relative_to(PENDRIVE_DATA_DIR.resolve()):
        return legacy_file
    return module_dir / "missing-media-file"