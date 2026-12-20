# Reference meshes (not in git: the repo ignores `*.stl`)

Steps 05 and 90 read these three files from this folder. You can point them elsewhere with `--set vca_dir=...` and `--set ring_stl=...`.

| File | Where it comes from |
|---|---|
| `Enclosure.stl` | VibraForge, `Mechanical_Design/Vibration_Unit_VCA/Enclosure.stl` (https://github.com/huangbj16/VibraForge) |
| `Cap.stl` | VibraForge, `Mechanical_Design/Vibration_Unit_VCA/Cap.stl` |
| `Ring_with_cover_v2_lip0.4_reach1.0.stl` | The VibraForge `Ring.stl`, modified: its skin face is raised 0.26 mm and 0.4 mm thick lips reach 1.0 mm over both short edges of the enclosure's open end, so the actuator can't pop out. It is in `../versions/vca_pod_v1.f3d` as the mesh body "ring v2" in component "VCA unit ref (snap)"; export it from there (right-click > Save As Mesh). |

All three files are in the VibraForge STL frame: y is the unit's axis, with the open end at +y.
