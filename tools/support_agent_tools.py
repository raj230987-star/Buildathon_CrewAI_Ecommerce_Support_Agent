
import json
from crewai.tools import tool

from tools.faq_tools import faq_rag_search

from tools.ticket_tools import (
    create_support_ticket,
    get_customer_tickets
)

from tools.gmail_tools import gmail_escalate

from tools.return_tools import (
    create_return_request,
    get_customer_returns
)


def create_support_agent_tools(customer_id: str):
    """Create customer-specific CrewAI Support Agent tools."""

    customer_id = customer_id.strip().upper()

    @tool("FAQ Knowledge Search")
    def faq_search(query: str) -> str:
        """Search the ShopSphere FAQ knowledge base for
        shipping, delivery, payment, cancellation,
        warranty, return and refund policies."""

        result = faq_rag_search(
            query=query,
            k=3
        )

        return json.dumps(
            result,
            ensure_ascii=False,
            default=str
        )

    @tool("Create Support Ticket")
    def create_ticket(
        category: str,
        subject: str,
        description: str,
        order_id: str = "",
        priority: str = "Medium"
    ) -> str:
        """Create a support ticket for the current customer.
        Only use when the customer explicitly requests
        complaint registration or support escalation.

        Valid categories: Damaged Product, Delivery Delay,
        Missing Product, Wrong Product, Payment Issue,
        Refund Issue, Warranty Issue, Order Cancellation,
        Account Issue, General Enquiry.

        Valid priorities: Low, Medium, High, Urgent.
        """

        result = create_support_ticket(
            customer_id=customer_id,
            category=category,
            subject=subject,
            description=description,
            order_id=order_id,
            priority=priority
        )

        return json.dumps(
            result,
            ensure_ascii=False,
            default=str
        )

    @tool("View Support Tickets")
    def view_tickets() -> str:
        """Retrieve the current customer's support tickets,
        ticket references, complaint details and statuses."""

        result = get_customer_tickets(
            customer_id=customer_id
        )

        return json.dumps(
            result,
            ensure_ascii=False,
            default=str
        )

    @tool("Gmail Support Escalation")
    def escalate_ticket(ticket_id: str) -> str:
        """Process support escalation and customer
        acknowledgement for an existing support ticket.

        Only use when escalation is explicitly requested.
        Dry-run mode prepares emails without sending them.
        Never claim an email was sent unless confirmed
        by the tool result.
        """

        result = gmail_escalate(
            customer_id=customer_id,
            ticket_id=ticket_id
        )

        return json.dumps(
            result,
            ensure_ascii=False,
            default=str
        )

    @tool("Create Return Request")
    def request_return(
        order_id: str,
        quantity: int,
        reason: str,
        request_type: str = "Refund"
    ) -> str:
        """Create a return request for the current customer.

        Request type must be Refund or Replacement.
        Only use when the customer explicitly requests
        a return, refund or replacement.

        This creates a request for administrator review.
        It does not issue an actual refund or replacement.
        """

        result = create_return_request(
            customer_id=customer_id,
            order_id=order_id,
            quantity=quantity,
            reason=reason,
            request_type=request_type
        )

        return json.dumps(
            result,
            ensure_ascii=False,
            default=str
        )

    @tool("View Return Requests")
    def view_returns() -> str:
        """Retrieve the current customer's return,
        refund and replacement request statuses."""

        result = get_customer_returns(
            customer_id=customer_id
        )

        return json.dumps(
            result,
            ensure_ascii=False,
            default=str
        )

    return [
        faq_search,
        create_ticket,
        view_tickets,
        escalate_ticket,
        request_return,
        view_returns
    ]

