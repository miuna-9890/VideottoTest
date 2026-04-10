# What I found and fixed

1. The threshold used to determine whether the speaker had moved out of the dead zone was incorrect(`> 0` instead of `> dz_half`).
   This caused the crop to move even when the face was still within the dead zone.

2. Previously, `should_snap` only recorded `scene_cut_frames` but did not actually reposition the crop.
   Now, when `should_snap` is true, the crop is hard-reset to the current face position (clamped), which prevents 
   during scene cuts or speaker switches.

# Design decisions in debouncer implementation

* First, iterate through the raw `speaker_track_ids` list and group consecutive identical IDs into runs
    * Each run stores `(track_id, start_index, run_length)`

* Then process each run:
    * If `track_id is None`, keep it unchanged
    * If run length ≥ `min_hold_frames`, treat it as stable and keep it as-is
    * If run length is shorter than the threshold:
        * Search backwards through previous runs to find the nearest stable speaker (run length ≥ threshold)
        * Search forwards for the next stable speaker
        * Replace the short run with that stable speaker ID

* Finally, reconstruct the per-frame list by expanding the processed runs back into frame-level IDs

# Effect

* Removes short flickering speaker segments (1-10 frames)
* Stabilises speaker identity before it reaches the crop tracker
* Prevents unnecessary crop snapping caused by noisy speaker classification

# What I would improve with more time

Although scene cuts were zero during testing, occasional flicker was still observed.
There was also a brief unexplained shift toward another speaker in some frames, 
even when the final speaker ID remained unchanged.

With further time I would focus on whether this is caused by:
* A bug in the debouncer implementation (e.g. incorrect run grouping or replacement logic)
* An edge case in the test data (e.g. very short stable runs that are just at the threshold)
* An interaction between the debouncer and tracker that causes unexpected behavior in certain scenarios
