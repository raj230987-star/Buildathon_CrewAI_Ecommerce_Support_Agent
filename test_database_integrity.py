
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"

results = []


def check(name, actual, expected):

    passed = bool(actual == expected)

    results.append((name, passed))

    print(
        f"[{'PASS' if passed else 'FAIL'}] "
        f"{name}: {actual}"
    )

    if not passed:
        print("       Expected:", expected)


print("=" * 75)
print("SHOPSPHERE - DATABASE INTEGRITY VERIFICATION")
print("=" * 75)


# Load all six databases

customers = pd.read_excel(
    DATA_DIR / "customers.xlsx",
    keep_default_na=False
)

products = pd.read_excel(
    DATA_DIR / "products.xlsx",
    keep_default_na=False
)

orders = pd.read_excel(
    DATA_DIR / "orders.xlsx",
    keep_default_na=False
)

carts = pd.read_excel(
    DATA_DIR / "carts.xlsx",
    keep_default_na=False
)

tickets = pd.read_excel(
    DATA_DIR / "tickets.xlsx",
    keep_default_na=False
)

returns = pd.read_excel(
    DATA_DIR / "returns.xlsx",
    keep_default_na=False
)


# SECTION 1: Record count verification

print("\nSECTION 1 - DATABASE RECORD COUNTS")
print("-" * 75)

check("Customer Records", len(customers), 10)
check("Product Records", len(products), 20)
check("Order Records", len(orders), 15)
check("Cart Records", len(carts), 4)
check("Ticket Records", len(tickets), 5)
check("Return Records", len(returns), 3)

check(
    "Total Database Records",
    sum(map(len, [
        customers, products, orders,
        carts, tickets, returns
    ])),
    57
)


# SECTION 2: Duplicate ID verification

print("\nSECTION 2 - DUPLICATE ID VERIFICATION")
print("-" * 75)

check(
    "Duplicate Customer IDs",
    customers["customer_id"].duplicated().sum(),
    0
)

check(
    "Duplicate Product IDs",
    products["product_id"].duplicated().sum(),
    0
)

check(
    "Duplicate Order IDs",
    orders["order_id"].duplicated().sum(),
    0
)

check(
    "Duplicate Cart IDs",
    carts["cart_id"].duplicated().sum(),
    0
)

check(
    "Duplicate Ticket IDs",
    tickets["ticket_id"].duplicated().sum(),
    0
)

check(
    "Duplicate Return IDs",
    returns["return_id"].duplicated().sum(),
    0
)


# SECTION 3: Customer and product references

print("\nSECTION 3 - DATABASE RELATIONSHIPS")
print("-" * 75)

valid_customers = set(customers["customer_id"])
valid_products = set(products["product"])

check(
    "Invalid Order Customer References",
    (~orders["customer_id"].isin(valid_customers)).sum(),
    0
)

check(
    "Invalid Cart Customer References",
    (~carts["customer_id"].isin(valid_customers)).sum(),
    0
)

check(
    "Invalid Ticket Customer References",
    (~tickets["customer_id"].isin(valid_customers)).sum(),
    0
)

check(
    "Invalid Return Customer References",
    (~returns["customer_id"].isin(valid_customers)).sum(),
    0
)

check(
    "Invalid Order Product References",
    (~orders["product"].isin(valid_products)).sum(),
    0
)

check(
    "Invalid Cart Product References",
    (~carts["product"].isin(valid_products)).sum(),
    0
)

check(
    "Invalid Return Product References",
    (~returns["product"].isin(valid_products)).sum(),
    0
)


# SECTION 4: Customer-order ownership

print("\nSECTION 4 - CUSTOMER-ORDER OWNERSHIP")
print("-" * 75)

order_owners = dict(zip(
    orders["order_id"],
    orders["customer_id"]
))

invalid_tickets = sum(
    1 for _, row in tickets.iterrows()
    if row["order_id"]
    and order_owners.get(row["order_id"])
    != row["customer_id"]
)

