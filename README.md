# ME559 Refrigerant Pump Design — Team R3

A sealless rotary vane pump for liquid R-134a, driven through a magnetic coupling, and designed to be
field-repairable, remanufacturable and recyclable. This repo is the engineering notebook for the project. It gathers
requirements, research, calculations and design decisions in one place.

Status (2026-12-21): finished. The course is over and the team's final design is handed in: a single-lobe vane pump,
0.80 in³/rev, about 12.4 GPM at 3600 RPM ([swept volume](docs/functional-design.md#swept-volume-of-the-cad)), driven by
a 2 hp motor through a magnetic coupling ([D51](docs/decisions.md)). The hand-in, as received, is in
[submission/](submission/), checked in the [CAD check](docs/functional-design.md#cad-check) and the [drawing
check](docs/manufacturing.md#drawing-check-2026-12-21); the raw castings, which the team's Onshape document also models,
in [raw castings](docs/manufacturing.md#raw-castings-2026-12-21). What was still open at the end is in
[open-questions.md](docs/open-questions.md#left-open-at-the-projects-end). The repo is kept as the project's record.

## Brief

| Item | Value |
|---|---|
| Substance | R-134a refrigerant |
| Temperature | −20 °F to 150 °F |
| Inlet pressure | 55 psig |
| Outlet pressure | 150 psig |
| Speed | 3600 RPM |
| MTBF | 50,000 hours continuous operation |
| Installation | Basement of a commercial building in Arizona |
| Yearly quantity | 7,000 units per year |
| Rotor diameter | 3.1 in (fixed) |

Course guidance so far: treat the fluid as liquid at all times; the pump is standalone (no larger system); 80% of
mechanical failures are due to fatigue. [docs/requirements.md](docs/requirements.md) explains how we interpret each
line and what follows from it.

## How the project is graded

| Criterion | Weight | Notes live in |
|---|---|---|
| Understanding of manufacturing processes | 17.5% | [docs/manufacturing.md](docs/manufacturing.md) |
| Ability to choose appropriate materials | 17.5% | [docs/materials.md](docs/materials.md) |
| Ability to make functionally sound design choices | 17.5% | [docs/functional-design.md](docs/functional-design.md) |
| Ability to make economically sound design choices | 17.5% | [docs/economics.md](docs/economics.md) |
| Remaining 30% | — | Not given. The deliverables handout also judges how well the choices are communicated ([Q8](docs/open-questions.md)) |

## Final deliverables

All due on the day of the final presentation. Full requirements are in
[docs/requirements.md](docs/requirements.md#final-deliverables). What the team handed in, dated 2026-12-10, is in
[submission/](submission/) as received: CAD (STEP), drawings and presentation (PDF), and the supporting documents
([references.md](docs/references.md#received-2026-12-21-the-hand-in)). The presentation gives no cost per pump.

- CAD models (STEP) and drawings for every part, off-the-shelf parts included, each with our own part number. Made
  parts get GD&T and, if cast or molded, parting line, draft, gates and ejectors.
- Assembly drawings with exploded views, a BOM (with consumables) and fastener torque specs.
- Drawings on paper at B size (11 × 17 in), and as PDF.
- Material comparisons (PDF). Cost comparisons were dropped on 2026-12-10, when the cost analysis was cancelled.
- A 10-minute presentation, Q&A included, that gives the predicted production cost per pump (a rough estimate is
  fine).

## Repo map

| Path | What it holds |
|---|---|
| [AGENTS.md](AGENTS.md) | Instructions for AI agents working in this repo: where things go, uv, writing style, git |
| [docs/requirements.md](docs/requirements.md) | The brief, our interpretation of it, and derived numbers |
| [docs/open-questions.md](docs/open-questions.md) | Unanswered questions and the working assumptions we use until they're answered |
| [docs/decisions.md](docs/decisions.md) | Decision log: what was decided, when, and why |
| [docs/functional-design.md](docs/functional-design.md) | Operating principle, sizing, vane layout trade, functional risks |
| [docs/materials.md](docs/materials.md) | Material requirements and candidates per component |
| [docs/manufacturing.md](docs/manufacturing.md) | Process candidates per component at 7,000 units/yr |
| [docs/economics.md](docs/economics.md) | Cost model structure and economic levers |
| [docs/serviceability.md](docs/serviceability.md) | Field repair, remanufacture and recycling: service routes, design features, repair-vs-swap decision |
| [docs/bom.md](docs/bom.md) | Bill of materials for the assembly drawing (R3-00), with screw torques and consumables |
| [docs/references.md](docs/references.md) | Sources |
| [calcs/](calcs/) | Python calculations, run with uv (below). Every number in the docs should trace back to a script here |
| [docs/figures/](docs/figures/) | Graphs written by the calculation scripts (vane-pocket model), the running-pump GIF; FEA images in `fea/`; CFD flow pictures in `cfd/`; the classed parts in `classing/`; Granta chart and datasheet screenshots in `granta/` |
| [data/granta/](data/granta/) | Granta EduPack Pass/Fail tables, one per selection project ([materials.md](docs/materials.md#selection-in-granta)) |
| [notes/](notes/) | Teammates' notes as received (Word, PDF), dated snapshots of the team task tracker and the team's tolerance workbook (Excel). Their content is in the docs ([references.md](docs/references.md#team-notes)) |
| `course/` | Course lecture files, on one machine only: git-ignored, because the repo is public. Their content is in the docs ([references.md](docs/references.md#course-material)) |
| `media/` | Videos and animations for the presentation (CFD flow, pressure, the running pump), on one machine only: git-ignored, too big for git |
| [cad/](cad/) | STEP snapshots of the team's Onshape CAD, as received ([references.md](docs/references.md#team-cad)), checked by `calcs/cad_check.py`. `2026-12-21__*` is a later export of the design handed in, made after the course: the assembly, the parts file and the purchased parts, with the raw castings and their mold splits in `2026-12-21__castings/` ([D51](docs/decisions.md)). One file isn't as received: `*_classed.step`, the team's parts file with its surface classing finished by `calcs/surface_classing.py`. `models/` holds design studies in code, the running-pump animation (`pump_running.py`) and the motor fit (`motor_fit.py`), both with WEG's motor placed by `weg_motor.py` and both on the 2026-12-10 file, which has the final design's geometry, and `drawings/` review PDFs, all from text-to-cad. `drawings/2026-12-21/` holds the team's drawings from that export, as DXF: the sheets handed in, plus R3-01 and the template ([drawing check](docs/manufacturing.md#drawing-check-2026-12-21)). `drawings/2026-12-10/` holds the check of the team's drawings of that day: redlines and corrected versions, as DXF ([drawing check](docs/manufacturing.md#drawing-check-2026-12-10)). `drawings/bought/` holds the bought parts' drawings, PDF and DXF on the team's template, made by `drawings/bought_parts.py` ([D49](docs/decisions.md)). `vendor/` holds makers' STEPs of purchased parts, as received |
| [submission/](submission/) | The team's hand-in, as received ([D51](docs/decisions.md), [references.md](docs/references.md#received-2026-12-21-the-hand-in)): CAD (STEP), the main and bought-part drawings and the presentation (PDF), and the supporting documents. Its videos and slide deck are in `media/submission/`, on one machine only. Never edited |

The CAD was done in Onshape, which was the master during the project. The hand-in in `submission/` and the STEP
snapshots in `cad/` are the record ([D51](docs/decisions.md)). Design studies, FEA
and review drawings use [text-to-cad](https://github.com/earthtojake/text-to-cad), and CFD uses OpenFOAM v2606, both
installed on one machine only ([D6](docs/decisions.md#d6-tooling)).

## Running the calculations

The environment is managed with [uv](https://docs.astral.sh/uv/): Python 3.12 (`.python-version`), packages in
`pyproject.toml`, exact versions in `uv.lock`. `uv run` installs what's missing on first use.

```sh
uv run calcs/r134a_properties.py
uv run calcs/displacement.py
uv run calcs/reliability.py
uv run calcs/pressure_cases.py
uv run calcs/vane_kinematics.py
uv run calcs/vane_pocket_model.py    # about a minute; also redraws docs/figures/
uv run calcs/motor_sizing.py         # shaft power at the CAD size and the smallest sizes, against the motor (D35)
uv run calcs/cad_check.py            # measures the assembly as handed in (about a minute); give a path for
                                     # another, --parts <file> to compare a parts-only export with it,
                                     # --swap <file> to measure it with that export's changed parts in place, and
                                     # --against <file> to compare it part by part with another snapshot
uv run calcs/swept_volume.py         # the swept volume counted exactly from the CAD, with its under-vane grooves
                                     # (about 15 s)
uv run calcs/casting_stock.py        # the raw castings against the machined parts: stock, mold split, draft
                                     # (about a minute)
uv run calcs/surface_classing.py     # checks and finishes the team's surface classing of 2026-12-10, writes the
                                     # classed STEP to cad/ (a few seconds)
uv run calcs/bom.py                  # the BOM from the assembly as handed in, with screw torques (about 10 s)
uv run calcs/material_comparison.py  # writes docs/material-comparison.pdf, the material comparison deliverable
uv run calcs/cost_document.py        # writes docs/cost-and-economic-choices.pdf (runs the cost estimate, about 15 s)
uv run calcs/design_document.py      # writes docs/design-calculations.pdf, the design calculations summary
uv run calcs/tolerance_stacks.py     # the team's tolerance stacks S1-S8, reproduced and checked against the CAD;
                                     # give a path to check a newer workbook
uv run calcs/tolerance_sheet.py      # writes docs/tolerance-stacks.xlsx, a short table of the stacks for the report
uv run calcs/cost_estimate.py        # rough cost per pump, low to high, from the hand-in (about 10 s)
uv run calcs/cfd_ports.py            # CFD of the port passages with OpenFOAM, on the 2026-12-08 assembly; redraws
                                     # docs/figures/cfd/ (see its docstring for the run time; --report redraws from
                                     # the last run)
uv run calcs/cfd_pumping.py          # animation of the pump at work, from that CFD (about 3 minutes)
uv run calcs/cfd_vanes.py            # CFD with the vanes moving, pumping element only (about 25 minutes)
uv run calcs/cfd_pump.py --preview   # CFD of the whole pump with the vanes moving: half a turn from rest (about 20
                                     # minutes to solve); without --preview, four turns (about 2 hours, not run yet)
uv run calcs/frames_to_mp4.py <frames> <out.mp4>   # PNG frames to an MP4, after a video script below
```

The CFD videos are drawn in ParaView, with its own Python (`pvbatch`), not with uv, after the CFD runs they show:

```sh
PVBATCH=/Applications/ParaView-6.2.1.app/Contents/bin/pvbatch
$PVBATCH --force-offscreen-rendering calcs/cfd_videos.py <look>   # pockets, particles, front, glow or sweep
$PVBATCH --force-offscreen-rendering calcs/cfd_pump_video.py      # the whole pump, the camera circling it
```

Each script prints Markdown tables that are pasted into the docs.
