# FloodSense data card

One development tile from [SpaceNet 8 Germany Training Public](https://spacenet.ai/sn8-challenge/), event year 2021. SpaceNet Partners, Maxar satellite imagery and analyst annotations. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Aligned imagery, overlays and captures are adaptations under the same terms. Source data stays outside version control.

The pilot uses 0_41_59, selected for its many positive road labels. This is selection bias. No training, tuning or test split was created. The scene is unsuitable for a prevalence or performance claim. See [Hänsch et al., 2022](https://elib.dlr.de/191307/1/Hansch_SpaceNet_8_-_The_Detection_of_Flooded_Roads_and_Buildings_CVPRW_2022_paper.pdf) for annotation conventions.

| Input | Bytes | Role |
|---|---:|---|
| Germany_Training_Public_label_image_mapping.csv | 17,450 | Provider pairing |
| Germany_Training_Public_reference.csv | 2,161,947 | Comparison with the challenge representation |
| 10500500C4DD7000_0_41_59.tif | 4,320,872 | Before, 1300 × 1300 |
| 10500500E6DD3C00_0_41_59.tif | 1,855,338 | After, 786 × 786 |
| 0_41_59.geojson | 55,897 | Source of feature IDs, shapes and exposure labels |

See [pinned SHA-256 values](../configs/pilot.yaml). Download verifies object sizes and single-part ETags. The provider mapping supplies the order. The rasters provide no acquisition time. Neither the object revision nor import time is an observation time. Historical replay remains disabled. The specific sensor models and orthorectification residuals are unverified.

RGB digital numbers use scale 1 and offset 0. The source grids use longitude and latitude in degrees, EPSG:4326. Column increases eastward and row southward. Affines reference pixel corners. The center is at column and row plus 0.5. The pre image declares 255 as nodata and the post image declares none. The validity image intersects dataset masks. It cannot establish optical visibility. Vector source CRS84 uses longitude first. Metric lengths and areas use EPSG:32632. No elevation is used.

The reference CSV has 99 positive and 16 negative road pieces, plus 76 positive and 6 negative buildings. The GeoJSON has 14 positive and 6 unlabeled roads and 76 positive and 6 unlabeled buildings. Negative reference entries are not a verified crosswalk to missing annotations. Nulls remain unknown. Building labels indicate nearby water. No bridge or road status is a verified closure.
