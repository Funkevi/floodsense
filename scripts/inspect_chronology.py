"""Inventory metadata from the pinned rasters and provider pairing."""
import csv
import json

import rasterio

from geoai.paths import digest, safe
from geoai.service import latest

manifest, _ = latest()
rasters = [a for a in manifest['assets'] if a.get('bands') == 'RGB']
inventory = []
for asset in rasters:
    path = safe(asset['path'])
    if digest(path) != asset['sha256']:
        raise ValueError('Source checksum mismatch')
    with rasterio.open(path) as raster:
        tags = {'default': raster.tags()}
        for namespace in raster.tag_namespaces():
            if namespace != 'DERIVED_SUBDATASETS':
                tags[namespace] = raster.tags(ns=namespace)
        band_tags = {}
        for band in raster.indexes:
            band_tags[band] = {'default': raster.tags(band)}
            for namespace in raster.tag_namespaces(band):
                band_tags[band][namespace] = raster.tags(band, ns=namespace)
        inventory.append({'id': asset['asset_id'], 'sha256': asset['sha256'],
                          'dataset_tags': tags, 'band_tags': band_tags})
mapping = next(a for a in manifest['assets'] if a['asset_id'].endswith('_mapping.csv'))
path = safe(mapping['path'])
if digest(path) != mapping['sha256']:
    raise ValueError('Mapping checksum mismatch')
with path.open(newline='', encoding='utf-8') as stream:
    reader = csv.DictReader(stream)
    rows = [row for row in reader if row.get('label') == manifest['tile'] + '.geojson']
print(json.dumps({'run': manifest['run'], 'rasters': inventory,
                  'pairing_fields': reader.fieldnames, 'pairing_rows': rows}, indent=2))


