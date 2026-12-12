from sqlalchemy import create_engine, text

from backend.app import db


def test_existing_courses_receive_subject_and_level_defaults(monkeypatch):
    engine = create_engine("sqlite://")
    with engine.begin() as connection:
        connection.execute(
            text("CREATE TABLE courses (id VARCHAR PRIMARY KEY, title VARCHAR NOT NULL);")
        )
        connection.execute(
            text("INSERT INTO courses (id, title) VALUES ('course-1', 'Legacy Course');")
        )

    monkeypatch.setattr(db, "engine", engine)
    db.migrate_sqlite_schema()

    with engine.connect() as connection:
        course = connection.execute(
            text("SELECT subject, level FROM courses WHERE id='course-1';")
        ).one()
    assert course == ("General", "General")
    engine.dispose()