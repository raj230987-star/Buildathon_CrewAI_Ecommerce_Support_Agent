
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

ORDER_FILE = DATA_DIR / "orders.xlsx"
CUSTOMER_FILE = DATA_DIR / "customers.xlsx"


def order_query_fetch(customer_id: str, order_id: str = "") -> dict:
    """
    Retrieve customer orders or a specific order.
    """

    try:
        customer_id = str(customer_id).strip().upper()
        order_id = str(order_id).strip().upper()

        if not customer_id:
            return {
                "success": False,
                "message": "Customer ID is required."
            }

        # Validate customer
        customers = pd.read_excel(
            CUSTOMER_FILE,
            keep_default_na=False
        )

        customer = customers[
            (customers["customer_id"] == customer_id)
            & (customers["status"] == "Active")
        ]

        if customer.empty:
            return {
                "success": False,
                "message": "Invalid or inactive customer."
            }

        # Read orders database
        orders = pd.read_excel(
            ORDER_FILE,
            keep_default_na=False
        )

        # Retrieve only the customer's orders
        customer_orders = orders[
            orders["customer_id"] == customer_id
        ].copy()

        # Filter by order ID if provided
        if order_id:
            customer_orders = customer_orders[
                customer_orders["order_id"] == order_id
            ].copy()

        if customer_orders.empty:
            return {
                "success": False,
                "message": "No matching orders found for this customer."
            }

        # Convert dates into readable strings
        for column in ["order_date", "expected_delivery"]:
            if column in customer_orders.columns:
                customer_orders[column] = (
                    pd.to_datetime(
                        customer_orders[column],
                        errors="coerce"
                    )
                    .dt.strftime("%Y-%m-%d")
                    .fillna("")
                )

        customer_orders = customer_orders.sort_values(
            by="order_date",
            ascending=False
        )

        return {
            "success": True,
            "customer_id": customer_id,
            "total_orders": len(customer_orders),
            "orders": customer_orders.to_dict(
                orient="records"
            )
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Order lookup failed: {error}"
        }
