# FloodSense 0.1.5 · 2026-12-25

Built, installed and checked on this computer. See [release notes](docs/RELEASE.md) and the [checklist](docs/acceptance.md). Open work needs a clean Windows account or outside data, as listed there.

## Earlier status

# FloodSense 0.1.3 · local preview

Revision 3 SHA-256 6834033406DD167CCDEEFC1D7ECCA20F91F2122FC9DFE264A20502602627512E. Working directory D:\Chatgpt projects\GeoRescue-AI. G0 local checks passed. G1 chronology blocked. Later individual software checks passed without clearing the research gates. No publication. Planned repository Funkevi/floodsense.

Run .\scripts\run.ps1 desktop to see linked Germany imagery and the unconfirmed bridge. Installed entry installed/FloodSense-0.1.3/GeoRescueAI.exe. Run .\scripts\run.ps1 test to repeat thirteen passing checks. Last verified run runs/36a79fc8791d496e8dcd6689717cd983 contains event_manifest.json, overlay.png and exposure.gpkg with 102 features. See [validation](docs/VALIDATION.md) and [ledger](docs/acceptance.md).

PowerShell 7.7.0 on Windows 10.0.26300. i5-1235U, 16.89 GB runtime memory ceiling, Intel Iris Xe driver 31.0.101.4502. CPU only. Python Store alias skipped. .local/envs/python/python.exe 3.11.9 with private wheels. Windows System32 curl and Framework64 v4.0.30319 csc read in place. Network DNS restricted by default. Approved public downloads succeeded. Project 4.29 GiB including retired builds, below 10 GiB. About 59 GiB free at resumption. No new large jobs.

Executed scripts/runtime.ps1, scripts/fetch.ps1, scripts/run.ps1 pilot and test, packaging/windows/build.ps1, verified SHA256SUMS, portable check, quiet install, installed check and capture. No duplicate build on resume. Early raster offset typo and invalid compiler identifier fixed. Qt required normal GUI access and logged GPU context warnings. CPU captures succeeded. Results and release limits in docs.

Next action is a clean standard-user Windows test of the same signed-off local files. Estimate 1–2 days for clean installation, upgrade and rollback checks once a test account is available, 2–4 days for alignment and label audits after acquisition metadata arrives, and several weeks for multi-scene learning and graph evaluation after independent references are available. Provider and reviewer wait times unknown. These are planning estimates only.
## 2026-12-22 · Source research update

Recovered after session interruption. No active Python or build worker, no evidence of an application crash. 60.0 GB free on D: and approximately 3.36 GB available memory at training preflight. Single CPU worker. Verified both saved research hashes. No duplicate training launched.

Run .\scripts\run.ps1 network then .\scripts\run.ps1 test. Eleven checks passed. reports/network-ef1040dde819432fb56cf9c9bb8e5376.json records exact endpoint topology and the length reconciliation. reports/087bfd8e79e94ff19b86b6a9af03802d contains the local RGB training checkpoint and crosswalk. Repeat only when needed with .\scripts\run.ps1 research. See docs/VALIDATION.md. These are source CLI additions. The previously tested 0.1.2 Windows viewer is unchanged.

Next evidence needed is the original acquisition metadata for Maxar 10500500C4DD7000 and 10500500E6DD3C00. Public event listing at maxar-open-data.s3.amazonaws.com returned HTTP 404 on retry. Neither TIFF nor mapping supplies timestamps. Retry metadata lookup when a working provider catalog or licensed scene metadata becomes available. Validate IDs, footprints, UTC order and cutoff before enabling temporal replay. Independent origin and entrance observations, closure logs and reviewed topology are still absent. Do not promote the single-scene model. Previous release estimates remain provisional.

## 2026-12-22 · FloodSense 0.1.3

Latest local launch installed/FloodSense-0.1.3/GeoRescueAI.exe. The portable ZIP, installer, icon, Qt shell, frontend and screenshot guide have been refreshed. Prior installation retained. Thirteen checks passed including palette tests. See docs/VALIDATION.md. All prior chronology, learning validation and release blockers remain. Next run .\scripts\run.ps1 serve to check the shared interface in an independently isolated browser with D: profile storage. Continue with authenticated acquisition metadata when available. No public release.


## 2026-12-23 · Browser, chronology and evaluation

Resumed with no active training, service or build job. D: had 50.9 GB free at preflight and 46.3 GB free at the final check. About 4.02 GB memory available at preflight. The master prompt hash matched Revision 3. No build restart was required.

Recovered the successful isolated Chrome report at reports/browser-2dce5bcdf9f34e4f87157559ff2efc45.json. The repeatable entry point after scripts/bootstrap.ps1 is .local/envs/python/python.exe scripts/webcheck.py. This uses a new D: profile and a local test response that waits for image decode. Chrome matched the desktop totals and crossing, switched themes while preserving the selection and zoom, exercised the comparison and Exports controls, and restored the initial theme. Chrome refused remote debugging and Edge exited without a test connection in the discarded approach. Actual keyboard traversal, live operating-system theme change and browser relaunch persistence still need verification.

Run .\scripts\run.ps1 test for the 15 passing checks and .\scripts\run.ps1 evaluation-audit to reproduce the original development loss from the verified saved checkpoint. Run scripts/inspect_chronology.py with the same bootstrapped Python for the original TIFF metadata and pairing columns. reports/network-70272423885e45638906592acc260f62.json contains the latest topology result. No changes to the installed 0.1.3 viewer were required.

The current Vantor bucket had 12 event prefixes with no matching 2021 Germany or European flood name. The pinned TIFFs and pairing table omit capture times. Retrieve metadata for the two exact IDs before enabling historical replay. Independent evaluation requires dated reference labels, an approved split and frozen tolerances. Facility inspection ranking also needs reviewed connectivity, origins and destinations. Public release still requires clean-machine verification and the existing release reviews.
