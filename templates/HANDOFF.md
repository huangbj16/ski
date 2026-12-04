# Handoff: [name of the design]

The agent reads this at the start of every session and updates it at the end. Replace everything in square
brackets. Keep it short: current facts only, no history (history goes in `CHANGELOG.md`).

## Where things stand

- Latest version: [v0, file name]
- Last session stopped at: [what was finished, what was in progress]
- Not done or not verified: [list]

## Goal

[What the design must do for the person using it. Not only its shape.]

## How it will be made

[The process, the materials and the machine's limits. The agent designs for these.]

- Process: [for example FDM 3D printing]
- Materials: [for example PLA for rigid parts, TPU for flexible parts]
- Machine limits: [bed size, nozzle width, layer height, whether supports are acceptable]
- Hardware on hand: [screws, inserts, magnets, O-rings, or "printed parts only"]

## Hard rules

[Rules the design must always follow. Be exact: a rule mentioned in passing gets written down too broadly.]

- [Size limit, for example: must fit a 120 x 80 x 40 mm envelope]
- [Parts or methods you won't use, for example: no magnets, no supports when printing]
- [How it must be assembled, for example: wires are soldered, screws are M3]

## Design intent

[Where to look before guessing what a feature is for.]

- Design history export: [path to the JSON from `python fusion_mcp.py export`, or "none"]
- Original documentation and photos: [paths]

## Real parts

[Every bought part, with its manufacturer 3D model or drawing. Model them before designing around them.]

| Part | Model or drawing | Notes |
|---|---|---|
| [part] | [path or link] | [which edge the connector is on, and so on] |

## Orientation and units

- Up is [+Z]. Front is [-Y]. Units are [mm].
- [Names for the sides and parts that you and the agent will use.]

## Designs to borrow from

[A teammate's model or a product you like, with paths or links. Or "none".]
