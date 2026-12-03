from backend.routes.system import settings


def test_settings_report_one_second_full_clip_sampling():
    assert settings()["frame_extraction_interval_seconds"] == 1
