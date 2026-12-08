
from pathlib import Path
import pandas as pd
from filelock import FileLock

from tools.product_tools import product_query_fetch
from tools.cart_tools import (
    cart_query_append,
    cart_query_fetch
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

CUSTOMER_FILE = DATA_DIR / "customers.xlsx"
LOCK_FILE = DATA_DIR / "catalog_cart.lock"


def add_product_to_cart(
    customer_id: str,
    product_id: str,
    quantity: int = 1
) -> dict:
    """
    Add a catalogue product to the shopping cart
    using automatic pricing and stock validation.
    """

    try:
        customer_id = str(customer_id).strip().upper()
        product_id = str(product_id).strip().upper()

        # Validate quantity
        if type(quantity) is not int or quantity <= 0:
            return {
                "success": False,
                "message": "Quantity must be a positive integer."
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

        # Retrieve product details
        result = product_query_fetch(
            product_id=product_id
        )

        if not product_id or not result["success"]:
            return {
                "success": False,
                "message": "Invalid product ID."
            }

        product = result["products"][0]

        product_name = product["product"]
        unit_price = float(product["unit_price"])
        available_stock = int(product["stock_quantity"])

        # Validate stock availability
        if (
            product["status"] != "In Stock"
            or available_stock <= 0
        ):
            return {
                "success": False,
                "message": f"{product_name} is out of stock."
            }

        # Prevent concurrent catalogue cart updates
        with FileLock(str(LOCK_FILE), timeout=10):

            cart = cart_query_fetch(customer_id)

            if not cart["success"]:
                return cart

            # Check existing quantity in customer cart
            existing_quantity = sum(
                int(item["quantity"])
                for item in cart.get("items", [])
                if item["product"] == product_name
            )

            requested_total = existing_quantity + quantity

            if requested_total > available_stock:
                return {
                    "success": False,
                    "message": "Requested quantity exceeds available stock.",
                    "available_stock": available_stock,
                    "existing_cart_quantity": existing_quantity,
                    "requested_quantity": quantity
                }

            # Add product using catalogue price
            cart_result = cart_query_append(
                customer_id=customer_id,
                product=product_name,
                quantity=quantity,
                unit_price=unit_price
            )

            if cart_result["success"]:
                cart_result["product_id"] = product_id
                cart_result["available_stock"] = available_stock
                cart_result["price_source"] = "products.xlsx"

            return cart_result

    except Exception as error:
        return {
            "success": False,
            "message": f"Add to cart failed: {error}"
        }
