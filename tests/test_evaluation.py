import unittest

from geoai.evaluation import DEVELOPMENT_REPORT, verify_development
from geoai.paths import safe


class EvaluationAudit(unittest.TestCase):
    def test_saved_development_checkpoint(self):
        if not safe('reports/' + DEVELOPMENT_REPORT + '/building.npz').exists():
            self.skipTest('Local development checkpoint is excluded from distribution')
        result = verify_development()
        self.assertEqual(result['scope'], 'development replay')
        self.assertEqual(result['pixels'], 67600)
        self.assertEqual(result['positives'], 4615)
        self.assertAlmostEqual(result['weighted_loss'], .6703769202836581, places=12)

