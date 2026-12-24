# FloodSense architecture

~~~mermaid
flowchart TD
 A["D drive bootstrap"] --> B["Public object fetch"]
 B --> C["Immutable sample and SHA-256 inventory"]
 C --> D["Pair check and alignment"]
 D --> E["Run folder and GeoPackage"]
 E --> F["Loopback service"]
 F --> G["FloodSense web interface"]
 F --> H["FloodSense Qt window"]
 G --> I["SQLite review log"]
 H --> I
~~~

| Boundary | Implementation | Behavior |
|---|---|---|
| Workspace | [Bootstrap](../scripts/bootstrap.ps1), [Python checks](../src/geoai/paths.py) | Fixed project root, local temporary paths and component checks |
| Input | [Fetch](../scripts/fetch.ps1), [configuration](../configs/pilot.yaml) | Only the five pinned objects. Network use is explicit. |
| Measurement | [Pilot](../src/geoai/pilot.py) | Checks hashes, mapping row, RGB order and CRS. Bilinear post warp and nearest mask. Union of original projected road lines by label. Reject duplicate IDs. |
| Storage | [GIS writer](../src/geoai/gis.py) | SQLite GeoPackage with WKB geometry. Reopens through GDAL. Publish by renaming a partial run directory. |
| Local service | [HTTP and SQLite](../src/geoai/service.py) | Snapshot of latest completed run, verified output hashes, random loopback port and secret path. Fixed endpoints, bounded notes, optimistic version checks. |
| Interaction | [HTML](../web/index.html), [controls](../web/app.js), [theme](../web/theme.js), [styles](../web/style.css) | Linked image coordinates and comparison canvas. Project theme read before paint. No online basemap. |
| Windows | [Qt](../src/geoai/desktop.py), [launcher](../packaging/windows/Launch.cs), [builder](../packaging/windows/build.ps1) | Private Python and Qt runtime, local WebEngine profile and request filter. Installer verifies companion ZIP. |

The local service supports GET event, before.png, after.png, reviews and Help under a temporary private URL. POST reviews accepts id, v and note. HTTP 409 requires a reload and review. POST theme accepts light, dark or system. The viewer lists existing export paths. No remote upload, training service or cloud profile is enabled. The server deployment profile and inference interface are pending.

## Output contracts

| Output | Stable keys and fields | Required evidence and checks |
|---|---|---|
| event_manifest.json | Schema 1, run, event_id, tile, associations, assets, features, checksums | Pinned hashes, matching tile and intersecting grids. acquired_at null means time unavailable. |
| exposure.gpkg | exposure.asset_id unique text, kind and status text, nullable bridge and level text, length_m or area_m2 real, geometry EPSG:32632 | Original lines and polygons. Verify IDs, CRS, totals and per-feature measures. Null metric means inapplicable. |
| overlay.png | Run and tile, 650 × 650 | Visual inspection only. See also full-size before.png, after.png and valid.png. |
| flood_probability.tif | Planned float probability 0–1 per valid pixel on pre grid, separate nodata | Requires validated model, independent masks and calibration. Check range, grid and coverage. |
| connectivity_scenarios.csv | Planned graph_version, event_id, edge_id, state, affected_destination_ids and pair counts | Dated origins and destinations and reviewed topology. Compare one edge at a time. |
| inspection_queue.csv | Planned graph_version, edge_id, scenario delta in pairs, measured minutes, rank and source IDs | Verify stable ordering, cost evidence and scenario linkage. Missing costs preclude rate ranking. |
| Review report | Planned run ID, source tile and scenario IDs, bridge_level, observed_length_m, unknown_length_m, closure_evidence_id | Must trace claims to dated evidence. Missing closure ID precludes closure claims. |

Only the first three rows are produced. The local notes table uses a composite run, feature ID and integer version key. Times are UTC. A withdrawal is another entry. Theme settings are separate from evidence.

src/geoai/scheme.py passes a live Windows light or dark change to the open desktop page.
