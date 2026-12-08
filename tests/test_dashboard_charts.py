
# =====================================================
# SHOPSPHERE - DASHBOARD CHART INTEGRATION TESTS
# =====================================================

import sys
import unittest
from pathlib import Path


# Add project root to Python import path.

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:

    sys.path.insert(
        0,
        str(PROJECT_ROOT)
    )


from frontend.config import (
    CUSTOMER_IDS,
    ORDER_STATUS_COLORS,
    THEME_COLORS
)

from frontend.dashboard_data import (
    get_dashboard_summary
)

from frontend.views.dashboard import (
    create_order_status_chart,
    create_order_value_chart
)


# =====================================================
# 1. LIVE CUSTOMER CHART INTEGRATION TESTS
# =====================================================

class TestDashboardCharts(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.summaries = {}

        for customer_id in CUSTOMER_IDS:

            cls.summaries[customer_id] = (
                get_dashboard_summary(customer_id)
            )

    # -------------------------------------------------
    # Test 01 - Customer data retrieval
    # -------------------------------------------------

    def test_01_customer_data_retrieval(self):

        for customer_id, summary in (
            self.summaries.items()
        ):

            with self.subTest(
                customer_id=customer_id
            ):

                self.assertTrue(
                    summary.get("success")
                )

                self.assertFalse(
                    summary.get("partial_failure")
                )

                self.assertEqual(
                    summary.get("customer_id"),
                    customer_id
                )

    # -------------------------------------------------
    # Test 02 - Customer order isolation
    # -------------------------------------------------

    def test_02_customer_order_isolation(self):

        for customer_id, summary in (
            self.summaries.items()
        ):

            with self.subTest(
                customer_id=customer_id
            ):

                for order in summary["recent_orders"]:

                    self.assertEqual(
                        order.get("customer_id"),
                        customer_id
                    )

    # -------------------------------------------------
    # Test 03 - Doughnut chart counts
    # -------------------------------------------------

    def test_03_doughnut_chart_counts(self):

        for customer_id, summary in (
            self.summaries.items()
        ):

            with self.subTest(
                customer_id=customer_id
            ):

                statistics = summary["statistics"]

                statuses = statistics[
                    "order_statuses"
                ]

                figure = create_order_status_chart(
                    statuses
                )

                if statistics["total_orders"] == 0:

                    self.assertIsNone(figure)

                    continue

                self.assertIsNotNone(figure)

                self.assertEqual(
                    figure.data[0].type,
                    "pie"
                )

                self.assertEqual(
                    sum(figure.data[0].values),
                    statistics["total_orders"]
                )

                self.assertEqual(
                    figure.data[0].hole,
                    0.70
                )

    # -------------------------------------------------
    # Test 04 - Doughnut status labels
    # -------------------------------------------------

    def test_04_doughnut_status_labels(self):

        for customer_id, summary in (
            self.summaries.items()
        ):

            with self.subTest(
                customer_id=customer_id
            ):

                statuses = summary["statistics"][
                    "order_statuses"
                ]

                figure = create_order_status_chart(
                    statuses
                )

                if not statuses:

                    self.assertIsNone(figure)

                    continue

                actual = dict(
                    zip(
                        figure.data[0].labels,
                        figure.data[0].values
                    )
                )

                expected = {
                    status: count
                    for status, count in statuses.items()
                    if count > 0
                }

                self.assertEqual(
                    actual,
                    expected
                )

    # -------------------------------------------------
    # Test 05 - Bar chart order IDs
    # -------------------------------------------------

    def test_05_bar_chart_order_ids(self):

        for customer_id, summary in (
            self.summaries.items()
        ):

            with self.subTest(
                customer_id=customer_id
            ):

                orders = summary["recent_orders"]

                figure = create_order_value_chart(
                    orders
                )

                if not orders:

                    self.assertIsNone(figure)

                    continue

                expected_ids = {
                    order["order_id"]
                    for order in orders
                }

                self.assertEqual(
                    set(figure.data[0].x),
                    expected_ids
                )

                self.assertLessEqual(
                    len(figure.data[0].x),
                    5
                )

    # -------------------------------------------------
    # Test 06 - Bar chart monetary values
    # -------------------------------------------------

    def test_06_bar_chart_values(self):

        for customer_id, summary in (
            self.summaries.items()
        ):

            with self.subTest(
                customer_id=customer_id
            ):

                orders = summary["recent_orders"]

                figure = create_order_value_chart(
                    orders
                )

                if not orders:

                    self.assertIsNone(figure)

                    continue

                expected = {
                    order["order_id"]: float(
                        order["total_amount"]
                    )
                    for order in orders
                }

                actual = dict(
                    zip(
                        figure.data[0].x,
                        figure.data[0].y
                    )
                )

                self.assertEqual(
                    actual,
                    expected
                )

                self.assertAlmostEqual(
                    sum(figure.data[0].y),
                    sum(expected.values()),
                    places=2
                )

    # -------------------------------------------------
    # Test 07 - Doughnut chart colours
    # -------------------------------------------------

    def test_07_doughnut_chart_colors(self):

        for customer_id, summary in (
            self.summaries.items()
        ):

            with self.subTest(
                customer_id=customer_id
            ):

                statuses = summary["statistics"][
                    "order_statuses"
                ]

                figure = create_order_status_chart(
                    statuses
                )

                if figure is None:

                    continue

                expected = [
                    ORDER_STATUS_COLORS.get(
                        status,
                        THEME_COLORS["muted_text"]
                    )
                    for status in figure.data[0].labels
                ]

                self.assertEqual(
                    list(
                        figure.data[0].marker.colors
                    ),
                    expected
                )

    # -------------------------------------------------
    # Test 08 - Bar chart colours
    # -------------------------------------------------

    def test_08_bar_chart_colors(self):

        for customer_id, summary in (
            self.summaries.items()
        ):

            with self.subTest(
                customer_id=customer_id
            ):

                orders = summary["recent_orders"]

                figure = create_order_value_chart(
                    orders
                )

                if figure is None:

                    continue

                order_status_map = {
                    order["order_id"]:
                    order["order_status"]
                    for order in orders
                }

                expected = [
                    ORDER_STATUS_COLORS.get(
                        order_status_map[order_id],
                        THEME_COLORS["primary"]
                    )
                    for order_id in figure.data[0].x
                ]

                self.assertEqual(
                    list(
                        figure.data[0].marker.color
                    ),
                    expected
                )

    # -------------------------------------------------
    # Test 09 - JSON serialization
    # -------------------------------------------------

    def test_09_json_serialization(self):

        for customer_id, summary in (
            self.summaries.items()
        ):

            with self.subTest(
                customer_id=customer_id
            ):

                figures = [
                    create_order_status_chart(
                        summary["statistics"][
                            "order_statuses"
                        ]
                    ),

                    create_order_value_chart(
                        summary["recent_orders"]
                    )
                ]

                for figure in figures:

                    if figure is not None:

                        self.assertTrue(
                            figure.to_json()
                        )

    # -------------------------------------------------
    # Test 10 - Customer switching
    # -------------------------------------------------

    def test_10_customer_switching(self):

        first = get_dashboard_summary(
            "CUST-004"
        )

        second = get_dashboard_summary(
            "CUST-001"
        )

        third = get_dashboard_summary(
            "CUST-010"
        )

        fourth = get_dashboard_summary(
            "CUST-004"
        )

        for summary in [
            first,
            second,
            third,
            fourth
        ]:

            self.assertTrue(
                summary.get("success")
            )

            self.assertFalse(
                summary.get("partial_failure")
            )

        first_chart = create_order_value_chart(
            first["recent_orders"]
        )

        second_chart = create_order_value_chart(
            second["recent_orders"]
        )

        third_chart = create_order_value_chart(
            third["recent_orders"]
        )

        fourth_chart = create_order_value_chart(
            fourth["recent_orders"]
        )

        self.assertEqual(
            set(first_chart.data[0].x),
            {"ORD-1004", "ORD-1014"}
        )

        self.assertEqual(
            set(second_chart.data[0].x),
            {"ORD-1001", "ORD-1011"}
        )

        self.assertEqual(
            set(third_chart.data[0].x),
            {"ORD-1010"}
        )

        self.assertEqual(
            list(first_chart.data[0].x),
            list(fourth_chart.data[0].x)
        )

        self.assertEqual(
            list(first_chart.data[0].y),
            list(fourth_chart.data[0].y)
        )


# =====================================================
# 2. CHART EDGE CASE TESTS
# =====================================================

class TestChartEdgeCases(unittest.TestCase):

    def test_11_empty_status_chart(self):

        self.assertIsNone(
            create_order_status_chart({})
        )

    def test_12_empty_value_chart(self):

        self.assertIsNone(
            create_order_value_chart([])
        )

    def test_13_zero_status_count(self):

        self.assertIsNone(
            create_order_status_chart(
                {"Delivered": 0}
            )
        )

    def test_14_negative_status_count(self):

        self.assertIsNone(
            create_order_status_chart(
                {"Delivered": -1}
            )
        )

    def test_15_unknown_status_color(self):

        figure = create_order_status_chart(
            {"Unknown": 1}
        )

        self.assertEqual(
            figure.data[0].marker.colors[0],
            THEME_COLORS["muted_text"]
        )

    def test_16_invalid_order_amounts(self):

        invalid_amounts = [
            None,
            "",
            "invalid",
            -100,
            float("nan"),
            float("inf"),
            float("-inf")
        ]

        for amount in invalid_amounts:

            with self.subTest(amount=amount):

                self.assertIsNone(
                    create_order_value_chart([
                        {"total_amount": amount}
                    ])
                )

    def test_17_zero_order_amount(self):

        figure = create_order_value_chart([
            {
                "order_id": "TEST-001",
                "total_amount": 0
            }
        ])

        self.assertIsNotNone(figure)

        self.assertEqual(
            list(figure.data[0].y),
            [0.0]
        )

    def test_18_mixed_valid_invalid_amounts(self):

        figure = create_order_value_chart([
            {
                "order_id": "TEST-001",
                "total_amount": "invalid"
            },
            {
                "order_id": "TEST-002",
                "total_amount": 1500
            }
        ])

        self.assertEqual(
            list(figure.data[0].x),
            ["TEST-002"]
        )

        self.assertEqual(
            list(figure.data[0].y),
            [1500.0]
        )

    def test_19_chronological_order(self):

        figure = create_order_value_chart([
            {
                "order_id": "TEST-002",
                "order_date": "2026-12-02",
                "total_amount": 200
            },
            {
                "order_id": "TEST-001",
                "order_date": "2026-12-01",
                "total_amount": 100
            }
        ])

        self.assertEqual(
            list(figure.data[0].x),
            ["TEST-001", "TEST-002"]
        )

    def test_20_single_status_chart(self):

        figure = create_order_status_chart(
            {"Delivered": 1}
        )

        self.assertEqual(
            list(figure.data[0].labels),
            ["Delivered"]
        )

        self.assertEqual(
            list(figure.data[0].values),
            [1]
        )


# =====================================================
# 3. RUN ALL TESTS
# =====================================================

if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )
