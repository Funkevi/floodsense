# FloodSense

Compare satellite images from before and after a flood to decide which roads and buildings need closer inspection.

![Version](https://img.shields.io/badge/version-0.1.5-FF973D) ![Platform](https://img.shields.io/badge/platform-Windows%20x64-1458C8) ![Python](https://img.shields.io/badge/python-3.11.9-1458C8) ![Data](https://img.shields.io/badge/data-real%20satellite%20imagery-09254A) ![Works offline](https://img.shields.io/badge/works-offline-09254A)

![FloodSense showing linked before and after satellite views of a German town with a bridge selected](docs/images/overview.png)

> [!NOTE]
> This is a research preview. The repository holds the source code, tests and documentation. There is no app download yet, and FloodSense must not be used to decide whether a road is safe.

[Demo](#demo) · [Features](#features) · [Screenshots](#screenshots) · [Results](#results) · [Proof](#proof) · [Architecture](#architecture) · [Get started](#get-started) · [Limits](#limits) · [Credits](#credits)

## Demo

![Animated preview of FloodSense running on three datasets, at double speed](demo/preview.gif)

**[Download the full video](https://github.com/Funkevi/floodsense/raw/main/demo/floodsense-demo.mp4)** (mp4, 4:09, 16 MB, no sound) or see [all 19 screenshots](demo/README.md).

| Place | Data | Flooded road | Checked |
|---|---|---:|---:|
| Germany, tile 0_41_59 | SpaceNet 8, July 2021 flood. The app's own tile | 2,446.5 m | 20 roads, 82 buildings |
| Germany, tile 0_40_59 | SpaceNet 8, same flood, new tile | 393.0 m | 12 roads, 73 buildings |
| Louisiana, tile 0_21_21 | SpaceNet 8, Hurricane Ida, 2021 | 2,526.1 m | 13 roads, 111 buildings |

Flood labels come from SpaceNet analysts. FloodSense measures them and does not predict flooding.

The app is built for one fixed sample. The other places ran in separate copies with the sample settings changed and the calculations left as they are.

## Features

- **Linked before and after views.** Move or zoom one image and the other follows. A slider wipes between the two.
- **Roads and buildings you can check one by one.** Each has its flood label, its length or area, and a plain warning about what the label cannot prove.
- **Unknown stays unknown.** A road without a flood label is shown as a dashed orange line, never as dry.
- **Review notes with history.** Saving or undoing a note adds an entry. Nothing is overwritten.
- **Map-ready output.** Results are saved as a GeoPackage that opens in QGIS and other mapping software.
- **Private by design.** After setup everything runs on your computer. There is no upload, account or online basemap.

## Screenshots

| Compare with the slider | Inspect a bridge |
|---|---|
| ![Slider wiping between the before and after image in the dark theme](docs/images/comparison.png) | ![Zoomed view of a bridge with an unknown flood label](docs/images/crossing.png) |
| The slider at 41% in the dark theme. | The bridge is 34.7 m long. Water below may leave the deck clear, so it stays unconfirmed. |

| Check the source files | See what was exported |
|---|---|
| ![Source pair window with file names and checksums](docs/images/input.png) | ![Evidence exports window with road totals](docs/images/exports.png) |
| File names, sizes and SHA-256 checksums for both images. | Every total shown in the app is also in the saved files. |

More: [dark theme](docs/images/dark.png) · [building view](docs/images/building.png) · [small screen](docs/images/narrow.png) · [200% zoom](docs/images/zoomed.png)

## Results

One tile from the 2021 flood in Germany (SpaceNet 8, tile 0_41_59):

| Measure | Flooded | Unknown | Total |
|---|---:|---:|---:|
| Roads | 14 | 6 | 20 |
| Road length | 2,446.5 m | 312.7 m | 2,759.2 m |
| Buildings | 76 | 6 | 82 |

The flood labels come from SpaceNet analysts. FloodSense aligns the images, measures the labelled features and shows them for review. It does not predict flooding itself.

## Proof

These checks run on the real tile, not on made-up data.

| Claim | Evidence | Last run |
|---|---|---|
| The code does what it should | 16 of 16 automated tests pass | 25 Dec 2026 |
| Labels match the provider's own table | All 197 table rows match the 102 mapped features: 175 flooded, 22 unknown | 25 Dec 2026 |
| Road length is right | The original map lines and the separate reference table both give 2,759.187 m | 25 Dec 2026 |
| The road network is intact | 115 segments and 117 junctions form two connected parts | 25 Dec 2026 |
| Text is readable | Lowest text contrast is 5.23:1 in light and 7.60:1 in dark. The WCAG AA minimum is 4.5:1 | 25 Dec 2026 |
| Setup is safe | Installing, refusing to overwrite, removing and rolling back all kept the user's notes and runs | 25 Dec 2026 |
| The numbers do not depend on the desktop app | Standalone Chrome showed the same roads, buildings and lengths | 23 Dec 2026 |

**One open question:** the provider's published road lengths add up to 2,761.314 m, which is 2.1 m more than its own map lines. The cause is not known, so FloodSense uses the map lines.

**Overall status:** 20 of 32 acceptance checks are verified, 3 are pending and 9 are blocked, mostly by missing outside evidence. See the [full checklist](docs/acceptance.md), the [validation record](docs/VALIDATION.md) and the [build checksums](docs/RELEASE.md).

## Architecture

```mermaid
flowchart TB
  A["SpaceNet 8 tile<br/>2 images, labels, 2 tables"]
  B["fetch.ps1<br/>size and SHA-256 check"]
  C["pilot.py<br/>align images, measure features"]
  D["gis.py<br/>write and reopen GeoPackage"]
  E[("exposure.gpkg<br/>event_manifest.json<br/>overlay.png")]
  F["service.py<br/>local web service"]
  G["Desktop window<br/>Qt WebEngine"]
  H["Browser view"]
  I[("review.db<br/>note history")]
  A -->|download once| B
  B -->|verified files| C
  C -->|roads and buildings| D
  D -->|published only when complete| E
  E -->|hashes checked on open| F
  F --> G
  F --> H
  F <-->|add or undo a note| I
  classDef blue fill:#1458C8,stroke:#09254A,color:#FFFFFF
  classDef navy fill:#09254A,stroke:#1458C8,color:#FFFFFF
  classDef orange fill:#FF973D,stroke:#BA4800,color:#071A33
  class A,B,C,D blue
  class E,I navy
  class F,G,H orange
```

Blue is input and processing, navy is saved data, and orange is what you open.

| Part | File | What it does |
|---|---|---|
| Download | [fetch.ps1](scripts/fetch.ps1) | Gets five fixed public files and checks each one |
| Measurement | [pilot.py](src/geoai/pilot.py) | Puts both images on one grid, joins split roads, measures length and area |
| Map output | [gis.py](src/geoai/gis.py) | Writes the GeoPackage, then reopens it to confirm it is valid |
| Road network | [network.py](src/geoai/network.py) | Checks which road pieces connect, without guessing closures |
| Local service | [service.py](src/geoai/service.py) | Serves the run on a random local port and private address |
| Interface | [index.html](web/index.html), [app.js](web/app.js) | Linked image views, slider, feature list and notes |
| Windows app | [desktop.py](src/geoai/desktop.py), [Launch.cs](packaging/windows/Launch.cs) | Opens the same interface in its own window |

**Design choices**

- A run is written to a temporary folder and renamed only when every check passes, so a crash never leaves a half-finished result.
- Notes live apart from the measurements. Reviewing can never change the evidence.
- If two windows edit the same note, the second save is refused instead of replacing the first.

The [architecture document](docs/ARCHITECTURE.md) lists every output and its fields.

**Built with** Python 3.11.9, NumPy 2.2.6, Rasterio 1.4.3, Shapely 2.1.1, pyproj 3.7.1, PySide6 6.10.2, SQLite, plain HTML, CSS and JavaScript, and a small C# launcher. [Exact versions](requirements.lock)

## Get started

You need Windows x64, Git, PowerShell 7 and a D: drive. The scripts only run from the exact folder below. Internet access is needed for the first two setup steps.

```powershell
git clone -c core.autocrlf=false https://github.com/Funkevi/floodsense.git "D:\Chatgpt projects\GeoRescue-AI"
Set-Location "D:\Chatgpt projects\GeoRescue-AI"
.\scripts\runtime.ps1        # private Python, nothing installed system-wide
.\scripts\fetch.ps1          # the real SpaceNet sample
.\scripts\run.ps1 pilot      # align, measure and save a run
.\scripts\run.ps1 desktop    # open the app
```

| To do this | Run |
|---|---|
| Run the tests | `.\scripts\run.ps1 test` |
| Recheck the road network | `.\scripts\run.ps1 network` |
| Use a browser instead | `.\scripts\run.ps1 serve`, then open the printed address |

Setup on a second computer has not been tested yet. The [user guide](docs/HOW_TO_USE.md) has the full walkthrough.

## First walkthrough

1. Open **Sources** to see the two images and their checksums. Press Escape to close.
2. Choose **Full tile**, then **Compare**, and move the slider with the arrow keys.
3. Pick **Bridges** in the list. Check both ends of the dashed white line.
4. Choose **Next unresolved road** to go to the next road without a flood label.
5. Write what you see and choose **Save note**. **Undo last note** withdraws it and keeps the history.
6. Open **Exports** to find the folder with the GeoPackage.

## Project layout

```text
configs/     the fixed sample and its checksums
demo/        video and screenshots from runs on three datasets
docs/        guide, architecture, validation, checklist, screenshots
packaging/   Windows launcher and installer source
scripts/     setup, download and run commands
src/geoai/   processing, local service and desktop window
tests/       automated checks
web/         interface shared by the desktop app and browser
```

Folder and program names keep the project's original name, GeoRescue-AI.

## Limits

- It covers one tile from one flood. It says nothing about how well the method works elsewhere.
- The source files have no capture times, so the before and after order cannot be confirmed from them.
- The labels were drawn from images. Nobody checked them on the ground.
- A flood label does not prove a road is closed, and a missing label does not prove it is open.
- There is no route planning, damage estimate or flood prediction.

## Troubleshooting

| What you see | What to try |
|---|---|
| No completed inspection | Run `fetch.ps1`, then `run.ps1 pilot`. |
| Wrong workspace | Move the project to the exact folder shown in [Get started](#get-started). |
| Cannot save a note | Keep your text, check that D: has space, then reopen the app. |

## Documentation

[User guide](docs/HOW_TO_USE.md) · [Architecture](docs/ARCHITECTURE.md) · [Validation](docs/VALIDATION.md) · [Checklist](docs/acceptance.md) · [Data card](docs/DATA_CARD.md) · [Model card](docs/MODEL_CARD.md) · [Decisions](docs/decisions.md) · [Release notes](docs/RELEASE.md) · [Origins](ORIGIN.md)

## Credits

Imagery and labels: SpaceNet Partners, © Maxar, [SpaceNet 8](https://spacenet.ai/sn8-challenge/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The screenshots and the demo video adapt this material by aligning, cropping and drawing over it, and are shared under the same licence.

No licence has been chosen for the source code yet, so please ask before reusing it. Libraries keep their own licences. See [origins](ORIGIN.md).
