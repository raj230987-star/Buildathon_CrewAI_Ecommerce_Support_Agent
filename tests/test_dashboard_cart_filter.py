
import sys
import unittest

from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.dashboard_data import get_dashboard_summary


# =====================================================
# MOCK CUSTOMER CART RECORDS
# =====================================================

def create_cart_item(number, status="Active"):

    return {
        "cart_id": f"CART-TEST-{number:03d}",
        "product": f"Test Product {number}",
        "quantity": 1,
        "unit_price": 100,
        "total_price": 100,
        "status": status,
        "added_at": f"2026-12-{number:02d} 10:00:00"
    }


def create_dashboard_data(cart_items):

    return {
        "success": True,
        "customer_id": "CUST-004",
        "partial_failure": False,
        "errors": {},
        "orders": [],
        "cart": cart_items,
        "tickets": [],
        "returns": []
    }


# =====================================================
# CART FILTERING TESTS
# =====================================================

class TestDashboardCartFilter(unittest.TestCase):

    def get_mock_summary(self, cart_items):

        with patch(
            "frontend.dashboard_data.load_dashboard_data",
            return_value=create_dashboard_data(cart_items)
        ):

            return get_dashboard_summary("CUST-004")

    def test_01_active_items_only(self):

        items = [
            create_cart_item(1, "Active"),
            create_cart_item(2, "Removed"),
            create_cart_item(3, "Active")
        ]

        summary = self.get_mock_summary(items)

        recent = summary["recent_cart_items"]

        self.assertEqual(len(recent), 2)

        self.assertTrue(
            all(item["status"] == "Active" for item in recent)
        )

    def test_02_filter_before_limit(self):

        active_items = [
            create_cart_item(i, "Active")
            for i in range(1, 7)
        ]

        removed_items = [
            create_cart_item(i, "Removed")
            for i in range(7, 12)
        ]

        summary = self.get_mock_summary(
            active_items + removed_items
        )

        recent = summary["recent_cart_items"]

        self.assertEqual(len(recent), 5)

        self.assertTrue(
            all(item["status"] == "Active" for item in recent)
        )

    def test_03_latest_active_items(self):

        items = [
            create_cart_item(i)
            for i in range(1, 8)
        ]

        summary = self.get_mock_summary(items)

        actual_ids = [
            item["cart_id"]
            for item in summary["recent_cart_items"]
        ]

        expected_ids = [
            f"CART-TEST-{i:03d}"
            for i in [7, 6, 5, 4, 3]
        ]

        self.assertEqual(actual_ids, expected_ids)

    def test_04_all_inactive_items(self):

        items = [
            create_cart_item(i, "Removed")
            for i in range(1, 6)
        ]

        summary = self.get_mock_summary(items)

        self.assertEqual(
            summary["recent_cart_items"],
            []
        )

        self.assertEqual(
            summary["statistics"]["cart_records"],
            0
        )

    def test_05_empty_cart(self):

        summary = self.get_mock_summary([])

        self.assertTrue(summary["success"])

        self.assertEqual(
            summary["recent_cart_items"],
            []
        )

    def test_06_missing_status(self):

        item = create_cart_item(1)

        del item["status"]

        summary = self.get_mock_summary([item])

        self.assertEqual(
            summary["recent_cart_items"],
            []
        )

    def test_07_statistics_include_all_active_items(self):

        items = [
            create_cart_item(i)
            for i in range(1, 9)
        ]

        summary = self.get_mock_summary(items)

        statistics = summary["statistics"]

        self.assertEqual(statistics["cart_records"], 8)
        self.assertEqual(statistics["cart_quantity"], 8)
        self.assertEqual(statistics["cart_total"], 800)

        self.assertEqual(
            len(summary["recent_cart_items"]),
            5
        )

    def test_08_original_records_not_modified(self):

        items = [
            create_cart_item(1, "Active"),
            create_cart_item(2, "Removed")
        ]

        original_items = [
            item.copy()
            for item in items
        ]

        self.get_mock_summary(items)

        self.assertEqual(items, original_items)

    def test_09_live_customer_cart(self):

        summary = get_dashboard_summary("CUST-004")

        self.assertTrue(summary["success"])
        self.assertFalse(summary["partial_failure"])

        statistics = summary["statistics"]

        self.assertEqual(statistics["cart_records"], 5)
        self.assertEqual(statistics["cart_quantity"], 8)
        self.assertAlmostEqual(statistics["cart_total"], 15192)

        self.assertEqual(
            len(summary["recent_cart_items"]),
            5
        )

    def test_10_live_empty_customer_cart(self):

        summary = get_dashboard_summary("CUST-010")

        self.assertTrue(summary["success"])
        self.assertFalse(summary["partial_failure"])

        self.assertEqual(
            summary["recent_cart_items"],
            []
        )

        self.assertEqual(
            summary["statistics"]["cart_total"],
            0
        )


if __name__ == "__main__":

    print("=" * 65)
    print("SHOPSPHERE - DASHBOARD CART FILTERING TESTS")
    print("=" * 65)

    unittest.main(verbosity=2)
