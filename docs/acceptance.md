# FloodSense acceptance ledger

All rows apply to version 0.1.2. Commands run from the project root. Test means scripts/run.ps1 test. Pilot means scripts/run.ps1 pilot. Capture means installed/FloodSense-0.1.2/GeoRescueAI.exe capture. Evidence run 36a79fc8791d496e8dcd6689717cd983.

| ID | Requirement | Command | Expected | Observed | Artifact | Status |
|---|---|---|---|---|---|---|
| G0 | Local isolation | Test | Reject unsafe path strings | 9 denied without writes, project 4.29 GiB | STATUS.md | verified |
| G1 / GeoRescue-01 | Source hashes and overlay | Pilot | Paired imagery | Five objects verified, 102 features | runs/36a79fc8791d496e8dcd6689717cd983/overlay.png | verified |
| GeoRescue-01 time | Chronology and historical replay | Pilot | Post later than pre | Source times unavailable | DATA_CARD.md | blocked |
| G2 / GeoRescue-02 | Geometry and masks | Pilot | Grid, independent alignment, widths, split audit | Grid aligned, landmark residuals, widths and splits outstanding | VALIDATION.md | pending |
| G3 / GeoRescue-06 | Measurement and GIS reopen | Pilot | Original IDs and projected measures | 102 verified via GDAL, reference difference 2.127 m | exposure.gpkg | verified |
| G4 / GeoRescue-03 | Four-head learning | Training pending | Masked gradients, resume | No reviewed independent split | MODEL_CARD.md | blocked |
| GeoRescue-04 | Connectivity and ranking | Ranking pending | Dated destinations and network | Graph, closures, costs and entrances absent | ARCHITECTURE.md | blocked |
| G5 / GeoRescue-05 | Bridge and missing label | Test | Unknown, review required | Real bridge unconfirmed, withheld flood label unknown | tests/test_pilot.py | verified |
| GeoRescue-05 seam | Union and duplicate checks | Test | Continuous line, unique IDs | Primitive checks pass, multi-tile pipeline untested | tests/test_pilot.py | pending |
| GeoRescue-06 remaining | Probability TIFF, queue and scenario CSVs, review report | Pilot | Evidence-backed outputs | No model or reviewed graph, omitted | ARCHITECTURE.md | blocked |
| G6 | Local UI and notes | Test, capture | Version conflict and restart | Stale write, reopen, undo and draft recovery passed in 0.1.5 | tests/matrix.py | verified |
| UI1 | Appearance | Capture | Light and dark retain selection | Same bridge, zoom and measurements, System preference restored | images/dark.png | verified |
| UI2 | Responsive view | Capture | No page overflow | 360 px and 200% fit | images/narrow.png, images/zoomed.png | verified |
| UI3 | Comparison and navigation | Capture | Slider, next unknown road, building, results | All rendered | images/comparison.png, images/exports.png | verified |
| UI4 | Additional interaction checks | Manual pending | System change, relaunch, keyboard, blocked storage, long names, mid-job changes, export parity, cancellation | 0.1.5 passed live system theme, relaunch, keyboard, blocked storage, 500 character notes, failed save and recovery, export parity and a stopped pilot run. The app has no background jobs, so mid-job changes do not apply | tests/matrix.py, tests/scheme_check.py, tests/lifecycle.py, tests/cancel.py, scripts/webcheck.py | verified |
| G7 local | Checksum and install | Setup quiet, EXE check, capture | Local launch | Three hashes matched, installer and installed capture exit 0 | dist/windows/SHA256SUMS.txt | verified |
| G7 release | Clean account and lifecycle | Manual pending | Offline replay, update, rollback, removal | Same workstation only, unsigned, redistribution review open | RELEASE.md | pending |
| G8 | Operational use | Independent review | Tolerances and approval | Missing independent observations and approval | VALIDATION.md | blocked |
| Docs | Navigation | Local path scan | Existing files | Local targets resolve, public links answered on 2026-12-25 and every diagram rendered offline | tests/diagrams.py | verified |
| 2026-12-22 GeoRescue-01 | Source chronology | network | Fail closed | Missing TIFF times, public catalog 404 | STATUS.md | blocked |
| GeoRescue-02 | Match reference vectors | test | All original IDs represented | 197 rows, 102 IDs, 22 negative rows have unknown source status | crosswalk.csv | verified |
| GeoRescue-04/05 | Endpoint graph | network | Preserve components after cuts are rejoined | 115 edge removals and subdivisions verified, 113 + 4 nodes | network-ef1040dde819432fb56cf9c9bb8e5376.json | verified |
| G4 development | Pre-image RGB smoke fit | research | Finite gradients and identical resumed update | 120 steps and exact reload, no holdout | 087bfd8e79e94ff19b86b6a9af03802d/audit.json | verified |
| G4 full | Paired model and blinded evaluation | research | Four independent heads | Single-image baseline only, missing reviewed spatial split and chronology | MODEL_CARD.md | blocked |
| 0.1.3 UI | Palette and contrast | scripts/run.ps1 test | AA token thresholds | 13 tests passed | tests/test_palette.py | verified |
| 0.1.3 UI | Render parity | installed capture and scripts/check_render.py | Same RGB crops | Two identical interiors, System restored | images/dark.png | verified |
| 0.1.3 G7 | Local package checks | Setup quiet, check, capture | Local install and launch | Exit 0, three SHA-256 matches | dist/windows/SHA256SUMS.txt | verified |
| 2026-12-23 G6 | Independent Chrome evidence and controls | scripts/webcheck.py | App renders and matches desktop | 20 roads and 82 buildings, bridge unconfirmed, theme, slider and Exports passed | reports/browser-2dce5bcdf9f34e4f87157559ff2efc45.json | verified |
| 2026-12-23 GeoRescue-01 | Replay clock validation | scripts/run.ps1 test | Exclude future, reject malformed inputs | Cutoff, timezone, ordering and unavailable dates passed | tests/test_network.py | verified |
| 2026-12-23 GeoRescue-01 | Validate actual scene chronology | scripts/inspect_chronology.py | Authenticated capture times | TIFF and mapping fields lack times, current Vantor event listing has no matching prefix | reports/chronology-36a79fc8791d496e8dcd6689717cd983-reviewed.json | blocked |
| 2026-12-23 G4 | Recompute development loss | scripts/run.ps1 evaluation-audit | Verified checkpoint yields recorded value | 0.6703769202836581 on 67,600 development pixels | reports/evaluation-audit-36a79fc8791d496e8dcd6689717cd983.json | verified |
| 2026-12-23 G4 | Independent evaluation | scripts/run.ps1 evaluation-audit | Held-out score with uncertainty | Requires reviewed split, dated references and agreed tolerances | docs/VALIDATION.md | blocked |

