import cv2

from video_processing.video_ingestion import extract_video_frames


class FakeVideoCapture:
    def __init__(self):
        self.position = 0
        self.seek_positions = []
        self.read_positions = []

    def isOpened(self):
        return True

    def get(self, prop):
        if prop == cv2.CAP_PROP_FPS:
            return 10
        if prop == cv2.CAP_PROP_FRAME_COUNT:
            return 50
        return 0

    def set(self, prop, value):
        assert prop == cv2.CAP_PROP_POS_FRAMES
        self.position = int(value)
        self.seek_positions.append(self.position)
        return True

    def read(self):
        self.read_positions.append(self.position)
        self.position += 1
        return True, object()

    def release(self):
        pass


def test_extract_video_frames_seeks_to_samples_and_reports_progress(tmp_path, monkeypatch):
    video_path = tmp_path / "source.mp4"
    video_path.touch()
    capture = FakeVideoCapture()
    progress = []

    monkeypatch.setattr(cv2, "VideoCapture", lambda _: capture)
    monkeypatch.setattr(cv2, "imwrite", lambda *_: True)

    frames = extract_video_frames(
        str(video_path),
        str(tmp_path / "frames"),
        progress_callback=progress.append,
    )

    assert capture.seek_positions == [0, 10, 20, 30, 40]
    assert capture.read_positions == [0, 10, 20, 30, 40]
    assert [frame["frame_id"] for frame in frames] == [0, 1, 2, 3, 4]
    assert [frame["timestamp_seconds"] for frame in frames] == [0, 1, 2, 3, 4]
    assert progress[-1] == 1
