# Design versions: VCA shirt pods

Every change gets a saved copy in `versions/`, and older copies are never overwritten. To go back to a version, open its `.f3d` in Fusion (File > Open > Open from my computer).

| Version | File | What changed | How to undo | Body volumes (mm3) |
|---|---|---|---|---|
| v1 | `versions/vca_pod_v1.f3d` | First build, two latch variants side by side. **A, snap** (`steps/10`), at the origin: rectangular sewn base with end posts, and a cap with ±Y squeeze arms. **B, twist** (`steps/20`), at X = 90: v17 helical twist-lock scaled to the VCA ring's turning circle. Also the VCA unit as reference meshes (`steps/05`). Checked with `steps/90_check.py`: no unit point inside any part; cap/base overlap 0 when assembled or locked. | Nothing to undo (new document) | VCA Snap Base 3291.6, VCA Snap Cap 13916.8, VCA Twist Base 5645.8, VCA Twist Cap 25387.3 |
