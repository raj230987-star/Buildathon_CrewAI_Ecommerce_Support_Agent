
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from decimal import Decimal, ROUND_HALF_UP
from openpyxl import load_workbook
from filelock import FileLock

from init_database import initialize_cart_database

BASE_DIR = Path(__file__).resolve().parent.parent
CART_FILE = BASE_DIR / "data" / "carts.xlsx"
LOCK_FILE = str(CART_FILE) + ".lock"


def cart_query_append(
    customer_id: str,
    product: str,
    quantity: int,
    unit_price: float
) -> dict:
    """Append a new product to the customer cart."""

    customer_id = customer_id.strip().upper()
    product = product.strip()

    if not customer_id or not product:
        return {"success": False, "message": "Missing customer ID or product."}

    if type(quantity) is not int or quantity <= 0:
        return {"success": False, "message": "Quantity must be a positive integer."}

    try:
        price = Decimal(str(unit_price))
        if not price.is_finite() or price <= 0:
            raise ValueError("Invalid price")
        price = price.quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
    except Exception:
        return {"success": False, "message": "Invalid unit price."}

    cart_id = f"CART-{uuid4().hex[:12].upper()}"
    total_price = float(price * quantity)
    unit_price = float(price)
    added_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        with FileLock(LOCK_FILE, timeout=10):
            initialize_cart_database()

            workbook = load_workbook(CART_FILE)

            try:
                sheet = workbook["Carts"]

                sheet.append([
                    cart_id,
                    customer_id,
                    product,
                    quantity,
                    unit_price,
                    total_price,
                    added_at,
                    "Active"
                ])

                # Store user-provided values as text,
                # not executable Excel formulas.
                sheet.cell(sheet.max_row, 2).data_type = "s"
                sheet.cell(sheet.max_row, 3).data_type = "s"

                workbook.save(CART_FILE)
            finally:
                workbook.close()

        return {
            "success": True,
            "message": "Product added to cart successfully.",
            "cart_id": cart_id,
            "customer_id": customer_id,
            "product": product,
            "quantity": quantity,
            "unit_price": unit_price,
            "total_price": total_price,
            "added_at": added_at,
            "status": "Active"
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Unable to update cart: {error}"
        }


def cart_query_fetch(customer_id: str) -> dict:
    """Fetch active cart items for a specific customer."""

    customer_id = customer_id.strip().upper()
    items = []

    try:
        with FileLock(LOCK_FILE, timeout=10):
            initialize_cart_database()
            workbook = load_workbook(
                CART_FILE, read_only=True, data_only=True
            )

            try:
                sheet = workbook["Carts"]

                for row in sheet.iter_rows(
                    min_row=2, values_only=True
                ):
                    if row[1] == customer_id and row[7] == "Active":
                        items.append({
                            "cart_id": row[0],
                            "product": row[2],
                            "quantity": row[3],
                            "unit_price": row[4],
                            "total_price": row[5],
                            "added_at": row[6],
                            "status": row[7]
                        })
            finally:
                workbook.close()

        return {
            "success": True,
            "customer_id": customer_id,
            "items": items,
            "total_items": sum(item["quantity"] for item in items),
            "cart_total": round(
                sum(item["total_price"] for item in items), 2
            )
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Unable to retrieve cart: {error}"
        }
