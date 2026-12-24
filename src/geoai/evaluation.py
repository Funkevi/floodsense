"""Reproduce the saved development loss and report the independent evaluation gate."""
import json
import re

import numpy as np
from PIL import Image
from shapely import Polygon, contains_xy, union_all

from .paths import digest, safe
from .pilot import require
from .service import latest

DEVELOPMENT_REPORT = '087bfd8e79e94ff19b86b6a9af03802d'
CHECKPOINT_SHA256 = 'edc1cdfb7aaf52f19f59061cf5b7800cde1f78a6226235b283537a7377cb0cb6'


def verify_development():
    report_dir = 'reports/' + DEVELOPMENT_REPORT
    audit = json.loads(safe(report_dir + '/audit.json').read_text())
    require(re.fullmatch('[0-9a-f]{32}', audit['parent']), 'invalid development run ID')
    run_dir = 'runs/' + audit['parent']
    manifest = json.loads(safe(run_dir + '/event_manifest.json').read_text())
    require(manifest['run'] == audit['parent'], 'mismatched development run')
    require(audit['source'] == digest(safe('src/geoai/research.py')), 'training source hash changed')
    for item in manifest['assets']:
        require(digest(safe(item['path'])) == item['sha256'], 'source hash changed')
    preview = safe(run_dir + '/before.png')
    require(digest(preview) == manifest['checksums']['before.png'], 'preview hash changed')
    checkpoint = safe(report_dir + '/building.npz')
    require(digest(checkpoint) == audit['outputs']['building.npz'] == CHECKPOINT_SHA256,
            'development checkpoint hash changed')
    with np.load(checkpoint, allow_pickle=False) as saved:
        require(str(saved['run']) == manifest['run'] and str(saved['schema']) == 'rgb-building-v1',
                'incompatible checkpoint')
        require(int(saved['steps']) == audit['steps'] and int(saved['seed']) == audit['seed'],
                'checkpoint metadata mismatch')
        weights = [saved[f'arr_{i}'] for i in range(4)]
    require([w.shape for w in weights] == [(3, 8), (8,), (8, 1), (1,)], 'weight shapes')
    require(all(np.isfinite(w).all() for w in weights), 'nonfinite weights')

    rows, columns = np.mgrid[0:1300:5, 0:1300:5]
    footprints = union_all([Polygon(feature['xy']) for feature in manifest['features']
                            if feature['kind'] == 'building'])
    labels = contains_xy(footprints, columns + .5, rows + .5).reshape(-1, 1)
    with Image.open(preview) as image:
        rgb = np.asarray(image)[rows, columns].reshape(-1, 3) / 255.
    require(labels.size == audit['samples'] and labels.sum() == audit['positive'], 'label replay')
    input_weights, input_bias, output_weights, output_bias = weights
    hidden = np.tanh(rgb @ input_weights + input_bias)
    logits = hidden @ output_weights + output_bias
    balance = np.where(labels, .5 / labels.mean(), .5 / (1. - labels.mean()))
    loss = float(np.mean(balance * (np.logaddexp(0, logits) - labels * logits)))
    require(abs(loss - audit['loss']) <= 1e-12, 'development loss differs')
    return {'run': manifest['run'], 'pixels': labels.size, 'positives': int(labels.sum()),
            'weighted_loss': loss, 'scope': 'development replay'}


def publish():
    development = verify_development()
    current, _ = latest()
    timing = [a['asset_id'] for a in current['assets'] if a.get('bands') == 'RGB'
              and not a.get('acquired_at')]
    print(json.dumps({
        'development': development,
        'independent_evaluation': 'blocked',
        'prerequisites': ['approved leakage-audited spatial split',
                          'dated, reviewed reference labels',
                          'frozen metrics and tolerances'],
        'missing_acquisition_metadata': timing
    }, indent=2))

