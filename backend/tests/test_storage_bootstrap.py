import ctypes
import sqlite3
from pathlib import Path
from types import SimpleNamespace

import pytest

from backend import storage_bootstrap


def _create_database(path: Path, user_count: int = 1) -> None:
    connection = sqlite3.connect(path)
    try:
        connection.execute("CREATE TABLE users (id INTEGER PRIMARY KEY)")
        connection.executemany("INSERT INTO users DEFAULT VALUES", [()] * user_count)
        connection.commit()
    finally:
        connection.close()


def test_migrate_existing_data_verifies_and_copies_database_and_uploads(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _create_database(tmp_path / "roll_call.db", user_count=2)
    media = tmp_path / "uploads" / "presentations"
    media.mkdir(parents=True)
    (media / "deck.pptx").write_bytes(b"presentation data")
    volume = tmp_path / "usb"
    volume.mkdir()
    monkeypatch.setattr(storage_bootstrap, "volume_roots", lambda project_dir: [volume])

    destination = storage_bootstrap.migrate_existing_data(tmp_path, volume)

    assert storage_bootstrap.has_valid_marker(destination)
    assert storage_bootstrap._table_counts(destination / "roll_call.db") == {"users": 2}
    assert (destination / "uploads" / "presentations" / "deck.pptx").read_bytes() == b"presentation data"
    storage_bootstrap.check_data_dir(destination)


def test_migration_refuses_nonempty_target_database(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _create_database(tmp_path / "roll_call.db")
    volume = tmp_path / "usb"
    volume.mkdir()
    target = volume / storage_bootstrap.DATA_DIR_NAME
    target.mkdir()
    _create_database(target / "roll_call.db")
    monkeypatch.setattr(storage_bootstrap, "volume_roots", lambda project_dir: [volume])

    with pytest.raises(RuntimeError, match="Target already has a database"):
        storage_bootstrap.migrate_existing_data(tmp_path, volume)


def test_migration_refuses_local_target(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    source = tmp_path / "source"
    source.mkdir()
    _create_database(source / "roll_call.db")
    volume = tmp_path / "usb"
    volume.mkdir()
    monkeypatch.setattr(storage_bootstrap, "volume_roots", lambda project_dir: [volume])

    with pytest.raises(RuntimeError, match="mounted pendrive volume"):
        storage_bootstrap.migrate_existing_data(source, tmp_path)

    assert not (tmp_path / storage_bootstrap.DATA_DIR_NAME).exists()


def test_find_data_dirs_checks_only_marked_data_folders(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    volume = tmp_path / "usb"
    data_dir = volume / storage_bootstrap.DATA_DIR_NAME
    data_dir.mkdir(parents=True)
    (data_dir / storage_bootstrap.MARKER_NAME).write_text(
        storage_bootstrap.MARKER_CONTENT,
        encoding="utf-8",
    )
    (volume / "nested").mkdir()
    monkeypatch.setattr(storage_bootstrap, "volume_roots", lambda project_dir: [volume])

    assert storage_bootstrap.find_data_dirs(tmp_path) == [data_dir.resolve()]


def test_find_data_dirs_rejects_storage_symlinked_outside_volume(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    volume = tmp_path / "usb"
    volume.mkdir()
    outside_data_dir = tmp_path / "outside-data"
    outside_data_dir.mkdir()
    (outside_data_dir / storage_bootstrap.MARKER_NAME).write_text(
        storage_bootstrap.MARKER_CONTENT,
        encoding="utf-8",
    )
    (volume / storage_bootstrap.DATA_DIR_NAME).symlink_to(outside_data_dir, target_is_directory=True)
    monkeypatch.setattr(storage_bootstrap, "volume_roots", lambda project_dir: [volume])

    assert storage_bootstrap.find_data_dirs(tmp_path) == []


def test_configured_data_path_is_relative_and_confined(tmp_path: Path) -> None:
    path_file = tmp_path / "path.md"
    path_file.write_text("PENDRIVE_DATA_PATH=pendriveData/content\n", encoding="utf-8")
    assert storage_bootstrap.configured_data_path(path_file) == "pendriveData/content"

    for unsafe_path in ("../outside", "/absolute/path", "E:\\external", "."):
        path_file.write_text(f"PENDRIVE_DATA_PATH={unsafe_path}\n", encoding="utf-8")
        with pytest.raises(RuntimeError, match="safe path relative"):
            storage_bootstrap.configured_data_path(path_file)


def test_volume_roots_excludes_local_project_directory(tmp_path: Path) -> None:
    assert tmp_path.resolve() not in storage_bootstrap.volume_roots(tmp_path)


def test_windows_drive_roots_include_fixed_volumes_for_usb_storage(monkeypatch: pytest.MonkeyPatch) -> None:
    drive_types = {"D:\\": 2, "E:\\": 3, "F:\\": 4, "G:\\": 5}
    kernel32 = SimpleNamespace(GetDriveTypeW=lambda root: drive_types.get(root, 0))
    monkeypatch.setattr(storage_bootstrap.os, "name", "nt")
    monkeypatch.setattr(ctypes, "windll", SimpleNamespace(kernel32=kernel32), raising=False)

    roots = storage_bootstrap._windows_drive_roots()

    assert [str(root) for root in roots] == ["D:\\", "E:\\"]


def test_wait_for_storage_retries_after_five_seconds(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    data_dir = tmp_path / storage_bootstrap.DATA_DIR_NAME
    (data_dir / "uploads" / "videos").mkdir(parents=True)
    (data_dir / "uploads" / "presentations").mkdir(parents=True)
    (data_dir / storage_bootstrap.MARKER_NAME).write_text(
        storage_bootstrap.MARKER_CONTENT,
        encoding="utf-8",
    )
    _create_database(data_dir / storage_bootstrap.DATABASE_NAME)

    discoveries = iter(([], [data_dir]))
    delays = []
    monkeypatch.setattr(storage_bootstrap, "find_data_dirs", lambda project_dir: next(discoveries))
    monkeypatch.setattr(storage_bootstrap.time, "sleep", delays.append)

    assert storage_bootstrap.wait_for_storage(tmp_path) == data_dir
    assert delays == [storage_bootstrap.POLL_INTERVAL_SECONDS]
