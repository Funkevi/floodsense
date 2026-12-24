# FloodSense origins

Original implementation for GeoRescue-AI. No third-party project, template, training run or imported checkpoint. [Data and attribution](docs/DATA_CARD.md). The open data provider lists CC BY-SA 4.0. Source code licensing remains undecided.

[CPython 3.11.9](https://www.python.org/downloads/release/python-3119/) embedded x64, PSF license. Official PyPI wheels via pip 25.1.1. [Exact versions and hashes](requirements.lock). NumPy, Rasterio, Shapely, affine, click, cligj and click-plugins use BSD-family licenses. Pillow MIT-CMU, pyproj, attrs and pyparsing MIT, certifi MPL-2.0. PySide6 and shiboken6 6.10.2 list LGPLv3 and GPL alternatives. Bundled native libraries and Qt WebEngine notices need separate review before redistribution. The Windows launcher uses the existing Windows .NET Framework compiler. Local preview only.

2026-12-22. Original NumPy RGB baseline, seed 37. Local checkpoint reports/087bfd8e79e94ff19b86b6a9af03802d/building.npz SHA-256 edc1cdfb7aaf52f19f59061cf5b7800cde1f78a6226235b283537a7377cb0cb6. No parent model or third-party weights. See docs/MODEL_CARD.md.
