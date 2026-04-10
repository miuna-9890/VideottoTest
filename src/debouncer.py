"""
Speaker ID debouncing for stable camera tracking.

Removes rapid speaker-ID bounces that cause jarring crop window snaps.
"""


def debounce_speaker_ids(speaker_track_ids, min_hold_frames=15):
    """
    Remove rapid speaker-ID bounces shorter than min_hold_frames.

    Speaker detection sometimes flickers the active-speaker label during
    crosstalk or brief classification uncertainty, producing 1-10 frame
    segments that cause jarring rapid-fire crop snaps. This pre-filter
    replaces those short segments with the surrounding stable speaker ID
    so the downstream dead-zone tracker never sees them.

    Algorithm:
      1. Run-length encode the raw IDs into (track_id, start, length) runs.
      2. For any run shorter than min_hold_frames, replace it with the
         previous stable run's ID (or the next stable run if it's the first).
      3. Expand back to a per-frame list.

    Args:
        speaker_track_ids: Per-frame list of speaker IDs (int or None).
            None means no speaker detected at that frame.
        min_hold_frames: Minimum frames a speaker must hold to be "stable".

    Returns:
        Same-length list with short flicker runs replaced by nearest stable ID.
        None segments are never modified.

    Examples:
        >>> debounce_speaker_ids([0]*50 + [1]*3 + [0]*50, min_hold_frames=10)
        [0]*103  # The 3-frame speaker-1 segment is replaced by speaker 0

        >>> debounce_speaker_ids([None]*10 + [0]*50, min_hold_frames=15)
        [None]*10 + [0]*50  # None segments are untouched
    """

    # run length encode the speaker IDs
    if not speaker_track_ids:
        return []

    runs = []
    current_id = speaker_track_ids[0]
    current_start = 0
    current_length = 1

    for i in range(1, len(speaker_track_ids)):
        if speaker_track_ids[i] == current_id:
            current_length += 1
        else:
            runs.append((current_id, current_start, current_length))
            current_id = speaker_track_ids[i]
            current_start = i
            current_length = 1

    runs.append((current_id, current_start, current_length))

    # Identify stable runs and their nearest stable neighbors
    debounced_runs = []

    for i, (track_id, start, length) in enumerate(runs):
        if track_id is None:
            # No speaker detected, never modify these segments
            debounced_runs.append((track_id, start, length))
            continue

        if length >= min_hold_frames:
            # Stable run, keep as is
            debounced_runs.append((track_id, start, length))
            continue

        # find previous stable run
        prev_stable_id = None
        for j in range(i - 1, -1, -1):
            if runs[j][0] is not None and runs[j][2] >= min_hold_frames:
                prev_stable_id = runs[j][0]
                break

        # find next stable run
        next_stable_id = None
        for j in range(i + 1, len(runs)):
            if runs[j][0] is not None and runs[j][2] >= min_hold_frames:
                next_stable_id = runs[j][0]
                break

        # Replace the short run with the nearest stable ID
        replace_id = prev_stable_id if prev_stable_id is not None else next_stable_id if next_stable_id is not None else track_id
        debounced_runs.append((replace_id, start, length))

    # expand back to per-frame list
    debounced_ids = [None] * len(speaker_track_ids)
    for track_id, start, length in debounced_runs:
        for i in range(start, start + length):
            debounced_ids[i] = track_id

    return debounced_ids