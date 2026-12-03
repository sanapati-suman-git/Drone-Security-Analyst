import json
import sqlite3
import sys
import types

import pytest
from fastapi import HTTPException

from backend.routes import analyst


def _connection_with_two_videos(selected_status="Completed"):
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.executescript("""
        CREATE TABLE uploaded_videos (
            video_id TEXT PRIMARY KEY,
            source_video TEXT NOT NULL,
            original_name TEXT NOT NULL,
            status TEXT NOT NULL,
            duration_seconds REAL,
            interval_seconds INTEGER NOT NULL
        );
        CREATE TABLE video_observations (
            source_video TEXT NOT NULL,
            source_frame_id INTEGER NOT NULL,
            timestamp_seconds REAL NOT NULL,
            objects TEXT NOT NULL,
            activities TEXT NOT NULL,
            scene_description TEXT NOT NULL,
            uncertainties TEXT NOT NULL
        );
        CREATE TABLE video_alerts (
            source_video TEXT NOT NULL,
            alert_id INTEGER NOT NULL,
            source_frame_id INTEGER NOT NULL,
            timestamp_seconds REAL NOT NULL,
            rule TEXT NOT NULL,
            severity TEXT NOT NULL,
            message TEXT NOT NULL
        );
        CREATE TABLE drone_telemetry (
            source_video TEXT NOT NULL,
            timestamp_seconds REAL NOT NULL,
            altitude REAL,
            speed REAL,
            heading REAL,
            camera_pitch REAL,
            camera_roll REAL
        );
    """)
    connection.executemany(
        """
        INSERT INTO uploaded_videos VALUES (?, ?, ?, ?, ?, ?)
        """,
        [
            ("video-a", "video-a.mp4", "selected.mp4", selected_status, 12, 2),
            ("video-b", "video-b.mp4", "other.mp4", "Completed", 8, 2),
        ],
    )
    connection.executemany(
        "INSERT INTO video_observations VALUES (?, ?, ?, ?, ?, ?, ?)",
        [
            (
                "video-a.mp4", 0, 0,
                json.dumps(["Person"]), json.dumps(["Walking"]),
                "Person walking by the entrance.", "[]",
            ),
            (
                "video-b.mp4", 0, 0,
                json.dumps(["Vehicle"]), json.dumps([]),
                "unselected_video_secret", "[]",
            ),
        ],
    )
    return connection


def test_chat_uses_only_selected_video_context(monkeypatch):
    connection = _connection_with_two_videos()
    monkeypatch.setattr(analyst, "get_connection", lambda: connection)
    captured = {}

    def fake_agent(question, thread_id):
        captured["question"] = question
        captured["thread_id"] = thread_id
        return "A person was observed at 0 seconds."

    fake_module = types.ModuleType("agent.analyst_agent")
    fake_module.ask_security_agent = fake_agent
    monkeypatch.setitem(sys.modules, "agent.analyst_agent", fake_module)

    result = analyst.chat(analyst.ChatRequest(
        message="Summarize this video.",
        session_id="selected-video-session",
        video_id="video-a",
    ))

    assert result["video_id"] == "video-a"
    assert result["response"] == "A person was observed at 0 seconds."
    assert captured["thread_id"] == "selected-video-session"
    assert "selected.mp4" in captured["question"]
    assert "Person walking by the entrance." in captured["question"]
    assert "unselected_video_secret" not in captured["question"]


def test_chat_rejects_videos_that_are_not_ready(monkeypatch):
    connection = _connection_with_two_videos(selected_status="Processing")
    monkeypatch.setattr(analyst, "get_connection", lambda: connection)

    with pytest.raises(HTTPException) as error:
        analyst.chat(analyst.ChatRequest(
            message="What happened?",
            video_id="video-a",
        ))

    assert error.value.status_code == 409
