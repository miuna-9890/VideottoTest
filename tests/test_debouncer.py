"""Basic tests for the debouncer."""

from src.debouncer import debounce_speaker_ids

class TestDebouncer:
    """Tests for the debouncing logic in track_face_crop."""

    def test_debounce_short_gaps(self):
        """Short runs should be replaced by surrounding stable ID."""
        speaker_ids = [0]*50 + [1]*3 + [0]*50
        debounced = debounce_speaker_ids(speaker_ids, min_hold_frames=10)
        assert debounced == [0]*103  # The 3-frame speaker-1 segment is replaced by speaker 0

    def test_debounce_none_segments(self):
        """Segments with None should not be modified."""
        speaker_ids = [None]*10 + [0]*50
        debounced = debounce_speaker_ids(speaker_ids, min_hold_frames=15)
        assert debounced == [None]*10 + [0]*50  # None segments are untouched

    def test_debounce_no_stable_neighbors(self):
        """Stable runs should not be modified"""
        speaker_ids = [1]*30 + [0]*30
        debounced = debounce_speaker_ids(speaker_ids, min_hold_frames=10)
        assert debounced == [1]*30 + [0]*30  # Both runs are stable, so no changes

    def test_multiple_short_runs(self):
        """Multiple short runs should all be replaced by nearest stable ID."""
        speaker_ids = [0]*50 + [1]*3 + [0]*20 + [2]*2 + [0]*30
        debounced = debounce_speaker_ids(speaker_ids, min_hold_frames=10)
        assert debounced == [0]*50 + [0]*3 + [0]*20 + [0]*2 + [0]*30  # Both short runs are replaced by speaker 0
