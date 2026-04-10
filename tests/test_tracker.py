"""Basic tests for the face tracking module."""

from src.tracker import track_face_crop


class TestTrackFaceCropBasics:
    """Basic sanity tests for track_face_crop."""

    def test_empty_input(self):
        """Empty bbox list returns empty output."""
        compressed, scene_cuts = track_face_crop([])
        assert compressed == []
        assert scene_cuts == []

    def test_single_frame_with_face(self):
        """One frame with a face returns one crop position."""
        # Face centered at (320, 180) in a 640x360 frame
        bboxes = [(300, 160, 340, 200)]
        compressed, scene_cuts = track_face_crop(bboxes, video_width=640, video_height=360)

        assert len(compressed) == 1
        assert compressed[0][2] == 1  # frame count
        assert compressed[0][0] > 0   # valid x coordinate
        assert compressed[0][1] > 0   # valid y coordinate
        assert scene_cuts == []

    def test_no_face_before_first_detection(self):
        """Frames with None bbox before first face return (-1, -1) sentinel."""
        bboxes = [None, None, None, (300, 160, 340, 200), (300, 160, 340, 200)]
        compressed, scene_cuts = track_face_crop(bboxes, video_width=640, video_height=360)

        # First segment should be the no-face sentinel
        assert compressed[0][0] == -1
        assert compressed[0][1] == -1
        assert compressed[0][2] == 3  # 3 no-face frames

    def test_dead_zone_threshold_blocks_small_movements(self):
        """Small movements within the dead zone should not change crop position."""
        bboxes = [
            (300, 160, 340, 200),
            (301, 161, 341, 201),
            (302, 162, 342, 202),
        ]
        compressed, scene_cuts = track_face_crop(bboxes, video_width=640, video_height=360)

        # should remain one segment with the same crop position
        assert len(compressed) == 1

    def test_dead_zone_threshold_triggers_movement(self):
        """Large movements outside the dead zone should trigger create new segment."""
        bboxes = [
            (300, 160, 340, 200),  # Initial face position
            (350, 210, 390, 250),  # Large movement outside dead zone
        ]
        compressed, scene_cuts = track_face_crop(bboxes, video_width=640, video_height=360)

        # should produce two segments due to movement
        assert len(compressed) == 2
