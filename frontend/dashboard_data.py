
from collections import Counter
from decimal import Decimal, InvalidOperation

from frontend.api_client import (
    is_valid_customer_id,
    get_orders,
    get_cart,
    get_tickets,
    get_returns
)


# =====================================================
# 1. SAFE NUMERIC CONVERSION
# =====================================================

def safe_number(value):

    try:

        number = Decimal(str(value))

        if not number.is_finite():

            return Decimal("0")

        return number

    except (InvalidOperation, TypeError, ValueError):

        return Decimal("0")


# =====================================================
# 2. COUNT RECORD STATUSES
# =====================================================

def count_statuses(records, status_field):

    return dict(
        Counter(
            str(
                record.get(status_field) or "Unknown"
            ).strip()
            for record in records
        )
    )


# =====================================================
# 3. GET RECENT RECORDS
# =====================================================

def get_recent_records(records, date_field, limit=5):

    return sorted(
        records,
        key=lambda record: str(
            record.get(date_field) or ""
        ),
        reverse=True
    )[:limit]


# =====================================================
# 4. LOAD CUSTOMER DASHBOARD DATA
# =====================================================

def load_dashboard_data(customer_id):

    customer_id = str(
        customer_id or ""
    ).strip().upper()

    # Validate customer ID.

    if not is_valid_customer_id(customer_id):

        return {
            "success": False,
            "message": "Invalid customer ID.",
            "errors": {}
        }

    # Define API functions.

    api_functions = {
        "orders": get_orders,
        "cart": get_cart,
        "tickets": get_tickets,
        "returns": get_returns
    }

    # Define expected response fields.

    record_fields = {
        "orders": "orders",
        "cart": "items",
        "tickets": "tickets",
        "returns": "returns"
    }

    datasets = {
        name: []
        for name in api_functions
    }

    errors = {}

    # Retrieve each dataset independently.

    for name, fetch_function in api_functions.items():

        try:

            response = fetch_function(customer_id)

            # Validate response structure.

            if not isinstance(response, dict):

                raise ValueError(
                    "Invalid API response structure."
                )

            # Handle unsuccessful responses.

            if response.get("success") is not True:

                errors[name] = str(
                    response.get("message")
                    or "Data retrieval failed."
                )

                continue

            # Verify response customer identity.

            if "customer_id" in response:

                if response["customer_id"] != customer_id:

                    raise ValueError(
                        "Response customer mismatch."
                    )

            # Cart response must identify the customer.

            if name == "cart":

                if response.get("customer_id") != customer_id:

                    raise ValueError(
                        "Cart customer mismatch."
                    )

            # Required record field must exist.

            record_field = record_fields[name]

            if record_field not in response:

                raise ValueError(
                    "Required record field missing."
                )

            records = response[record_field]

            # Validate record collection.

            if not isinstance(records, list):

                raise ValueError(
                    "Unexpected record collection."
                )

            # Validate individual records.

            for record in records:

                if not isinstance(record, dict):

                    raise ValueError(
                        "Invalid individual record."
                    )

                if name == "cart":

                    if (
                        "customer_id" in record
                        and record["customer_id"] != customer_id
                    ):

                        raise ValueError(
                            "Cart item customer mismatch."
                        )

                else:

                    if record.get("customer_id") != customer_id:

                        raise ValueError(
                            "Customer record mismatch."
                        )

            # Accept validated records.

            datasets[name] = records

        except Exception:

            errors[name] = (
                "Unable to retrieve valid customer data."
            )

            datasets[name] = []

    # Determine overall data availability.

    successful_sections = (
        len(api_functions) - len(errors)
    )

    success = successful_sections > 0

    partial_failure = (
        0 < successful_sections < len(api_functions)
    )

    if not success:

        message = (
            "All dashboard data services are unavailable. "
            "Please refresh and try again."
        )

    elif partial_failure:

        message = (
            "Some dashboard information is "
            "temporarily unavailable."
        )

    else:

        message = (
            "All customer data retrieved successfully."
        )

    return {
        "success": success,
        "customer_id": customer_id,
        "partial_failure": partial_failure,
        "message": message,
        "errors": errors,
        **datasets
    }


