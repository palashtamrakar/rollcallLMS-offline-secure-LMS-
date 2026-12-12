from backend.app.db import PENDRIVE_DATA_DIR
from backend.app.storage import module_storage_dir
from backend.tests.test_presentations import create_sample_pptx_bytes


def test_module_media_is_stored_in_subject_level_module_tree(teacher_client):
    course_response = teacher_client.post(
        "/courses",
        json={
            "title": "Integers",
            "description": "Grade 8 mathematics",
            "subject": "Mathematics",
            "level": "Grade 8",
        },
    )
    assert course_response.status_code == 201
    course = course_response.json()
    assert course["subject"] == "Mathematics"
    assert course["level"] == "Grade 8"

    module_dir = module_storage_dir(
        course["subject"],
        course["level"],
        course["id"],
        course["title"],
    )

    video_content = b"video stored on pendrive"
    video_response = teacher_client.post(
        f"/courses/{course['id']}/videos/upload",
        files={"file": ("integers.mp4", video_content, "video/mp4")},
        data={"title": "Integers lesson"},
    )
    assert video_response.status_code == 201
    video_data = video_response.json()
    video_name = video_data.get("fileName") or video_data["file_name"]
    video_path = module_dir / "videos" / video_name
    assert video_path.read_bytes() == video_content

    presentation_response = teacher_client.post(
        f"/courses/{course['id']}/presentations/upload",
        files={
            "file": (
                "integers.pptx",
                create_sample_pptx_bytes("Integers"),
                "application/vnd.openxmlformats-officedocument.presentationml.presentation",
            )
        },
    )
    assert presentation_response.status_code == 201
    presentation_data = presentation_response.json()
    presentation_name = presentation_data.get("fileName") or presentation_data["file_name"]
    presentation_path = (
        module_dir / "presentations" / presentation_name
    )
    assert presentation_path.is_file()
    assert presentation_path.resolve().is_relative_to(PENDRIVE_DATA_DIR.resolve())


def test_module_name_components_cannot_escape_pendrive(teacher_client):
    course_response = teacher_client.post(
        "/courses",
        json={
            "title": "Module",
            "subject": "../../outside",
            "level": "../level",
        },
    )
    assert course_response.status_code == 201
    course = course_response.json()
    module_root = (PENDRIVE_DATA_DIR / "subjects").resolve()
    candidate = module_storage_dir(
        course["subject"],
        course["level"],
        course["id"],
        course["title"],
    )
    assert module_root in candidate.parents


def test_changing_module_metadata_moves_module_files(teacher_client):
    course_response = teacher_client.post(
        "/courses",
        json={"title": "Integers", "subject": "Mathematics", "level": "Grade 8"},
    )
    assert course_response.status_code == 201
    course = course_response.json()
    video_content = b"video survives moving its module"
    video_response = teacher_client.post(
        f"/courses/{course['id']}/videos/upload",
        files={"file": ("integers.mp4", video_content, "video/mp4")},
    )
    assert video_response.status_code == 201
    presentation_response = teacher_client.post(
        f"/courses/{course['id']}/presentations/upload",
        files={
            "file": (
                "integers.pptx",
                create_sample_pptx_bytes("Integers"),
                "application/vnd.openxmlformats-officedocument.presentationml.presentation",
            )
        },
    )
    assert presentation_response.status_code == 201
    presentation_data = presentation_response.json()

    old_module_dir = module_storage_dir("Mathematics", "Grade 8", course["id"], "Integers")
    video_data = video_response.json()
    video_file = video_data.get("fileName") or video_data["file_name"]
    old_video_path = old_module_dir / "videos" / video_file
    assert old_video_path.read_bytes() == video_content
    presentation_file = presentation_data.get("fileName") or presentation_data["file_name"]
    old_presentation_path = old_module_dir / "presentations" / presentation_file
    assert old_presentation_path.is_file()

    update_response = teacher_client.put(
        f"/courses/{course['id']}",
        json={"subject": "Physics", "level": "Grade 9"},
    )
    assert update_response.status_code == 200

    new_module_dir = module_storage_dir("Physics", "Grade 9", course["id"], "Integers")
    assert not old_video_path.exists()
    assert (new_module_dir / "videos" / video_file).read_bytes() == video_content
    assert not old_presentation_path.exists()
    assert (new_module_dir / "presentations" / presentation_file).is_file()
    stream_response = teacher_client.get(f"/videos/{video_data['id']}/stream")
    assert stream_response.content == video_content

    rename_response = teacher_client.put(
        f"/courses/{course['id']}",
        json={"title": "Whole Numbers"},
    )
    assert rename_response.status_code == 200
    renamed_module_dir = module_storage_dir("Physics", "Grade 9", course["id"], "Whole Numbers")
    assert not (new_module_dir / "videos" / video_file).exists()
    assert (renamed_module_dir / "videos" / video_file).read_bytes() == video_content
    assert not (new_module_dir / "presentations" / presentation_file).exists()
    assert (renamed_module_dir / "presentations" / presentation_file).is_file()