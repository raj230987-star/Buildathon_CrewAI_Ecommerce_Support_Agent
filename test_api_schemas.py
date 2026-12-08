
import unittest

from pydantic import ValidationError

from app.schemas import (
    ChatRequest,
    ChatResponse,
    CartAddRequest,
    FAQSearchRequest,
    TicketCreateRequest,
    EscalationRequest,
    ReturnCreateRequest,
    HealthResponse,
    TranscriptionResponse
)


class TestAPISchemas(unittest.TestCase):

    def test_01_valid_chat_request(self):
        request = ChatRequest(
            customer_id="CUST-004",
            customer_query="Track my order ORD-1004."
        )
        self.assertEqual(request.customer_id, "CUST-004")

    def test_02_customer_id_normalization(self):
        request = ChatRequest(
            customer_id=" cust-004 ",
            customer_query="Show my orders."
        )
        self.assertEqual(request.customer_id, "CUST-004")

    def test_03_invalid_customer_id(self):
        with self.assertRaises(ValidationError):
            ChatRequest(
                customer_id="ABC-004",
                customer_query="Show my orders."
            )

    def test_04_empty_chat_query(self):
        with self.assertRaises(ValidationError):
            ChatRequest(
                customer_id="CUST-004",
                customer_query="   "
            )

    def test_05_valid_cart_request(self):
        request = CartAddRequest(
            customer_id="CUST-004",
            product_id="prod-005",
            quantity=2
        )
        self.assertEqual(request.product_id, "PROD-005")
        self.assertEqual(request.quantity, 2)

    def test_06_zero_quantity(self):
        with self.assertRaises(ValidationError):
            CartAddRequest(
                customer_id="CUST-004",
                product_id="PROD-005",
                quantity=0
            )

    def test_07_negative_quantity(self):
        with self.assertRaises(ValidationError):
            CartAddRequest(
                customer_id="CUST-004",
                product_id="PROD-005",
                quantity=-2
            )

    def test_08_decimal_quantity(self):
        with self.assertRaises(ValidationError):
            CartAddRequest(
                customer_id="CUST-004",
                product_id="PROD-005",
                quantity=2.5
            )

    def test_09_excessive_quantity(self):
        with self.assertRaises(ValidationError):
            CartAddRequest(
                customer_id="CUST-004",
                product_id="PROD-005",
                quantity=101
            )

    def test_10_customer_price_injection(self):
        with self.assertRaises(ValidationError):
            CartAddRequest(
                customer_id="CUST-004",
                product_id="PROD-005",
                quantity=2,
                unit_price=1
            )

    def test_11_valid_faq_request(self):
        request = FAQSearchRequest(
            query="What is your return policy?",
            k=3
        )
        self.assertEqual(request.k, 3)

    def test_12_invalid_faq_limit(self):
        with self.assertRaises(ValidationError):
            FAQSearchRequest(
                query="Explain your return policy.",
                k=10
            )

    def test_13_valid_support_ticket(self):
        request = TicketCreateRequest(
            customer_id="CUST-004",
            category="Delivery Delay",
            subject="Delivery update required",
            description="Please check my delivery status.",
            order_id="ord-1004",
            priority="High"
        )
        self.assertEqual(request.order_id, "ORD-1004")
        self.assertEqual(request.priority, "High")

    def test_14_invalid_ticket_priority(self):
        with self.assertRaises(ValidationError):
            TicketCreateRequest(
                customer_id="CUST-004",
                category="Delivery Delay",
                subject="Delivery update required",
                description="Please check my delivery status.",
                priority="Critical"
            )

    def test_15_invalid_ticket_category(self):
        with self.assertRaises(ValidationError):
            TicketCreateRequest(
                customer_id="CUST-004",
                category="Unknown Category",
                subject="Support required",
                description="Please assist me."
            )

    def test_16_valid_escalation_request(self):
        request = EscalationRequest(
            customer_id="CUST-002",
            ticket_id="tkt-aa1110c38f1b"
        )
        self.assertEqual(
            request.ticket_id,
            "TKT-AA1110C38F1B"
        )

    def test_17_invalid_ticket_id(self):
        with self.assertRaises(ValidationError):
            EscalationRequest(
                customer_id="CUST-004",
                ticket_id="TKT-123"
            )

    def test_18_valid_return_request(self):
        request = ReturnCreateRequest(
            customer_id="CUST-004",
            order_id="ORD-1014",
            quantity=1,
            reason="Product received damaged.",
            request_type="Refund"
        )
        self.assertEqual(request.request_type, "Refund")

    def test_19_invalid_return_type(self):
        with self.assertRaises(ValidationError):
            ReturnCreateRequest(
                customer_id="CUST-004",
                order_id="ORD-1014",
                quantity=1,
                reason="Product received damaged.",
                request_type="Exchange"
            )

    def test_20_empty_return_reason(self):
        with self.assertRaises(ValidationError):
            ReturnCreateRequest(
                customer_id="CUST-004",
                order_id="ORD-1014",
                quantity=1,
                reason="   "
            )

    def test_21_valid_chat_response(self):
        response = ChatResponse(
            success=True,
            customer_id="CUST-004",
            customer_query="Track my order.",
            route="ORDER",
            agents_used=[
                "Managing Agent",
                "Order Agent",
                "Reply Editor Agent"
            ],
            partial_failure=False,
            response="Your order is In Transit."
        )
        self.assertTrue(response.success)
        self.assertEqual(response.route, "ORDER")
        self.assertEqual(len(response.agents_used), 3)

    def test_22_invalid_response_route(self):
        with self.assertRaises(ValidationError):
            ChatResponse(
                success=True,
                customer_id="CUST-004",
                customer_query="Track my order.",
                route="UNKNOWN",
                response="Invalid route."
            )

    def test_23_health_response(self):
        response = HealthResponse(
            status="healthy",
            app_name="Ecommerce Support Agent",
            version="1.0.0",
            email_mode="dry_run"
        )
        self.assertEqual(response.status, "healthy")
        self.assertEqual(response.email_mode, "dry_run")

    def test_24_transcription_response(self):
        response = TranscriptionResponse(
            success=True,
            text="Track my order ORD-1004.",
            message="Transcription successful."
        )
        self.assertTrue(response.success)
        self.assertEqual(
            response.text,
            "Track my order ORD-1004."
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
