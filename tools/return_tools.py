
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from decimal import Decimal

import pandas as pd
from openpyxl import load_workbook
from filelock import FileLock

from init_database import initialize_return_database

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

RETURN_FILE = DATA_DIR / "returns.xlsx"
ORDER_FILE = DATA_DIR / "orders.xlsx"
CUSTOMER_FILE = DATA_DIR / "customers.xlsx"

LOCK_FILE = str(RETURN_FILE) + ".lock"

RETURN_WINDOW_DAYS = 7

VALID_REQUEST_TYPES = [
    "Refund",
    "Replacement"
]

VALID_TRANSITIONS = {
    "Requested": ["Under Review", "Rejected"],
    "Under Review": ["Approved", "Rejected"],
    "Approved": ["Pickup Scheduled"],
    "Pickup Scheduled": ["Product Received"],
    "Product Received": ["Refunded", "Replaced"],
    "Refunded": [],
    "Replaced": [],
    "Rejected": []
}


def current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def create_return_request(
    customer_id: str,
    order_id: str,
    quantity: int,
    reason: str,
    request_type: str = "Refund"
) -> dict:
    """Create a customer return or replacement request."""

    customer_id = customer_id.strip().upper()
    order_id = order_id.strip().upper()
    reason = reason.strip()

    if not reason or len(reason) > 5000:
        return {
            "success": False,
            "message": "Enter a valid return reason."
        }

    if type(quantity) is not int or quantity <= 0:
        return {
            "success": False,
            "message": "Quantity must be a positive integer."
        }

    if request_type not in VALID_REQUEST_TYPES:
        return {
            "success": False,
            "message": "Invalid request type."
        }

    try:

        customers = pd.read_excel(CUSTOMER_FILE)

        customer = customers[
            (customers["customer_id"] == customer_id)
            & (customers["status"] == "Active")
        ]

        if customer.empty:
            return {
                "success": False,
                "message": "Invalid or inactive customer."
            }

        orders = pd.read_excel(ORDER_FILE)

        matching_order = orders[
            (orders["order_id"] == order_id)
            & (orders["customer_id"] == customer_id)
        ]

        if matching_order.empty:
            return {
                "success": False,
                "message": "Order not found for this customer."
            }

        order = matching_order.iloc[0]

        if order["order_status"] != "Delivered":
            return {
                "success": False,
                "message": "Only delivered orders can be returned."
            }

        if order["payment_status"] != "Paid":
            return {
                "success": False,
                "message": "Order payment requires review."
            }

        if quantity > int(order["quantity"]):
            return {
                "success": False,
                "message": "Return quantity exceeds ordered quantity."
            }

        # Demo fallback: existing orders do not contain
        # an actual delivery_date column.
        date_column = (
            "delivery_date"
            if "delivery_date" in orders.columns
            else "expected_delivery"
        )

        delivery_date = pd.to_datetime(
            order[date_column],
            errors="coerce"
        )

        if pd.isna(delivery_date):
            return {
                "success": False,
                "message": "Delivery date requires manual review."
            }

        days_since_delivery = (
            datetime.now().date() - delivery_date.date()
        ).days

        if days_since_delivery < 0:
            return {
                "success": False,
                "message": "Delivery date requires manual review."
            }

        if days_since_delivery > RETURN_WINDOW_DAYS:
            return {
                "success": False,
                "message": "The 7-day demo return period has expired."
            }

        with FileLock(LOCK_FILE, timeout=10):

            initialize_return_database()

            existing_returns = pd.read_excel(
                RETURN_FILE,
                keep_default_na=False
            )

            matching_returns = existing_returns[
                (existing_returns["order_id"] == order_id)
                & (existing_returns["customer_id"] == customer_id)
                & (existing_returns["status"] != "Rejected")
            ]

            existing_quantity = int(
                matching_returns["quantity"].sum()
            )

            if existing_quantity + quantity > int(order["quantity"]):
                return {
                    "success": False,
                    "message": (
                        "A return request already exists "
                        "or the available return quantity is exceeded."
                    )
                }

            refund_amount = 0.0

            if request_type == "Refund":
                refund_amount = float(
                    (
                        Decimal(str(order["unit_price"]))
                        * quantity
                    ).quantize(Decimal("0.01"))
                )

            return_id = f"RET-{uuid4().hex[:12].upper()}"
            timestamp = current_time()

            request = {
                "return_id": return_id,
                "customer_id": customer_id,
                "order_id": order_id,
                "product": str(order["product"]),
                "quantity": quantity,
                "reason": reason,
                "request_type": request_type,
                "refund_amount": refund_amount,
                "status": "Requested",
                "created_at": timestamp,
                "updated_at": timestamp,
                "remarks": "Pending administrator review."
            }

            workbook = load_workbook(RETURN_FILE)

            try:

                sheet = workbook["Returns"]

                sheet.append(list(request.values()))

                # Prevent Excel formula injection.
                for cell in sheet[sheet.max_row]:
                    if isinstance(cell.value, str):
                        cell.data_type = "s"

                workbook.save(RETURN_FILE)

            finally:
                workbook.close()

        return {
            "success": True,
            "message": "Return request created successfully.",
            "return_request": request,
            "delivery_date_basis": date_column
        }

    except Exception as error:

        return {
            "success": False,
            "message": f"Return request failed: {error}"
        }


