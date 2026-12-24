# FloodSense

Compare satellite images from before and after a flood to decide which roads and buildings need closer inspection.

For example, the German sample contains a bridge with no flood label. Look at the deck and approaches before requesting a field check. Visible water alone cannot confirm a road closure.

**Windows development preview** · [How to use](docs/HOW_TO_USE.md) · [Five-minute walkthrough](#first-walkthrough) · [Local build](docs/RELEASE.md) · [Help](#help)

There is no public download. This repository holds the source code and documentation. The app packages and source data are not included. In the prepared project, run `.\scripts\run.ps1 desktop` from PowerShell or open `dist/windows/GeoRescueAI/GeoRescueAI.exe`. The [setup guide](docs/HOW_TO_USE.md) explains how to prepare the real sample.

![Light theme showing linked before and after satellite views of Germany with a bridge selected](docs/images/overview.png)

*1. The two panels cover the same ground. Solid blue marks a provider flood label. Orange dashes mean the status is unknown. The selected feature is white.*

## First walkthrough

1. Open **Sources**. Check the [SpaceNet 8 Germany](https://spacenet.ai/sn8-challenge/) sample, tile 0_41_59. Both acquisition dates are missing. Use Escape to close the panel.
2. Choose **Full tile** and turn on **Annotations**. Choose **Compare** and move the slider with the arrow keys. Turn off **Annotations** to inspect the original scene without lines.
3. Choose **Bridges**. The crossing measures 34.7 m within this tile. Check both ends of the white dashed line. Choose **Next unresolved road** to inspect another gap.
4. Select **Buildings** to see footprint area in square metres. Enter an observation and choose **Save note**. Reopen the same run to see its history. **Undo last note** records a withdrawal.
5. Choose **Exports**. The folder shown contains an annotated image, a source record and **exposure.gpkg**, a map file you can open in geographic information system software such as QGIS.

![Dark theme showing the same source imagery and inspection controls](docs/images/dark.png)

*2. Choose Light, Dark or System in the Theme menu. System follows the device appearance. The selected road and image pixels stay the same.*

## Reading the result

The sample has 20 road features and 82 buildings. The road labels cover 2,446.5 m marked flooded and 312.7 m unknown. A missing label cannot establish dry conditions. The building labels describe nearby water. They do not establish damage. There is no verified route, facility ranking or closure prediction.

After setup, the viewer, local web service, notes and exports work from local files. Keep the temporary web link private. Notes and preferences remain in the project. The portable ZIP contains the application folder. The installer verifies that ZIP and extracts an installed copy. Neither includes raw imagery.

## Help

| What you see | What to try |
|---|---|
| No completed inspection | Follow the [input and processing steps](docs/HOW_TO_USE.md). |
| Unknown status | Inspect the source pixels and record missing evidence. |
| Cannot save | Keep your draft, check D: access and reopen the latest run. |
| Missing model | The label viewer needs no weights. Predictions are unavailable. |
| Export looks different | Check the tile, run ID, units and annotation version before comparing. |

## Developer setup

Use Windows x64 and PowerShell 7 in the designated project directory. The first two commands need internet access. Run each separately.

~~~powershell
.\scripts\runtime.ps1
.\scripts\fetch.ps1
.\scripts\run.ps1 pilot
.\scripts\run.ps1 test
.\scripts\run.ps1 serve
~~~

Open the loopback URL printed by the last command. Stop with Ctrl+C. Use the desktop command above for the native window.

~~~mermaid
flowchart LR
 A["SpaceNet 8 Germany"] --> B["Verify files and pair images"]
 B --> C["Align imagery and measure labels"]
 C --> D["GeoPackage and run manifest"]
 D --> E["Local review service"]
 E --> F["FloodSense"]
 F --> G["Local review history"]
~~~

[Architecture](docs/ARCHITECTURE.md) · [Validation](docs/VALIDATION.md) · [Acceptance](docs/acceptance.md) · [Data card](docs/DATA_CARD.md) · [Model card](docs/MODEL_CARD.md) · [Origins](ORIGIN.md)

The screenshots adapt SpaceNet Partners imagery and labels, © Maxar, under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes include alignment, overlay and cropping in the application. No source-code license has been granted here. The app packages are not published until their review is finished.

