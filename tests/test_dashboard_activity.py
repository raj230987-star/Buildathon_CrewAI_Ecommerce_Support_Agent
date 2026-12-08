
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import inspect
import json

# Configure project root.

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.dashboard_data import (
    get_dashboard_summary,
    calculate_dashboard_statistics
)

from frontend.views import dashboard as d

from frontend.config import NAVIGATION_ITEMS


# =====================================================
# 1. LIVE CUSTOMER ACTIVITY TESTS
# =====================================================

class TestLiveCustomerActivity(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.customers = {}

        for number in range(1, 11):

            customer_id = f"CUST-{number:03d}"

            cls.customers[customer_id] = (
                get_dashboard_summary(customer_id)
            )

    def test_01_all_customers_success(self):

        for customer_id, summary in self.customers.items():

            with self.subTest(customer=customer_id):

                self.assertTrue(summary["success"])
                self.assertFalse(summary["partial_failure"])
                self.assertEqual(
                    summary["customer_id"],
                    customer_id
                )

    def test_02_active_cart_records(self):

        summary = self.customers["CUST-004"]

        self.assertEqual(
            summary["statistics"]["cart_records"],
            5
        )

    def test_03_cart_quantity(self):

        summary = self.customers["CUST-004"]

        self.assertEqual(
            summary["statistics"]["cart_quantity"],
            8
        )

    def test_04_cart_total(self):

        summary = self.customers["CUST-004"]

        self.assertAlmostEqual(
            summary["statistics"]["cart_total"],
            15192.0
        )

    def test_05_cart_item_subtotal(self):

        items = self.customers[
            "CUST-004"
        ]["recent_cart_items"]

        for item in items:

            self.assertEqual(
                item["total_price"],
                item["quantity"] * item["unit_price"]
            )

    def test_06_ticket_statistics(self):

        statistics = self.customers[
            "CUST-004"
        ]["statistics"]

        self.assertEqual(statistics["total_tickets"], 3)
        self.assertEqual(statistics["open_tickets"], 2)
        self.assertEqual(statistics["resolved_tickets"], 1)

    def test_07_ticket_customer_isolation(self):

        for customer_id, summary in self.customers.items():

            for ticket in summary["recent_tickets"]:

                self.assertEqual(
                    ticket["customer_id"],
                    customer_id
                )

    def test_08_ticket_email_status(self):

        tickets = self.customers[
            "CUST-004"
        ]["recent_tickets"]

        for ticket in tickets:

            self.assertEqual(
                d.format_ticket_email_status(
                    ticket["email_status"]
                ),
                "Dry Run - No emails sent"
            )

    def test_09_return_statistics(self):

        statistics = self.customers[
            "CUST-004"
        ]["statistics"]

        self.assertEqual(statistics["total_returns"], 1)

        self.assertAlmostEqual(
            statistics["approved_refunds"],
            2499.0
        )

    def test_10_return_customer_isolation(self):

        for customer_id, summary in self.customers.items():

            for item in summary["recent_returns"]:

                self.assertEqual(
                    item["customer_id"],
                    customer_id
                )

    def test_11_replacement_request(self):

        returns = self.customers[
            "CUST-005"
        ]["recent_returns"]

        self.assertEqual(len(returns), 1)

        self.assertEqual(
            d.format_return_request_amount(returns[0]),
            "Replacement"
        )

    def test_12_empty_customer_activity(self):

        summary = self.customers["CUST-010"]
        statistics = summary["statistics"]

        self.assertEqual(statistics["cart_records"], 0)
        self.assertEqual(statistics["cart_quantity"], 0)
        self.assertEqual(statistics["cart_total"], 0)
        self.assertEqual(statistics["total_tickets"], 0)
        self.assertEqual(statistics["total_returns"], 0)

        self.assertEqual(summary["recent_cart_items"], [])
        self.assertEqual(summary["recent_tickets"], [])
        self.assertEqual(summary["recent_returns"], [])

    def test_13_recent_record_limits(self):

        for summary in self.customers.values():

            self.assertLessEqual(
                len(summary["recent_cart_items"]),
                5
            )

            self.assertLessEqual(
                len(summary["recent_tickets"]),
                3
            )

            self.assertLessEqual(
                len(summary["recent_returns"]),
                3
            )

    def test_14_recent_records_sorting(self):

        sections = [
            ("recent_cart_items", "added_at"),
            ("recent_tickets", "created_at"),
            ("recent_returns", "created_at")
        ]

        for summary in self.customers.values():

            for section, date_field in sections:

                dates = [
                    item[date_field]
                    for item in summary[section]
                ]

                self.assertEqual(
                    dates,
                    sorted(dates, reverse=True)
                )

    def test_15_json_serialization(self):

        for summary in self.customers.values():

            serialized = json.dumps(
                summary,
                allow_nan=False
            )

            self.assertIsInstance(serialized, str)

    def test_16_customer_switching(self):

        for customer_id in [
            "CUST-004",
            "CUST-010",
            "CUST-001",
            "CUST-004"
        ]:

            summary = get_dashboard_summary(customer_id)

            self.assertTrue(summary["success"])
            self.assertFalse(summary["partial_failure"])

            self.assertEqual(
                summary["customer_id"],
                customer_id
            )

            self.assertEqual(
                summary["statistics"],
                self.customers[customer_id]["statistics"]
            )


# =====================================================
# 2. EDGE CASE AND FAILURE HANDLING TESTS
# =====================================================

class TestActivityEdgeCases(unittest.TestCase):

    def test_17_empty_statistics(self):

        statistics = calculate_dashboard_statistics({})

        self.assertEqual(statistics["cart_total"], 0)
        self.assertEqual(statistics["total_tickets"], 0)
        self.assertEqual(statistics["total_returns"], 0)

    def test_18_inactive_cart_excluded(self):

        data = {
            "cart": [
                {
                    "status": "Active",
                    "quantity": 2,
                    "total_price": 1000
                },
                {
                    "status": "Removed",
                    "quantity": 3,
                    "total_price": 2000
                }
            ]
        }

        statistics = calculate_dashboard_statistics(data)

        self.assertEqual(statistics["cart_records"], 1)
        self.assertEqual(statistics["cart_quantity"], 2)
        self.assertEqual(statistics["cart_total"], 1000)

    def test_19_ticket_status_calculation(self):

        data = {
            "tickets": [
                {"status": "Open"},
                {"status": "In Progress"},
                {"status": "Awaiting Customer"},
                {"status": "Resolved"},
                {"status": "Closed"}
            ]
        }

        statistics = calculate_dashboard_statistics(data)

        self.assertEqual(statistics["total_tickets"], 5)
        self.assertEqual(statistics["open_tickets"], 3)
        self.assertEqual(statistics["resolved_tickets"], 1)

    def test_20_approved_refund_calculation(self):

        data = {
            "returns": [
                {
                    "request_type": "Refund",
                    "status": "Approved",
                    "refund_amount": 1000
                },
                {
                    "request_type": "Refund",
                    "status": "Requested",
                    "refund_amount": 2000
                },
                {
                    "request_type": "Replacement",
                    "status": "Approved",
                    "refund_amount": 0
                },
                {
                    "request_type": "Refund",
                    "status": "Refunded",
                    "refund_amount": 500
                }
            ]
        }

        statistics = calculate_dashboard_statistics(data)

        self.assertEqual(statistics["total_returns"], 4)
        self.assertEqual(statistics["approved_refunds"], 1000)

    def test_21_missing_refund_amount(self):

        self.assertEqual(
            d.format_return_request_amount(
                {"request_type": "Refund"}
            ),
            "Unavailable"
        )

    def test_22_unknown_return_type(self):

        self.assertEqual(
            d.format_return_request_amount({}),
            "Not available"
        )

    def test_23_unknown_email_status(self):

        self.assertEqual(
            d.format_ticket_email_status(None),
            "Email notification status unavailable"
        )

    def test_24_approved_refund_disclaimer(self):

        message = d.get_return_status_message(
            "Approved",
            "Refund"
        )

        self.assertIn(
            "Payment completion is not yet confirmed",
            message
        )

    def test_25_approved_replacement_disclaimer(self):

        message = d.get_return_status_message(
            "Approved",
            "Replacement"
        )

        self.assertIn(
            "Delivery completion is not yet confirmed",
            message
        )

    def test_26_partial_failure_statistics(self):

        data = {
            "errors": {
                "cart": "API unavailable",
                "tickets": "API unavailable",
                "returns": "API unavailable"
            }
        }

        statistics = calculate_dashboard_statistics(data)

        self.assertIsNone(statistics["cart_total"])
        self.assertIsNone(statistics["cart_records"])
        self.assertIsNone(statistics["total_tickets"])
        self.assertIsNone(statistics["total_returns"])
        self.assertIsNone(statistics["approved_refunds"])

    def test_27_partial_api_failure(self):

        with patch(
            "frontend.dashboard_data.get_cart",
            return_value={
                "success": False,
                "message": "Simulated API failure"
            }
        ):

            summary = get_dashboard_summary("CUST-004")

        self.assertTrue(summary["success"])
        self.assertTrue(summary["partial_failure"])
        self.assertIn("cart", summary["errors"])

        self.assertIsNone(
            summary["statistics"]["cart_total"]
        )

    def test_28_invalid_customer(self):

        summary = get_dashboard_summary("INVALID")

        self.assertFalse(summary["success"])


# =====================================================
# 3. DASHBOARD UI INTEGRATION TESTS
# =====================================================

class TestDashboardUIIntegration(unittest.TestCase):

    def test_29_required_rendering_functions(self):

        functions = [
            "render_dashboard_cart_summary",
            "render_recent_cart_item",
            "render_dashboard_ticket_summary",
            "render_recent_ticket_card",
            "render_dashboard_return_summary",
            "render_recent_return_card",
            "render_dashboard_ai_assistant",
            "render_ai_banner",
            "render_info_card"
        ]

        for name in functions:

            with self.subTest(function=name):

                self.assertTrue(
                    callable(getattr(d, name, None))
                )

    def test_30_navigation_destinations(self):

        pages = [
            "Shopping Cart",
            "Product Catalogue",
            "Support Tickets",
            "Returns & Refunds",
            "AI Assistant"
        ]

        for page in pages:

            self.assertIn(page, NAVIGATION_ITEMS)

    def test_31_dashboard_section_integration(self):

        source = inspect.getsource(d.render_dashboard)

        sections = [
            "render_dashboard_cart_summary(summary)",
            "render_dashboard_ticket_summary(summary)",
            "render_dashboard_return_summary(summary)",
            "render_dashboard_ai_assistant()"
        ]

        for section in sections:

            self.assertIn(section, source)

    def test_32_dashboard_section_order(self):

        source = inspect.getsource(d.render_dashboard)

        sections = [
            "render_dashboard_recent_orders(summary)",
            "render_dashboard_order_analytics(summary)",
            "render_dashboard_cart_summary(summary)",
            "render_dashboard_ticket_summary(summary)",
            "render_dashboard_return_summary(summary)",
            "render_dashboard_ai_assistant()"
        ]

        positions = [
            source.index(section)
            for section in sections
        ]

        self.assertEqual(
            positions,
            sorted(positions)
        )

    def test_33_ai_assistant_navigation(self):

        source = inspect.getsource(
            d.render_dashboard_ai_assistant
        )

        self.assertIn("AI Assistant", source)
        self.assertIn("set_current_page", source)
        self.assertIn("render_ai_banner()", source)
        self.assertIn("render_info_card(", source)

    def test_34_ticket_navigation_callback(self):

        with patch.object(
            d,
            "set_current_page",
            return_value=True
        ) as navigation:

            with patch.object(
                d.st,
                "session_state",
                {}
            ):

                d.open_dashboard_ticket("TEST-TICKET")

                navigation.assert_called_once_with(
                    "Support Tickets"
                )

                self.assertEqual(
                    d.st.session_state["selected_ticket_id"],
                    "TEST-TICKET"
                )

    def test_35_return_navigation_callback(self):

        with patch.object(
            d,
            "set_current_page",
            return_value=True
        ) as navigation:

            with patch.object(
                d.st,
                "session_state",
                {}
            ):

                d.open_dashboard_return("TEST-RETURN")

                navigation.assert_called_once_with(
                    "Returns & Refunds"
                )

                self.assertEqual(
                    d.st.session_state["selected_return_id"],
                    "TEST-RETURN"
                )


# =====================================================
# 4. RUN AUTOMATED TESTS
# =====================================================

if __name__ == "__main__":

    print("=" * 65)
    print("SHOPSPHERE - DASHBOARD ACTIVITY INTEGRATION TESTS")
    print("=" * 65)

    unittest.main(verbosity=2)
