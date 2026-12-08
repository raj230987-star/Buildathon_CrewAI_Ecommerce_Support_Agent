
from pathlib import Path
from datetime import datetime
from uuid import uuid4

import pandas as pd
from openpyxl import load_workbook
from filelock import FileLock

from init_database import initialize_ticket_database

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

TICKET_FILE = DATA_DIR / "tickets.xlsx"
CUSTOMER_FILE = DATA_DIR / "customers.xlsx"
ORDER_FILE = DATA_DIR / "orders.xlsx"

LOCK_FILE = str(TICKET_FILE) + ".lock"

VALID_PRIORITIES = [
    "Low", "Medium", "High", "Urgent"
]

VALID_CATEGORIES = [
    "Damaged Product",
    "Delivery Delay",
    "Missing Product",
    "Wrong Product",
    "Payment Issue",
    "Refund Issue",
    "Warranty Issue",
    "Order Cancellation",
    "Account Issue",
    "General Enquiry"
]

VALID_TRANSITIONS = {
    "Open": ["In Progress", "Closed"],
    "In Progress": ["Awaiting Customer", "Resolved"],
    "Awaiting Customer": ["In Progress", "Resolved"],
    "Resolved": ["Closed", "In Progress"],
    "Closed": []
}


def current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def create_support_ticket(
    customer_id: str,
    category: str,
    subject: str,
    description: str,
    order_id: str = "",
    priority: str = "Medium"
) -> dict:
    """Create and save a new customer support ticket."""

    customer_id = customer_id.strip().upper()
    order_id = order_id.strip().upper()
    subject = subject.strip()
    description = description.strip()

    if not subject or not description:
        return {
            "success": False,
            "message": "Subject and description are required."
        }

    if len(subject) > 200 or len(description) > 5000:
        return {
            "success": False,
            "message": "Subject or description is too long."
        }

    if category not in VALID_CATEGORIES:
        return {
            "success": False,
            "message": "Invalid complaint category."
        }

    if priority not in VALID_PRIORITIES:
        return {
            "success": False,
            "message": "Invalid priority."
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

        customer = customer.iloc[0]

        if order_id:
            orders = pd.read_excel(ORDER_FILE)

            order = orders[
                (orders["order_id"] == order_id)
                & (orders["customer_id"] == customer_id)
            ]

            if order.empty:
                return {
                    "success": False,
                    "message": "Order not found for this customer."
                }

        ticket_id = f"TKT-{uuid4().hex[:12].upper()}"
        timestamp = current_time()

        ticket = {
            "ticket_id": ticket_id,
            "customer_id": customer_id,
            "customer_name": str(customer["customer_name"]),
            "email": str(customer["email"]),
            "order_id": order_id,
            "category": category,
            "subject": subject,
            "description": description,
            "priority": priority,
            "status": "Open",
            "created_at": timestamp,
            "updated_at": timestamp,
            "resolution": "",
            "email_status": "Pending"
        }

        with FileLock(LOCK_FILE, timeout=10):

            initialize_ticket_database()

            workbook = load_workbook(TICKET_FILE)

            try:
                sheet = workbook["Tickets"]
                sheet.append(list(ticket.values()))

                # Prevent Excel formula injection.
                for cell in sheet[sheet.max_row]:
                    if isinstance(cell.value, str):
                        cell.data_type = "s"

                workbook.save(TICKET_FILE)

            finally:
                workbook.close()

        return {
            "success": True,
            "message": "Support ticket created successfully.",
            "ticket": ticket
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Ticket creation failed: {error}"
        }


def get_customer_tickets(customer_id: str) -> dict:
    """Retrieve tickets belonging to a specific customer."""

    customer_id = customer_id.strip().upper()

    try:
        with FileLock(LOCK_FILE, timeout=10):

            initialize_ticket_database()

            df = pd.read_excel(
                TICKET_FILE,
                keep_default_na=False
            )

        tickets = df[
            df["customer_id"] == customer_id
        ].sort_values("created_at", ascending=False)

        return {
            "success": True,
            "customer_id": customer_id,
            "total_tickets": len(tickets),
            "tickets": tickets.to_dict(orient="records")
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Ticket retrieval failed: {error}"
        }


def get_all_tickets() -> dict:
    """Retrieve all tickets for the administrator dashboard."""

    try:
        with FileLock(LOCK_FILE, timeout=10):

            initialize_ticket_database()

            df = pd.read_excel(
                TICKET_FILE,
                keep_default_na=False
            )

        df = df.sort_values(
            "created_at", ascending=False
        )

        return {
            "success": True,
            "total_tickets": len(df),
            "tickets": df.to_dict(orient="records")
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Ticket retrieval failed: {error}"
        }


def update_ticket_status(
    ticket_id: str,
    status: str,
    resolution: str = ""
) -> dict:
    """Update ticket status from the admin dashboard."""

    ticket_id = ticket_id.strip().upper()
    resolution = resolution.strip()

    if status not in VALID_TRANSITIONS:
        return {
            "success": False,
            "message": "Invalid ticket status."
        }

    try:
        with FileLock(LOCK_FILE, timeout=10):

            initialize_ticket_database()

            workbook = load_workbook(TICKET_FILE)

            try:
                sheet = workbook["Tickets"]

                for row in sheet.iter_rows(min_row=2):

                    if row[0].value != ticket_id:
                        continue

                    previous_status = row[9].value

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

                    if status == "Resolved" and not resolution:
                        return {
                            "success": False,
                            "message": "Resolution details are required."
                        }

                    row[9].value = status
                    row[11].value = current_time()

                    if resolution:
                        row[12].value = resolution
                        row[12].data_type = "s"

                    workbook.save(TICKET_FILE)

                    return {
                        "success": True,
                        "message": "Ticket updated successfully.",
                        "ticket_id": ticket_id,
                        "previous_status": previous_status,
                        "status": status
                    }

                return {
                    "success": False,
                    "message": "Ticket ID not found."
                }

            finally:
                workbook.close()

    except Exception as error:
        return {
            "success": False,
            "message": f"Ticket update failed: {error}"
        }

def update_ticket_email_status(
    ticket_id: str,
    email_status: str
) -> dict:
    """Update the email status of an existing support ticket."""

    try:
        from pathlib import Path
        from datetime import datetime
        from openpyxl import load_workbook
        from filelock import FileLock
        from init_database import initialize_ticket_database

        ticket_id = ticket_id.strip().upper()
        email_status = email_status.strip()

        valid_email_statuses = [
            "Pending",
            "Dry Run",
            "Processing",
            "Sent",
            "Partial",
            "Failed"
        ]

        if not ticket_id:
            return {
                "success": False,
                "message": "Ticket ID is required."
            }

        if email_status not in valid_email_statuses:
            return {
                "success": False,
                "message": "Invalid email status.",
                "valid_statuses": valid_email_statuses
            }

        ticket_file = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "tickets.xlsx"
        )

        lock_file = str(ticket_file) + ".lock"

        with FileLock(lock_file, timeout=10):

            initialize_ticket_database()

            workbook = load_workbook(ticket_file)

            try:
                worksheet = workbook["Tickets"]

                headers = {
                    cell.value: cell.column
                    for cell in worksheet[1]
                }

                for row in range(2, worksheet.max_row + 1):

                    existing_ticket_id = worksheet.cell(
                        row=row,
                        column=headers["ticket_id"]
                    ).value

                    if existing_ticket_id == ticket_id:

                        status_cell = worksheet.cell(
                            row=row,
                            column=headers["email_status"]
                        )

                        previous_status = status_cell.value

                        status_cell.value = email_status

                        worksheet.cell(
                            row=row,
                            column=headers["updated_at"]
                        ).value = datetime.now().strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )

                        workbook.save(ticket_file)

                        return {
                            "success": True,
                            "message": "Ticket email status updated successfully.",
                            "ticket_id": ticket_id,
                            "previous_email_status": previous_status,
                            "email_status": email_status
                        }

                return {
                    "success": False,
                    "message": "Support ticket not found."
                }

            finally:
                workbook.close()

    except Exception as error:
        return {
            "success": False,
            "message": f"Email status update failed: {error}"
        }
