# FloodSense 0.1.2 validation

Windows NT 10.0.26300, PowerShell 7.7, Core i5-1235U, approximately 15.7 GiB available to the runtime, Intel Iris Xe 31.0.101.4502. CPU only. No GPU training. [Data](DATA_CARD.md) and [model](MODEL_CARD.md).

Run .\scripts\run.ps1 pilot then .\scripts\run.ps1 test in the prepared workspace. Development runs f6b94ab86d7a4597aa4259cdcaa33605 and 36a79fc8791d496e8dcd6689717cd983 reproduced these totals. No holdout or generalization estimate.

| Measure | Result |
|---|---:|
| Valid grid pixels | 1,690,000 / 1,690,000 |
| Flood-labeled roads | 14 / 20 |
| Unknown roads | 6 / 20 |
| Flood-labeled buildings | 76 / 82 |
| Unknown buildings | 6 / 82 |
| Union of road geometry | 2,759.187 m |
| Flood-labeled length | 2,446.520 m |
| Unknown length | 312.667 m |

No explicit dry or obscured GeoJSON labels. The union check uses 0.001 m arithmetic tolerance. GDAL reopened 102 features in EPSG:32632 and compared IDs and length or area to the projected geometry. The provider reference CSV sums to 2,761.314 m across 115 segments, 2.127 m above the original vector union. The reason remains unverified. These are related representations, not independent field evidence. Complete grid coverage cannot establish visibility or correct alignment.

Eight unittest cases passed for isolation checks, file hashes, missing labels, bridge review, a split real line, export hashes, review version conflicts and local service routes. The seam test exercises geometry primitives only. A real multi-tile graph and an independent temporal replay remain outstanding. See [acceptance](acceptance.md).

## 2026-12-22 reconciliation and graph audit

Run .\scripts\run.ps1 network and .\scripts\run.ps1 test. Eleven tests passed. Same-grid reprojection of CSV vertices to EPSG:32632 and line union yields 2759.187307440 m versus 2759.187307439 m for the source. The discrepancy resides in published length attributes. Their original measurement method is unknown. The 175 positive rows agree with provider flood labels. All 22 False entries map to unknown features. Preserve the null status.

The undirected graph uses shared endpoints only. Its 115 segments link 117 nodes in two components of 113 and 4 nodes. There are 6,334 reachable unordered endpoint pairs. Removing each segment separately reduces this count. Subdividing each segment in turn preserves all original node partitions. These are topology checks, not field evidence about bridges, lanes, closures or facilities. See the model card for the separate single-scene training check.

## 0.1.3 · 2026-12-22

Blue, orange and white interface with navy dark mode. Source commands .\scripts\run.ps1 test and .\scripts\run.ps1 network. Thirteen tests passed. Primary text contrast 6.44 and 9.64, status 6.86 and 7.60, keyboard outlines against page background 4.86 and 8.09 for light and dark respectively. These are token checks, not a complete accessibility audit.

The portable capture, local installer, installed check and installed capture exited successfully. The theme reverted to System after capture. scripts/check_render.py verified the two 420 × 460 interior image crops had identical RGB values across themes at workstation scaling. Both 360 CSS pixel and 200% zoom captures fit their viewport. All three release hashes matched. The two EXEs for launching, frontend files and icon matched between portable and installed builds. The original 36a79fc8791d496e8dcd6689717cd983 before, after, valid grid and GeoPackage hashes remain unchanged. Historical overlay files retain their original colors. New exports use blue and orange. The shared web interface was rendered in Qt WebEngine. Independent browser testing, live system preference changes, full keyboard traversal and clean-machine testing remain pending.

## 2026-12-23 · Additional verification

Independent headless Chrome in a project-local D: profile loaded the real tile. It matched the 20 roads, 82 buildings, 2,446.5 m flooded, 312.7 m unknown and 34.7 m unconfirmed crossing shown in the desktop viewer. The test used the normal JavaScript handlers for Light and Dark, selection preservation at 2×, the comparison slider at 41%, and the 2,759.2 m Exports total. It restored the prior System setting. Test-only response scripts waited for image decode and invoked the controls. Physical key input, live system changes, and relaunch persistence were outside this browser run. Reproduce with scripts/webcheck.py after bootstrapping Python. Evidence is local in reports/browser-2dce5bcdf9f34e4f87157559ff2efc45.json.

The audit command .\scripts\run.ps1 evaluation-audit verified the development checkpoint, training source and imagery, then recomputed the weighted loss of 0.6703769202836581 across 67,600 sampled pixels with 4,615 building positives. The agreement tolerance is 1e-12. This used the original fitting sample. The evaluation check withholds held-out metrics pending dated references, an approved split and frozen tolerances. Fifteen local tests passed.

The current [Vantor catalog](https://registry.opendata.aws/vantor-open-data/) listed 12 event prefixes, with no name matching the 2021 Germany or European flood. That index may omit legacy events. The pinned TIFF tags and pairing table provided no exact scene capture times. Historical replay remains blocked for this pair. The temporal unit test uses clock values solely to exercise cutoff and timezone handling.
