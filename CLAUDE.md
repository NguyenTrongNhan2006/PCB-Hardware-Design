# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

PCB hardware design workspace (author: Nguyễn Trọng Nhân). Each top-level `0N_*` folder is one board; the root `README.md` holds the project table (update its status column when a project changes phase). Documentation is written in Vietnamese, keeping English engineering terms (H-bridge, PWM, AFE, COV, …).

| Project | ECAD | State |
|---|---|---|
| `01_DC_Motor_Controller` | Altium Designer (planned) | Pre-schematic docs Rev B |
| `02_Battery_Management_System` | Altium Designer (planned) | Pre-schematic docs Rev B |
| `03_STM32F407VET6devkit_CAN` | KiCad 10.0.8 | Completed A56 board (imported verbatim from the author's `intern-261-pcb-course` repo, commit cc829cb); MCU host for 01 and 02 |

The three boards form one system; see "Cross-project coupling" below.

## Project layout (modelled on 03 / intern-261-pcb-course)

```
<project>/README.md          overview: status line, key-number table, block diagram, links
<project>/docs/*.md          concept.md, requirements.md, calculations.md (GENERATED), references.md, datasheets.md
<project>/docs/data/         input_data.csv, calc_results.json (GENERATED)
<project>/docs/images/       block_diagram.svg (GENERATED), fig_*.png (GENERATED)
<project>/docs/pdf/          Block_Diagram.pdf, Concept_Review.pdf (GENERATED)
<project>/scripts/           calc_*.py, build_block_diagram.py, build_concept_review.py
<project>/hardware/, bom/    ECAD project and BOM — create when schematic work starts (03 already has them)
tools/blockdiag.py           shared SVG block-diagram toolkit (A4 sheet, bands, wire kinds, overflow check)
tools/docbuild.py            shared Markdown-table → HTML → PDF helpers (Node + Playwright Chromium)
```

Do not recreate empty placeholder folders; add `hardware/`, `bom/`, `sim/`, `firmware/`, `test/` when there is content.

## Single-source data flow (01 and 02)

```
docs/data/input_data.csv  ──>  scripts/calc_*.py (TGT dict = design targets, C-xx records)
                                   └─> docs/data/calc_results.json, docs/calculations.md, docs/images/fig_*.png
calc_results.json  ──>  scripts/build_block_diagram.py  ──>  docs/images/block_diagram.svg, docs/pdf/Block_Diagram.pdf
calc_results.json + tables of docs/requirements.md & docs/concept.md + block_diagram.svg
                   ──>  scripts/build_concept_review.py  ──>  docs/pdf/Concept_Review.pdf
```

- To change a value: edit `input_data.csv` or `TGT`, rerun the calc script, then fix numbers quoted in prose (`requirements.md`, `concept.md`, project `README.md`, root `README.md` coupling table, the `decision=` strings inside `calc_*.py`), then rebuild diagram and PDF.
- `build_concept_review.py` pulls tables by exact heading text (e.g. `## 6. Kế hoạch kiểm chứng`, `### 5.4 Ngưỡng bảo vệ (PRT)`) and requirement rows by ID; renaming a heading or ID breaks the build.

## Commands

Run inside the project folder (`01_DC_Motor_Controller/` or `02_Battery_Management_System/`):

```bash
python3 scripts/calc_motor.py            # or scripts/calc_bms.py
python3 scripts/build_block_diagram.py
python3 scripts/build_concept_review.py
```

03 design checks (from `03_STM32F407VET6devkit_CAN/hardware/`, KiCad 10.0.8): see `03_STM32F407VET6devkit_CAN/docs/README.md` (`kicad-cli pcb drc …`, `kicad-cli sch erc …`).

Dependencies: Python 3 (stdlib; `matplotlib` for figures), Node.js with `playwright` + Chromium, DejaVu fonts (Vietnamese glyphs). No test suite: after a rebuild render pages with `pdftoppm` and look for overflow, blank pages and overlapping labels.

## Block diagrams

Hand-placed coordinates on the 1120 × 792 A4-landscape sheet of `tools/blockdiag.py`, in the visual style of `03_STM32F407VET6devkit_CAN/docs/images/Block_Diagram_A56.svg` (title block, numbered bands, rounded boxes, orthogonal wires). Wire kinds: `power` (thick red), `control` (teal), `meas` (blue), `prot` (orange dashed); box styles `block`, `core` (main IC), `ext` (off-board, dashed). Use `hops=[(x, y)]` where a horizontal wire crosses another wire. Text that would overflow its box raises `ValueError` — shorten the text or resize the box rather than disabling the check. Box tags `B-xx` must match the traceability table in `requirements.md`.

Topology must be electrically correct, not just schematic-looking: draw the current return path (PGND / BAT−), keep the BQ76952 order BAT+ → CHG FET → DSG FET → PACK+ with PDSG across the DSG FET only (datasheet SLUSE13B Fig. 16-1), and keep load and charger as separate off-board blocks.

## Document conventions

- IDs: `REQ-<group>-nn` requirements, `IN-xx` inputs, `C-xx` calculations, `B-xx` diagram blocks, `T-xx` tests, `D-xx` open decisions, `A-xx` assumptions. Source IDs: `S1…` (motor), `B1…` (BMS).
- Every requirement row states a data class — `SRC` (read directly, with page), `SRC-IND` (official source reached indirectly; must be re-confirmed), `CALC`, `TGT`, `ASM`, `TBD` — and a status `Proposed` / `Confirm` (close before schematic) / `Open` / `Info`.
- Report verification status honestly: results are "Calculated (script, first order)" unless a simulation or measurement file exists.
- Document revision (Rev A, Rev B, …) is separate from the prototype hardware revision ("prototype rev A"); record changes in the `Ngày` / `Thay đổi` rows at the top of `concept.md` and `requirements.md`.
- BMS docs keep cell datasheet limits separate from pack operating limits and AFE thresholds (BQ76952 COV/CUV quantised in 50.6 mV steps).
- Manufacturer datasheets are not committed (no redistribution licence); `docs/datasheets.md` holds URL, revision and SHA-256 prefix of the exact PDF used.

## Cross-project coupling

- 01 bulk capacitance (C-09, 660 µF) → 02 predischarge sizing (IN-50, C-09).
- 01 ICHOP 20 A / stall ≤ 2 s (peak 21.7 A) → 02 OCD1 band must stay above it (C-07).
- 02 OCC minimum 7.9 A → 01 regen limit ≤ 5 A (REQ-PROT-06).
- 02 pack 10.0–16.8 V → 01 VM range.
- 03 devkit pin map for both headers is still TBD.

When one side changes, update the other side's input, rerun both projects and the root README coupling table.

## Current open items

Motor reference data (maxon RE 40 148866) is `SRC-IND` and is to be replaced by the user's real motor datasheet; the reference motor fails the ripple requirement (REQ-CTL-03, needs L ≥ ~117 µH at 20 kHz). Pre-schematic decisions: `01_DC_Motor_Controller/docs/requirements.md` §7.1 and `02_Battery_Management_System/docs/requirements.md` §8.1.