invalid_returns = sum(
    1 for _, row in returns.iterrows()
    if order_owners.get(row["order_id"])
    != row["customer_id"]
)

check("Invalid Ticket Order Ownership", invalid_tickets, 0)
check("Invalid Return Order Ownership", invalid_returns, 0)


# SECTION 5: Product and shopping cart integrity

print("\nSECTION 5 - PRODUCT AND CART INTEGRITY")
print("-" * 75)

check(
    "Total Product Stock",
    products["stock_quantity"].sum(),
    347
)

check(
    "Negative Product Stock",
    (products["stock_quantity"] < 0).sum(),
    0
)

check(
    "Out-of-Stock Products",
    (products["stock_quantity"] == 0).sum(),
    1
)

check(
    "Total Cart Quantity",
    carts["quantity"].sum(),
    7
)

check(
    "Total Cart Value INR",
    carts["total_price"].sum(),
    11693
)

check(
    "Invalid Cart Quantities",
    (carts["quantity"] <= 0).sum(),
    0
)

check(
    "Invalid Cart Calculations",
    (
        (
            carts["quantity"] * carts["unit_price"]
            - carts["total_price"]
        ).abs() > 0.01
    ).sum(),
    0
)

catalogue_prices = dict(zip(
    products["product"],
    products["unit_price"]
))

invalid_prices = sum(
    1 for _, row in carts.iterrows()
    if row["unit_price"]
    != catalogue_prices.get(row["product"])
)

check("Invalid Cart Unit Prices", invalid_prices, 0)


# SECTION 6: Support ticket integrity

print("\nSECTION 6 - SUPPORT TICKET INTEGRITY")
print("-" * 75)

check(
    "Open Support Tickets",
    (tickets["status"] == "Open").sum(),
    4
)

check(
    "Resolved Support Tickets",
    (tickets["status"] == "Resolved").sum(),
    1
)

check(
    "Dry-Run Email Status",
    (tickets["email_status"] == "Dry Run").sum(),
    5
)

check(
    "Live Email Sent Status",
    (tickets["email_status"] == "Sent").sum(),
    0
)

check(
    "Empty Ticket Subjects",
    (tickets["subject"].astype(str).str.strip() == "").sum(),
    0
)


# SECTION 7: Return and refund integrity

print("\nSECTION 7 - RETURN AND REFUND INTEGRITY")
print("-" * 75)

check(
    "Refund Requests",
    (returns["request_type"] == "Refund").sum(),
    2
)

check(
    "Replacement Requests",
    (returns["request_type"] == "Replacement").sum(),
    1
)

check(
    "Requested Returns",
    (returns["status"] == "Requested").sum(),
    2
)

check(
    "Approved Returns",
    (returns["status"] == "Approved").sum(),
    1
)

check(
    "Total Recorded Refund Value INR",
    returns["refund_amount"].sum(),
    58498
)

check(
    "Invalid Replacement Refund Amounts",
    (
        (returns["request_type"] == "Replacement")
        & (returns["refund_amount"] != 0)
    ).sum(),
    0
)

check(
    "Invalid Return Quantities",
    (returns["quantity"] <= 0).sum(),
    0
)

check(
    "Empty Return Reasons",
    (returns["reason"].astype(str).str.strip() == "").sum(),
    0
)


# FINAL SUMMARY

total = len(results)
passed = sum(1 for _, status in results if status)
failed = total - passed

success_rate = passed / total * 100

print("\n" + "=" * 75)
print("FINAL DATABASE INTEGRITY SUMMARY")
print("=" * 75)

print("Total Databases:", 6)
print("Total Integrity Checks:", total)
print("Passed Checks:", passed)
print("Failed Checks:", failed)
print(f"Success Rate: {success_rate:.2f}%")

if failed == 0:
    print("RESULT: ALL DATABASE INTEGRITY CHECKS PASSED")
else:
    print("RESULT: DATABASE INTEGRITY REQUIRES ATTENTION")

print("=" * 75)

raise SystemExit(0 if failed == 0 else 1)
