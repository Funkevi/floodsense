# How to use FloodSense

This Windows pilot opens one preselected public sample. Use it to decide which roads need inspection. Never use these labels to dispatch responders or choose a safe route.

## 1. Open the Germany sample

Use Windows x64 and PowerShell 7. Keep the project at D:\Chatgpt projects\GeoRescue-AI. Allow 3 GiB free for setup. Use the project root for every command.

The [SpaceNet 8 training catalog](https://spacenet.ai/sn8-challenge/) provides a Germany RGB GeoTIFF pair, a line and polygon GeoJSON, the mapping CSV and reference CSV. [Download the pairing table](https://spacenet-dataset.s3.amazonaws.com/spacenet/SN8_floods/Germany_Training_Public/Germany_Training_Public_label_image_mapping.csv). The five inputs total 8,411,504 bytes. Source event year 2021. Exact acquisition times unavailable. SpaceNet Partners, imagery © Maxar, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The screenshots show imagery aligned to the before grid, with annotations and interface added. The adapted imagery remains under CC BY-SA 4.0.

From a source checkout, run these commands individually. The first two require network access. Skip them when the local environment and verified inputs already exist.

~~~powershell
.\scripts\runtime.ps1
.\scripts\fetch.ps1
.\scripts\run.ps1 pilot
.\scripts\run.ps1 desktop
~~~

The first command installs a private runtime. Fetch checks the five source objects. The pilot accepts only the pinned hashes in configs/pilot.yaml. Other scenes and manual project creation are unavailable. Processing creates a new run folder and prints its ID. Ctrl+C interrupts a foreground job. Restart fetch to continue a partial transfer. Restart pilot to recompute. Incomplete runs stay separate. The app opens the newest completed run on launch.

For the web view run **.\scripts\run.ps1 serve**. Open the printed temporary loopback URL privately. Stop the service with Ctrl+C. The desktop keeps its own browser state local. No network is needed after setup.

## 2. Inspect the source pair

![1. FloodSense light view with road annotations](images/overview.png)

Choose **Sources**. Confirm tile 0_41_59, the catalog IDs, dimensions and missing dates. Press Escape to return. Source order comes from the mapping file. Grid coverage does not prove that a road is visible.

![2. Source IDs and checksums](images/input.png)

![Dark view with the same bridge and road labels](images/dark.png)

Choose **Theme** to switch between System, Light and Dark. A project setting persists across launches. Click **Compare**, focus the slider and use the arrow keys to adjust the amount of before imagery visible on the left. At 0% only the after image is visible. At 100% only the before image is visible. Click **Compare** again for paired panels. **Full image** hides the inspector. **Full tile** resets zoom. Click imagery to zoom there, or use + and −. Toggle **Annotations** to inspect the pixels.

![3. Dark comparison with before imagery on the left](images/comparison.png)

## 3. Check a road or building

Select **Bridges** and inspect the highlighted white dashed crossing. Orange dashes indicate unknown flood status. Blue solid lines indicate provider flood labels. Water or debris near a road does not establish closure. The white selection retains the status pattern. **Next unresolved road** cycles through roads requiring review. This is a checklist, not a facility-access ranking.

![4. Bridge evidence in linked panels](images/crossing.png)

Choose **Buildings** to see footprint area in square metres. The annotation describes nearby flood evidence. It cannot establish interior damage.

![5. Building selection and area](images/building.png)

Type a factual observation and click **Save note**. Reopen the same run to see it. **Undo last note** appends a withdrawal and preserves history. A conflict means another reviewer saved first. Copy the draft, reopen and check their note. Notes belong to one run and stay out of the GIS export.

## 4. Find results

**Exports** shows the existing run folder. Open exposure.gpkg in a GIS viewer and select the exposure layer. Road length is in metres. Check event_manifest.json for provenance. No queue CSV or access scenarios are available without a reviewed network and dated origins and destinations. No model is required. Flood probabilities and closure predictions are unavailable.

![6. Saved export paths and totals](images/exports.png)

## Local Windows build

The internal filenames remain GeoRescueAI.exe and GeoRescueAI-Setup-x64.exe. Use only a locally built, verified package. No public release is available. The portable folder is dist/windows/GeoRescueAI. Keep its runtime alongside the EXE. The installer needs FloodSense-0.1.5.zip beside it. It installs to installed/FloodSense-0.1.5 under this project. Open GeoRescueAI.exe there. The package reads the same project runs. Raw imagery is excluded. After fetching the sample, use the EXE with the pilot argument to process it, then launch normally. Do not bypass Windows warnings.

## Recovery and maintenance

- No completed inspection means the five inputs need processing. For a checksum error preserve the original and compare it to the pinned source. Never rename a different scene to match.
- If D: is read-only or full, restore access or free space on D: before retrying. If memory runs low close other jobs and retry this one tile. No GPU or cloud fallback is used.
- If a run fails integrity checks, preserve it and repeat pilot from verified inputs. Missing models are expected.
- Close the viewer and service before backing up runtime/review.db, runtime/theme.txt, data/raw, configs and runs to a new folder inside this project. Restore those files together and check the run ID and review history. Keep the earlier version during updates. Reinstalling over an existing version is refused. For manual uninstall remove only the installed version folder after closing it. Leave the project data and runtime intact. Backup, update and removal need independent acceptance testing.






