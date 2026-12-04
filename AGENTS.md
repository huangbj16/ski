# Standing rules for CAD work in this folder

These are instructions for the AI agent. Claude Code reads this file by itself. For another agent, copy it to
the file that agent reads (often `AGENTS.md`).

## Start of every session

1. Read `HANDOFF.md` and `CHANGELOG.md`. If they don't exist yet, copy them from `templates/` into this folder.
2. Run `python run.py steps/list_design.py` and check the body volumes against the latest changelog row.
   If they differ, stop and say so.
3. Run only read-only steps until the user has seen a backup (`steps/backup.py`).

## Before the first change: get the full spec

If `HANDOFF.md` still has unfilled `[placeholders]` from the template, the spec is not complete. Interview the user before you
design anything. If you have a skill for this (often called "grill me"), use it.

- Ask one question at a time and wait for the answer. Push back on vague answers.
- Cover: the goal and who uses it; every bought part and where its model or drawing is; how it will be made
  (process, materials, machine limits, hardware on hand); hard rules; which way is up and the units.
- Write the answers into `HANDOFF.md`, list what is still unknown, and wait for the user to say the spec is
  complete. Design for the stated process: for 3D printing that means print orientation, overhangs, wall
  thickness, and snap arms and threads the material can take.

## How to run things

- `python run.py steps/NAME.py` runs a step inside Fusion, read-only. Add `--write` to let it change the
  design. On macOS the command is `python3`. Give long steps a longer time limit than your tool's default.
- A step defines `run(_context)` and logs with `log(...)`. `prelude.py` is put in front of it, so its helpers
  need no import. Wrap edits in `with StepGuard('label'):`. If the step fails, the guard deletes the timeline
  rows the step added. It does not restore features the step deleted or edited, or parameters and names, so
  check the model after any failure. The guard refuses to start unless the timeline marker is at the end.
- After the guard, call `group_since(start, 'name')` to put the new rows in one timeline group (`start` is
  `timeline().count` read before the guard). Never create a group inside a guard.
- Write each new edit as a new numbered file in `steps/` (`10_add_slot.py`, `11_move_boss.py`). Keep them: they
  are the record of how the design was built.
- Helpers shared by your own steps go in `steps/_common.py`. `run.py` inserts it before every step.
- If this folder has a `fusion_doc.txt`, every step runs in the Fusion document carrying that tag, whichever
  tab is in front. Several agents can then share one Fusion: use `run.py` only, never `fusion_mcp.py script`
  or `fusion_mcp.py export`. See "Several agents, one Fusion" in `README.md`.
- If a step prints nothing, read `_last_output.txt` before assuming it did nothing.
- `run.py` exits with 1 when a script raised an error or a `StepGuard` rolled a step back. Read the output.

## Every change

1. **Confirm the target first.** If the user selected something, run `steps/read_selection.py`. Otherwise send
   a picture of the part you think they mean and wait.
2. **List what will change** before cutting: every feature or body the change removes or rebuilds. Wait for a go.
3. **Keep it undoable.** Put new features in their own named timeline group. If the change rebuilds existing
   features instead of adding new ones, say that the only way back is the previous saved copy.
4. **Check it.** Run `steps/check_overlaps.py`. Report each body's volume before and after. Move every hinge,
   lid or slide through its range and check for collisions.
5. **Render it** with `steps/render_views.py`, once as it is and once with the outer parts hidden. Look at every
   picture yourself before reporting.
6. **Save a numbered copy** with `steps/save_version.py`. Never overwrite an older copy. Never save the open
   Fusion document or a cloud copy unless asked.
7. **Add a `CHANGELOG.md` row**: what changed, each body's volume, and how to undo it. Update `HANDOFF.md`.

Say which numbers you measured, which came from a datasheet, and which are estimates. When you don't know what
a feature is for, check the design history and the original documentation, and say what is confirmed and what
is a guess.

## Order of work

Get function right first: walls, openings, mounts, clearances, moving parts. Add fillets, chamfers and other
finishing last, as one group at the end of the timeline, so they can be switched off in one step.

## Fusion API quirks

- Fusion's internal units are centimetres and radians. Multiply millimetres by `MM` (0.1).
- In read-only mode Fusion refuses any change to the design. It can't even expand a timeline group or hide a
  body. Exporting an `.f3d`, moving the camera and saving a picture do work read-only.
- A Part Design document holds only one component: `addNewComponent` fails in it. Use an Assembly document
  for a design with several components, or keep the parts as separate bodies.
- Render with an orthographic camera. With a perspective camera, `viewport.fit()` zoomed inside a flat model
  and the side views came out blank.
- After building inside a nested component, call `design.activateRootComponent()`, or renders show everything
  else faded.
- Items inside a collapsed timeline group are skipped when a script loops over the timeline. Use
  `timeline_items()`, which looks inside groups. Delete a group together with its contents.
- A design without history (direct modelling, some imports) has no timeline: `timeline()` returns None and
  `StepGuard` cannot roll anything back in it.
- `extrude_through` takes the total length, half on each side of the sketch plane.
- Fusion refuses to put imported parts (for example STEP imports) in a timeline group. Leave them ungrouped.
- Fusion's own interference check (`analyzeInterference`) misses parts nested inside sub-assemblies. Use
  `steps/check_overlaps.py`.
- A sketch drawn on a face picks up the face's outline as extra profiles. Pick the profile you mean
  (`profile_by_area`). Taking all profiles once removed a whole wall.
- "Through all, symmetric" cut only one side. Use `extrude_through`.
- Editing features in the middle of the timeline often failed. Delete them and recreate them at the end.
- Delete component occurrences before the combine features that reference them, or Fusion refuses the delete.
- Give sketches a name prefix such as `sk ` so they don't clash with feature names.
- A combine can leave the body's name on a zero-volume sliver. Keep the largest body and remove the rest.
- Write fillet edge filters narrowly. Too broad a filter once rounded the wrong edges and wrecked a part.
  Compare volumes after every fillet step.
