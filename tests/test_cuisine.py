import os
import sys
import unittest
from unittest.mock import Mock, patch

import pandas as pd


class CuisineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The evaluator loads all databases and changes directory at import time.
        cwd = os.getcwd()
        path = patch.object(sys, "path", sys.path.copy())
        ui = patch.dict(sys.modules, {"gradio": Mock()})
        try:
            with path, ui, patch("pandas.read_csv"):
                from evaluation import hard_constraint
        finally:
            os.chdir(cwd)
        cls.evaluator = hard_constraint

    def test_destination_meals_after_an_origin_meal(self):
        restaurants = pd.DataFrame(
            [
                {"Name": "Cafe", "City": "Boston", "Cuisines": "French"},
                {"Name": "Bistro", "City": "Chicago", "Cuisines": "Italian"},
                {"Name": "Grill", "City": "Chicago", "Cuisines": "Mexican"},
            ]
        )
        plan = [
            {
                "breakfast": "Cafe, Boston",
                "lunch": "Bistro, Chicago",
                "dinner": "Grill, Chicago",
            }
        ]
        query = {
            "days": 1,
            "org": "Boston",
            "local_constraint": {"cuisine": ["Italian", "Mexican"]},
        }
        with patch.object(self.evaluator.restaurants, "data", restaurants):
            self.assertEqual(self.evaluator.is_valid_cuisine(query, plan), (True, None))
            query["local_constraint"]["cuisine"] = ["French"]
            self.assertFalse(self.evaluator.is_valid_cuisine(query, plan)[0])
