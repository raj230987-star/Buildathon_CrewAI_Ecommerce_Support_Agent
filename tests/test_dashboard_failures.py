
import sys
import unittest

from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.dashboard_data import (
    load_dashboard_data,
    get_dashboard_summary
)


CUSTOMER_ID = "CUST-004"

API_FAILURE = {
    "success": False,
    "message": "Simulated API failure"
}


# =====================================================
# AUTOMATED FAILURE HANDLING TESTS
# =====================================================

class TestDashboardFailures(unittest.TestCase):

    def setUp(self):

        # Mock all four APIs.
        # No actual backend requests are required.

        api_definitions = {
            "orders": ("get_orders", "orders"),
            "cart": ("get_cart", "items"),
            "tickets": ("get_tickets", "tickets"),
            "returns": ("get_returns", "returns")
        }

        self.apis = {}

        for name, definition in api_definitions.items():

            function_name, record_field = definition

            patcher = patch(
                f"frontend.dashboard_data.{function_name}",
                return_value={
                    "success": True,
                    "customer_id": CUSTOMER_ID,
                    record_field: []
                }
            )

            self.apis[name] = patcher.start()

            self.addCleanup(patcher.stop)

    def test_01_all_apis_successful(self):

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertTrue(summary["success"])
        self.assertFalse(summary["partial_failure"])
        self.assertEqual(summary["errors"], {})

    def test_02_cart_api_failure(self):

        self.apis["cart"].return_value = API_FAILURE

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertTrue(summary["success"])
        self.assertTrue(summary["partial_failure"])
        self.assertIn("cart", summary["errors"])

        self.assertIsNone(
            summary["statistics"]["cart_total"]
        )

        self.assertEqual(
            summary["statistics"]["total_tickets"],
            0
        )

    def test_03_orders_api_failure(self):

        self.apis["orders"].return_value = API_FAILURE

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertTrue(summary["partial_failure"])

        self.assertIsNone(
            summary["statistics"]["total_orders"]
        )

    def test_04_tickets_api_failure(self):

        self.apis["tickets"].return_value = API_FAILURE

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertTrue(summary["partial_failure"])

        self.assertIsNone(
            summary["statistics"]["total_tickets"]
        )

    def test_05_returns_api_failure(self):

        self.apis["returns"].return_value = API_FAILURE

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertTrue(summary["partial_failure"])

        self.assertIsNone(
            summary["statistics"]["approved_refunds"]
        )

    def test_06_multiple_api_failures(self):

        self.apis["cart"].return_value = API_FAILURE
        self.apis["tickets"].return_value = API_FAILURE
        self.apis["returns"].return_value = API_FAILURE

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertTrue(summary["success"])
        self.assertTrue(summary["partial_failure"])
        self.assertEqual(len(summary["errors"]), 3)

    def test_07_complete_api_failure(self):

        for api in self.apis.values():

            api.return_value = API_FAILURE

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertFalse(summary["success"])
        self.assertEqual(len(summary["errors"]), 4)

        self.assertIn(
            "All dashboard data services",
            summary["message"]
        )

    def test_08_total_failure_not_partial(self):

        for api in self.apis.values():

            api.return_value = API_FAILURE

        data = load_dashboard_data(CUSTOMER_ID)

        self.assertFalse(data["success"])
        self.assertFalse(data["partial_failure"])

    def test_09_invalid_customer_id(self):

        summary = get_dashboard_summary("INVALID")

        self.assertFalse(summary["success"])

        for api in self.apis.values():

            api.assert_not_called()

    def test_10_customer_id_normalization(self):

        summary = get_dashboard_summary(" cust-004 ")

        self.assertTrue(summary["success"])

        self.assertEqual(
            summary["customer_id"],
            CUSTOMER_ID
        )

        for api in self.apis.values():

            api.assert_called_once_with(CUSTOMER_ID)

    def test_11_invalid_response_structure(self):

        self.apis["cart"].return_value = None

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertIn("cart", summary["errors"])

    def test_12_missing_record_field(self):

        self.apis["tickets"].return_value = {
            "success": True,
            "customer_id": CUSTOMER_ID
        }

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertIn("tickets", summary["errors"])

    def test_13_invalid_record_collection(self):

        self.apis["returns"].return_value = {
            "success": True,
            "customer_id": CUSTOMER_ID,
            "returns": "Invalid records"
        }

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertIn("returns", summary["errors"])

    def test_14_invalid_individual_record(self):

        self.apis["orders"].return_value = {
            "success": True,
            "customer_id": CUSTOMER_ID,
            "orders": ["Invalid order"]
        }

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertIn("orders", summary["errors"])

    def test_15_response_customer_mismatch(self):

        self.apis["cart"].return_value = {
            "success": True,
            "customer_id": "CUST-001",
            "items": []
        }

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertIn("cart", summary["errors"])

    def test_16_ticket_customer_mismatch(self):

        self.apis["tickets"].return_value = {
            "success": True,
            "customer_id": CUSTOMER_ID,
            "tickets": [
                {"customer_id": "CUST-001"}
            ]
        }

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertIn("tickets", summary["errors"])

        self.assertEqual(
            summary["recent_tickets"],
            []
        )

    def test_17_return_customer_mismatch(self):

        self.apis["returns"].return_value = {
            "success": True,
            "customer_id": CUSTOMER_ID,
            "returns": [
                {"customer_id": "CUST-002"}
            ]
        }

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertIn("returns", summary["errors"])

    def test_18_cart_item_customer_mismatch(self):

        self.apis["cart"].return_value = {
            "success": True,
            "customer_id": CUSTOMER_ID,
            "items": [
                {"customer_id": "CUST-002"}
            ]
        }

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertIn("cart", summary["errors"])

    def test_19_api_exception_handling(self):

        self.apis["orders"].side_effect = RuntimeError(
            "Simulated internal exception"
        )

        summary = get_dashboard_summary(CUSTOMER_ID)

        self.assertTrue(summary["success"])
        self.assertTrue(summary["partial_failure"])

        self.assertEqual(
            summary["errors"]["orders"],
            "Unable to retrieve valid customer data."
        )

    def test_20_successful_empty_data(self):

        summary = get_dashboard_summary(CUSTOMER_ID)

        statistics = summary["statistics"]

        self.assertTrue(summary["success"])
        self.assertFalse(summary["partial_failure"])

        self.assertEqual(statistics["total_orders"], 0)
        self.assertEqual(statistics["cart_total"], 0)
        self.assertEqual(statistics["total_tickets"], 0)
        self.assertEqual(statistics["total_returns"], 0)


if __name__ == "__main__":

    print("=" * 65)
    print("SHOPSPHERE - DASHBOARD API FAILURE HANDLING TESTS")
    print("=" * 65)

    unittest.main(verbosity=2)