# =====================================================
# 5. CALCULATE DASHBOARD STATISTICS
# =====================================================

def calculate_dashboard_statistics(data):

    orders = data.get("orders", [])

    cart = data.get("cart", [])

    tickets = data.get("tickets", [])

    returns = data.get("returns", [])

    errors = data.get("errors", {})

    # Calculate status distributions.

    order_statuses = count_statuses(
        orders,
        "order_status"
    )

    ticket_statuses = count_statuses(
        tickets,
        "status"
    )

    return_statuses = count_statuses(
        returns,
        "status"
    )

    # Include only active shopping cart items.

    active_cart = [
        item
        for item in cart
        if item.get("status") == "Active"
    ]

    cart_quantity = sum(
        int(safe_number(item.get("quantity")))
        for item in active_cart
    )

    cart_total = sum(
        (
            safe_number(item.get("total_price"))
            for item in active_cart
        ),
        Decimal("0")
    )

    # Calculate active orders.

    active_order_statuses = {
        "Processing",
        "Shipped",
        "In Transit",
        "Out for Delivery"
    }

    active_orders = sum(
        1
        for order in orders
        if order.get("order_status") in active_order_statuses
    )

    # Calculate unresolved support tickets.

    open_tickets = sum(
        1
        for ticket in tickets
        if ticket.get("status") not in {
            "Resolved",
            "Closed"
        }
    )

    # Calculate currently approved refund amounts.

    approved_refunds = sum(
        (
            safe_number(item.get("refund_amount"))
            for item in returns
            if (
                item.get("request_type") == "Refund"
                and item.get("status") == "Approved"
            )
        ),
        Decimal("0")
    )

    # Unavailable data is represented by None,
    # rather than incorrectly displaying zero.

    return {

        "total_orders": (
            len(orders)
            if "orders" not in errors
            else None
        ),

        "active_orders": (
            active_orders
            if "orders" not in errors
            else None
        ),

        "delivered_orders": (
            order_statuses.get("Delivered", 0)
            if "orders" not in errors
            else None
        ),

        "cart_records": (
            len(active_cart)
            if "cart" not in errors
            else None
        ),

        "cart_quantity": (
            cart_quantity
            if "cart" not in errors
            else None
        ),

        "cart_total": (
            float(cart_total)
            if "cart" not in errors
            else None
        ),

        "total_tickets": (
            len(tickets)
            if "tickets" not in errors
            else None
        ),

        "open_tickets": (
            open_tickets
            if "tickets" not in errors
            else None
        ),

        "resolved_tickets": (
            ticket_statuses.get("Resolved", 0)
            if "tickets" not in errors
            else None
        ),

        "total_returns": (
            len(returns)
            if "returns" not in errors
            else None
        ),

        "approved_refunds": (
            float(approved_refunds)
            if "returns" not in errors
            else None
        ),

        "order_statuses": order_statuses,

        "ticket_statuses": ticket_statuses,

        "return_statuses": return_statuses
    }


# =====================================================
# 6. GET COMPLETE DASHBOARD SUMMARY
# =====================================================

def get_dashboard_summary(customer_id):

    data = load_dashboard_data(customer_id)

    # Handle complete API failure or invalid customer.

    if not data.get("success"):

        return {
            "success": False,
            "message": data.get(
                "message",
                "Dashboard data is unavailable."
            ),
            "errors": data.get("errors", {})
        }

    # Filter active cart records BEFORE applying
    # the five-record preview limit.

    active_cart_items = [
        item
        for item in data.get("cart", [])
        if item.get("status") == "Active"
    ]

    # Return complete customer dashboard summary.

    return {

        "success": True,

        "customer_id": data["customer_id"],

        "partial_failure": data["partial_failure"],

        "errors": data["errors"],

        "statistics": calculate_dashboard_statistics(
            data
        ),

        "recent_orders": get_recent_records(
            data["orders"],
            "order_date",
            limit=5
        ),

        "recent_cart_items": get_recent_records(
            active_cart_items,
            "added_at",
            limit=5
        ),

        "recent_tickets": get_recent_records(
            data["tickets"],
            "created_at",
            limit=3
        ),

        "recent_returns": get_recent_records(
            data["returns"],
            "created_at",
            limit=3
        )
    }
