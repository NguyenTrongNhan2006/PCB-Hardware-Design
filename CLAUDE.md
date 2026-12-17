# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

PCB hardware design workspace (author: Nguyễn Trọng Nhân). Each top-level folder is one board project; status is tracked in `README.md` (update the status line there when a project changes phase).

| Project | ECAD tool | State |
|---|---|---|
| `01_DC_Motor_Controller` | Altium Designer (planned) | Pre-schematic docs done (rev A) |
| `02_Battery_Management_System` | Altium Designer (planned) | Pre-schematic docs done (rev A) |
| `03_STM32F407VET6devkit_CAN` | KiCad 10 (`.kicad_pcb` only) | Completed board; it is the MCU host for 01 and 02 |

Documentation is written in Vietnamese, keeping English engineering terms (H-bridge, PWM, AFE, COV, …).

## Project folder template

Projects 01 and 02 use the same numbered folders: `00_Concept`, `01_Requirements`, `02_References`, `03_Datasheets`, `04_Design_Calculations`, `05_Simulation`, `06_Schematic`, `07_Prototype`, `08_Testing_Validation`, `09_PCB_Layout`, `10_Manufacturing`, `11_Firmware`, `12_Documentation`. Empty folders hold a `.gitkeep`. Put new artifacts in the matching folder rather than creating new top-level structure.

## Single-source data flow (01 and 02)

Numbers must not be typed in more than one place. The pipeline per project:

```
02_References/input_data.csv          datasheet values (min/typ/max, unit, condition, source ID, page) — IN-xx
        │  read by
04_Design_Calculations/calc_*.py      TGT dict = design targets; each calc recorded as C-xx
        │  writes
calc_results.json, Design_Calculations.md (GENERATED — do not hand-edit), fig_*.png
        │  read by
12_Documentation/build_concept_review.py   + tables parsed from 01_Requirements/Requirements_Spec.md
        │                                     and 00_Concept/Concept.md (by section heading)
        ▼                                   + 00_Concept/block_diagram.svg
<Project>_Concept_Review.pdf
```

Consequences:
- To change a value: edit `input_data.csv` or the `TGT` dict, rerun the calc script, then update any numbers quoted in `Requirements_Spec.md` / `Concept.md` text, then rebuild the PDF.
- `build_concept_review.py` extracts tables by exact heading text (e.g. `## 6. Kế hoạch kiểm chứng`) and requirement rows by ID; renaming a heading or ID breaks the build.
- The decision text inside `calc_*.py` (`record(..., decision=...)`) quotes numbers literally — re-check it after changing inputs.

## Commands

Run from the project's own subfolder (scripts resolve paths relative to themselves).

```bash
python3 04_Design_Calculations/calc_motor.py        # in 01_DC_Motor_Controller
python3 04_Design_Calculations/calc_bms.py          # in 02_Battery_Management_System
```

```bash
cd 00_Concept && neato -n2 -Tsvg block_diagram.dot -o block_diagram.svg && neato -n2 -Tpng -Gdpi=110 block_diagram.dot -o block_diagram.png
```

```bash
python3 12_Documentation/build_concept_review.py   # HTML → PDF via Node + Playwright Chromium, A4 landscape
```

Dependencies: Python 3 (stdlib; `matplotlib` only for figures), Graphviz (`neato`), Node.js with the `playwright` package and a Chromium build, DejaVu fonts (needed for Vietnamese glyphs in PDF and figures). There is no test suite; after a rebuild, check the PDF visually (`pdftoppm`) for overflow, blank pages and readable diagram text.

Block diagrams use **fixed positions** (`pos="x,y"` in points, rendered with `neato -n2`), not automatic `dot` layout — keep the 4-column grid so the diagram fits one A4-landscape page at legible size. Edge colours: red bold = power, blue = control, green = measurement, orange dashed = protection; grey fill = off-board.

## Document conventions

- IDs: `REQ-<group>-nn` requirements, `IN-xx` inputs, `C-xx` calculations, `B-xx` diagram blocks, `T-xx` tests, `D-xx` open decisions, `A-xx` assumptions. Source IDs: `S1…` (motor), `B1…` (BMS).
- Every requirement row states a data class — `SRC` (read directly from a datasheet, with page), `SRC-IND` (official source reached indirectly; must be re-confirmed), `CALC`, `TGT`, `ASM`, `TBD` — and a status `Proposed` / `Confirm` (must close before schematic) / `Open` / `Info`.
- Report verification status honestly: current results are "Calculated (script, first order)"; nothing is simulated or measured unless a file in `05_Simulation` / `08_Testing_Validation` shows it.
- BMS docs keep cell datasheet limits separate from proposed pack operating limits and AFE protection thresholds (BQ76952 COV/CUV quantised in 50.6 mV steps).
- Manufacturer datasheets are **not committed** (no redistribution licence). `03_Datasheets/Datasheet_Index.md` holds URL, revision and SHA-256 prefix of the exact PDF used; update it and `input_data.csv` when a new revision is used.

## Cross-project coupling

01 and 02 form one system (4S pack powering the motor controller); several values are inputs to the other project:
- Motor controller bulk capacitance (01 C-09, 660 µF) → BMS predischarge sizing (02 IN-50, C-09).
- Motor controller ICHOP 20 A / stall ≤ 2 s → BMS OCD1 must stay above the 21.7 A peak (02 C-07).
- BMS OCC minimum (7.9 A) → motor controller regen limit ≤ 5 A (01 REQ-PROT-06).
- Pack voltage 10.0–16.8 V → motor controller VM range.

When one side changes, update the matching input on the other side and rebuild both PDFs.

## Current open items

Motor reference data (maxon RE 40 148866) is `SRC-IND` and is to be replaced by the user's real motor datasheet; the reference motor fails the ripple requirement (REQ-CTL-03, needs L ≥ ~117 µH at 20 kHz). Full list of pre-schematic decisions: §7.1 of `01_DC_Motor_Controller/01_Requirements/Requirements_Spec.md` and §8.1 of `02_Battery_Management_System/01_Requirements/Requirements_Spec.md`.
