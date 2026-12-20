import unittest
from fastapi.testclient import TestClient
from app import app, generate


class ModelTest(unittest.TestCase):
    def setUp(self):
        self.c = self.enterContext(TestClient(app))
        self.row = dict(vibration=6, temperature=88, load=82, hours=2000)

    def test_threshold(self):
        def at(t):
            return self.c.post('/api/predict', json=self.row | dict(threshold=t)).json()
        low, high = at(0.1), at(0.8)
        self.assertEqual(low['score'], high['score'])
        self.assertLessEqual(low['evaluation']['fn'], high['evaluation']['fn'])
        self.assertGreaterEqual(low['evaluation']['fp'], high['evaluation']['fp'])
        self.assertEqual(sum(low['evaluation'][k] for k in ['tp','tn','fp','fn']), 960)
        self.assertAlmostEqual(sum(low['importance'].values()), 1)

    def test_validation(self):
        self.assertEqual(self.c.get('/').status_code, 200)
        self.assertEqual(self.c.post('/api/predict', json=self.row | {'load':110}).status_code, 422)
        self.assertEqual(len(set(generate()[2])), 100)
