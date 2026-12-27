"""Проверка ключевых сценариев ABAC без Docker."""
from __future__ import annotations

import unittest

from app.policy import evaluate


class AbacTests(unittest.TestCase):
    def test_head_views_own_work_type_any_district(self):
        # Елена — руководитель отдела «appraisal»
        checks = evaluate("elena", "R-101", "view")  # central
        self.assertTrue(all(c["ok"] for c in checks))
        checks = evaluate("elena", "R-102", "view")  # leninsky
        self.assertTrue(all(c["ok"] for c in checks))

    def test_head_cannot_confirm(self):
        checks = evaluate("elena", "R-302", "confirm")
        self.assertFalse(all(c["ok"] for c in checks))

    def test_executor_own_district_and_type(self):
        # Павел — appraisal + central
        self.assertTrue(all(c["ok"] for c in evaluate("pavel", "R-101", "view")))
        self.assertTrue(all(c["ok"] for c in evaluate("pavel", "R-101", "change_status")))
        # другой район
        self.assertFalse(all(c["ok"] for c in evaluate("pavel", "R-102", "view")))

    def test_reviewer_only_done_in_district(self):
        # Игорь — reviewer central
        self.assertTrue(all(c["ok"] for c in evaluate("igor", "R-302", "confirm")))  # done, central
        self.assertFalse(all(c["ok"] for c in evaluate("igor", "R-101", "confirm")))  # created
        self.assertFalse(all(c["ok"] for c in evaluate("igor", "R-201", "confirm")))  # done, но leninsky


if __name__ == "__main__":
    unittest.main()
