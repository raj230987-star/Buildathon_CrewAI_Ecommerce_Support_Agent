
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

CART_FILE = DATA_DIR / "carts.xlsx"
TICKET_FILE = DATA_DIR / "tickets.xlsx"
RETURN_FILE = DATA_DIR / "returns.xlsx"

CART_HEADERS = [
    "cart_id",
    "customer_id",
    "product",
    "quantity",
    "unit_price",
    "total_price",
    "added_at",
    "status"
]

TICKET_HEADERS = [
    "ticket_id",
    "customer_id",
    "customer_name",
    "email",
    "order_id",
    "category",
    "subject",
    "description",
    "priority",
    "status",
    "created_at",
    "updated_at",
    "resolution",
    "email_status"
]

RETURN_HEADERS = [
    "return_id",
    "customer_id",
    "order_id",
    "product",
    "quantity",
    "reason",
    "request_type",
    "refund_amount",
    "status",
    "created_at",
    "updated_at",
    "remarks"
]


def create_database(file_path, sheet_name, headers):

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if file_path.exists():
        print(f"{file_path.name} already exists.")
        return

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = sheet_name

    sheet.append(headers)

    for cell in sheet[1]:

        cell.font = Font(
            bold=True,
            color="FFFFFF"
        )

        cell.fill = PatternFill(
            start_color="312E81",
            end_color="312E81",
            fill_type="solid"
        )

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    sheet.row_dimensions[1].height = 25

    for index, header in enumerate(headers, start=1):

        width = max(len(header) + 5, 18)

        if header in [
            "description",
            "resolution",
            "reason",
            "remarks",
            "subject"
        ]:
            width = 45

        elif header in [
            "email",
            "product",
            "customer_name"
        ]:
            width = 32

        elif header in [
            "created_at",
            "updated_at",
            "added_at"
        ]:
            width = 24

        sheet.column_dimensions[
            get_column_letter(index)
        ].width = width

    sheet.freeze_panes = "A2"

    workbook.save(file_path)
    workbook.close()

    print(f"{file_path.name} created successfully.")
    print("Initial records: 0")


def initialize_cart_database():

    create_database(
        CART_FILE,
        "Carts",
        CART_HEADERS
    )


def initialize_ticket_database():

    create_database(
        TICKET_FILE,
        "Tickets",
        TICKET_HEADERS
    )


def initialize_return_database():

    create_database(
        RETURN_FILE,
        "Returns",
        RETURN_HEADERS
    )


def initialize_all_databases():

    print("=" * 55)
    print("SHOPSPHERE - DATABASE INITIALIZATION")
    print("=" * 55)

    initialize_cart_database()
    initialize_ticket_database()
    initialize_return_database()

    print("=" * 55)
    print("Database initialization completed.")
    print("=" * 55)


if __name__ == "__main__":

    initialize_all_databases()
