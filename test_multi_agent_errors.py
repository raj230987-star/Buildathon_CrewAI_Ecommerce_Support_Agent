
import unittest
from unittest.mock import patch

from agents.managing_agent import RoutingDecision
from agents.multi_agent_system import run_multi_agent_system


MODULE = "agents.multi_agent_system"
CUSTOMER_ID = "CUST-004"


def order_decision():
    return RoutingDecision(
        route="ORDER",
        reason="Order tracking request",
        order_query="Track my order ORD-1004."
    )


def support_decision():
    return RoutingDecision(
        route="SUPPORT",
        reason="Return policy request",
        support_query="Explain your return policy."
    )


def both_decision():
    return RoutingDecision(
        route="BOTH",
        reason="Order tracking and return policy",
        order_query="Track my order ORD-1004.",
        support_query="Explain your return policy."
    )


class TestMultiAgentErrors(unittest.TestCase):

    def setUp(self):
        # Mock customer validation to isolate agent testing.
        self.customer_mock = patch(
            f"{MODULE}.validate_customer",
            return_value={
                "success": True,
                "customer_id": CUSTOMER_ID,
                "customer_name": "Meena Ravi"
            }
        )
        self.customer_mock.start()
        self.addCleanup(self.customer_mock.stop)

    # Test 1: Managing Agent failure
    def test_01_managing_agent_failure(self):

        with patch(
            f"{MODULE}.classify_customer_query",
            side_effect=ConnectionError("Simulated connection failure")
        ), patch(
            f"{MODULE}.run_order_agent"
        ) as order, patch(
            f"{MODULE}.run_support_agent"
        ) as support, patch(
            f"{MODULE}.run_reply_editor"
        ) as editor:

            result = run_multi_agent_system(
                CUSTOMER_ID,
                "Track my order ORD-1004."
            )

            self.assertFalse(result["success"])
            self.assertIn("Managing Agent", result["agents_used"])
            self.assertIn("safely process", result["response"])
            order.assert_not_called()
            support.assert_not_called()
            editor.assert_not_called()

    # Test 2: Order Agent failure
    def test_02_order_agent_failure(self):

        with patch(
            f"{MODULE}.classify_customer_query",
            return_value=order_decision()
        ), patch(
            f"{MODULE}.run_order_agent",
            side_effect=TimeoutError("Simulated order timeout")
        ), patch(
            f"{MODULE}.run_support_agent"
        ) as support, patch(
            f"{MODULE}.run_reply_editor"
        ) as editor:

            result = run_multi_agent_system(
                CUSTOMER_ID,
                "Track my order ORD-1004."
            )

            self.assertFalse(result["success"])
            self.assertEqual(result["route"], "ORDER")
            self.assertIn("Order Agent", result["agents_used"])
            self.assertIn("could not retrieve", result["response"])
            support.assert_not_called()
            editor.assert_not_called()

    # Test 3: Support Agent failure
    def test_03_support_agent_failure(self):

        with patch(
            f"{MODULE}.classify_customer_query",
            return_value=support_decision()
        ), patch(
            f"{MODULE}.run_support_agent",
            side_effect=ConnectionError("Simulated support failure")
        ), patch(
            f"{MODULE}.run_order_agent"
        ) as order, patch(
            f"{MODULE}.run_reply_editor"
        ) as editor:

            result = run_multi_agent_system(
                CUSTOMER_ID,
                "Explain your return policy."
            )

            self.assertFalse(result["success"])
            self.assertEqual(result["route"], "SUPPORT")
            self.assertIn("Support Agent", result["agents_used"])
            self.assertIn("could not retrieve", result["response"])
            order.assert_not_called()
            editor.assert_not_called()

    # Test 4: Partial specialist failure
    def test_04_partial_specialist_failure(self):

        order_response = (
            "Order ORD-1004 is In Transit. "
            "Expected delivery: 2026-12-08."
        )

        query = (
            "Track my order ORD-1004 "
            "and explain your return policy."
        )

        with patch(
            f"{MODULE}.classify_customer_query",
            return_value=both_decision()
        ), patch(
            f"{MODULE}.run_order_agent",
            return_value=order_response
        ), patch(
            f"{MODULE}.run_support_agent",
            side_effect=TimeoutError("Simulated support timeout")
        ), patch(
            f"{MODULE}.run_reply_editor",
            return_value=order_response
        ) as editor:

            result = run_multi_agent_system(
                CUSTOMER_ID,
                query
            )

            self.assertFalse(result["success"])
            self.assertTrue(result["partial_failure"])
            self.assertEqual(result["route"], "BOTH")
            self.assertIn("ORD-1004", result["response"])
            self.assertIn("In Transit", result["response"])
            self.assertIn(
                "Some requested information could not be retrieved",
                result["response"]
            )

            editor.assert_called_once_with(
                customer_query=query,
                order_response=order_response,
                support_response=""
            )

    # Test 5: Both specialist agents fail
    def test_05_both_specialists_fail(self):

        with patch(
            f"{MODULE}.classify_customer_query",
            return_value=both_decision()
        ), patch(
            f"{MODULE}.run_order_agent",
            side_effect=ConnectionError("Simulated order failure")
        ), patch(
            f"{MODULE}.run_support_agent",
            side_effect=TimeoutError("Simulated support failure")
        ), patch(
            f"{MODULE}.run_reply_editor"
        ) as editor:

            result = run_multi_agent_system(
                CUSTOMER_ID,
                "Track my order ORD-1004 and explain your return policy."
            )

            self.assertFalse(result["success"])
            self.assertEqual(result["route"], "BOTH")
            self.assertIn("Order Agent", result["agents_used"])
            self.assertIn("Support Agent", result["agents_used"])
            self.assertIn("could not retrieve", result["response"])
            editor.assert_not_called()

    # Test 6: Reply Editor failure
    def test_06_reply_editor_failure(self):

        with patch(
            f"{MODULE}.classify_customer_query",
            return_value=order_decision()
        ), patch(
            f"{MODULE}.run_order_agent",
            return_value="Order ORD-1004 is In Transit."
        ), patch(
            f"{MODULE}.run_support_agent"
        ) as support, patch(
            f"{MODULE}.run_reply_editor",
            side_effect=RuntimeError("Simulated editor failure")
        ):

            result = run_multi_agent_system(
                CUSTOMER_ID,
                "Track my order ORD-1004."
            )

            self.assertFalse(result["success"])
            self.assertIn(
                "Reply Editor Agent",
                result["agents_used"]
            )
            self.assertIn(
                "could not prepare the final response",
                result["response"]
            )
            support.assert_not_called()

    # Test 7: Empty specialist response
    def test_07_empty_specialist_response(self):

        with patch(
            f"{MODULE}.classify_customer_query",
            return_value=order_decision()
        ), patch(
            f"{MODULE}.run_order_agent",
            return_value=""
        ), patch(
            f"{MODULE}.run_support_agent"
        ) as support, patch(
            f"{MODULE}.run_reply_editor"
        ) as editor:

            result = run_multi_agent_system(
                CUSTOMER_ID,
                "Track my order ORD-1004."
            )

            self.assertFalse(result["success"])
            self.assertIn("could not retrieve", result["response"])
            support.assert_not_called()
            editor.assert_not_called()

    # Test 8: Empty customer query
    def test_08_empty_customer_query(self):

        with patch(
            f"{MODULE}.classify_customer_query"
        ) as managing, patch(
            f"{MODULE}.run_order_agent"
        ) as order, patch(
            f"{MODULE}.run_support_agent"
        ) as support, patch(
            f"{MODULE}.run_reply_editor"
        ) as editor:

            result = run_multi_agent_system(
                CUSTOMER_ID,
                "   "
            )

            self.assertFalse(result["success"])
            self.assertEqual(result["agents_used"], [])
            self.assertEqual(result["route"], "")
            self.assertEqual(
                result["response"],
                "Please enter your question."
            )

            managing.assert_not_called()
            order.assert_not_called()
            support.assert_not_called()
            editor.assert_not_called()


if __name__ == "__main__":

    print("=" * 65)
    print("SHOPSPHERE - MULTI-AGENT ERROR HANDLING TESTS")
    print("=" * 65)

    unittest.main(verbosity=2)