def get_customer_returns(customer_id: str) -> dict:
    """Retrieve customer-specific return requests."""

    customer_id = customer_id.strip().upper()

    try:

        with FileLock(LOCK_FILE, timeout=10):

            initialize_return_database()

            df = pd.read_excel(
                RETURN_FILE,
                keep_default_na=False
            )

        records = df[
            df["customer_id"] == customer_id
        ].sort_values("created_at", ascending=False)

        return {
            "success": True,
            "customer_id": customer_id,
            "total_returns": len(records),
            "returns": records.to_dict(orient="records")
        }

    except Exception as error:

        return {
            "success": False,
            "message": f"Return retrieval failed: {error}"
        }


def get_all_returns() -> dict:
    """Retrieve all return requests for admin review."""

    try:

        with FileLock(LOCK_FILE, timeout=10):

            initialize_return_database()

            df = pd.read_excel(
                RETURN_FILE,
                keep_default_na=False
            )

        df = df.sort_values(
            "created_at",
            ascending=False
        )

        return {
            "success": True,
            "total_returns": len(df),
            "returns": df.to_dict(orient="records")
        }

    except Exception as error:

        return {
            "success": False,
            "message": f"Return retrieval failed: {error}"
        }


def update_return_status(
    return_id: str,
    status: str,
    remarks: str = ""
) -> dict:
    """Update return status from the admin dashboard."""

    return_id = return_id.strip().upper()
    remarks = remarks.strip()

    if status not in VALID_TRANSITIONS:
        return {
            "success": False,
            "message": "Invalid return status."
        }

    if status in ["Approved", "Rejected", "Refunded", "Replaced"]:
        if not remarks:
            return {
                "success": False,
                "message": "Administrator remarks are required."
            }

    try:

        with FileLock(LOCK_FILE, timeout=10):

            initialize_return_database()

            workbook = load_workbook(RETURN_FILE)

            try:

                sheet = workbook["Returns"]

                for row in sheet.iter_rows(min_row=2):

                    if row[0].value != return_id:
                        continue

                    previous_status = row[8].value
                    request_type = row[6].value

                    if status not in VALID_TRANSITIONS.get(
                        previous_status, []
                    ):
                        return {
                            "success": False,
                            "message": (
                                f"Cannot change {previous_status}"
                                f" to {status}."
                            )
                        }

                    if status == "Refunded" and request_type != "Refund":
                        return {
                            "success": False,
                            "message": "This is a replacement request."
                        }

                    if status == "Replaced" and request_type != "Replacement":
                        return {
                            "success": False,
                            "message": "This is a refund request."
                        }

                    row[8].value = status
                    row[10].value = current_time()

                    if remarks:
                        row[11].value = remarks
                        row[11].data_type = "s"

                    workbook.save(RETURN_FILE)

                    return {
                        "success": True,
                        "message": "Return status updated successfully.",
                        "return_id": return_id,
                        "previous_status": previous_status,
                        "status": status
                    }

                return {
                    "success": False,
                    "message": "Return ID not found."
                }

            finally:
                workbook.close()

    except Exception as error:

        return {
            "success": False,
            "message": f"Return status update failed: {error}"
        }
