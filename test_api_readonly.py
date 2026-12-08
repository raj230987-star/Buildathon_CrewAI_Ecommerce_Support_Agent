
import os
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

results = []


def run_test(name, endpoint, validator, params=None):

    try:

        response = requests.get(
            f"{BASE_URL}{endpoint}",
            params=params,
            timeout=30
        )

        data = response.json()

        passed = (
            response.status_code == 200
            and validator(data)
        )

        results.append((name, passed))

        print(
            f"[{'PASS' if passed else 'FAIL'}] {name}"
        )

        if not passed:
            print("HTTP Status:", response.status_code)
            print("Response:", data)

    except Exception as error:

        results.append((name, False))

        print(f"[FAIL] {name}")
        print("Error:", str(error))


print("=" * 65)
print("SHOPSPHERE - AUTOMATED READ-ONLY API TESTING")
print("=" * 65)

# Test 1: API welcome

run_test(
    "API Welcome",
    "/",
    lambda d: d.get("success") is True
)

# Test 2: Health check

run_test(
    "System Health Check",
    "/health",
    lambda d: (
        d.get("status") == "healthy"
        and d.get("email_mode") == "dry_run"
    )
)

# Test 3: All products

run_test(
    "Retrieve All 20 Products",
    "/products",
    lambda d: (
        d.get("success") is True
        and d.get("total_products") == 20
        and len(d.get("products", [])) == 20
    )
)

# Test 4: Specific product

run_test(
    "Retrieve Noise Smartwatch",
    "/products",
    lambda d: (
        d.get("success") is True
        and d.get("total_products") == 1
        and d["products"][0]["product_id"] == "PROD-004"
        and d["products"][0]["unit_price"] == 2999
    ),
    {"product_id": "PROD-004"}
)

# Test 5: Product search

run_test(
    "Search Samsung Products",
    "/products",
    lambda d: (
        d.get("success") is True
        and d.get("total_products") == 3
    ),
    {"search_query": "Samsung"}
)

# Test 6: Customer details

run_test(
    "Retrieve Customer CUST-004",
    "/customers/CUST-004",
    lambda d: (
        d.get("success") is True
        and d.get("customer_id") == "CUST-004"
        and d.get("customer_name") == "Meena Ravi"
    )
)

# Test 7: Customer orders

run_test(
    "Retrieve Customer Orders",
    "/orders",
    lambda d: (
        d.get("success") is True
        and d.get("total_orders") == 2
        and all(
            order["customer_id"] == "CUST-004"
            for order in d.get("orders", [])
        )
    ),
    {"customer_id": "CUST-004"}
)

# Test 8: Specific order

run_test(
    "Retrieve Order ORD-1004",
    "/orders",
    lambda d: (
        d.get("success") is True
        and d.get("total_orders") == 1
        and d["orders"][0]["order_id"] == "ORD-1004"
        and d["orders"][0]["order_status"] == "In Transit"
    ),
    {
        "customer_id": "CUST-004",
        "order_id": "ORD-1004"
    }
)

# Test 9: Shopping cart

run_test(
    "Retrieve Shopping Cart",
    "/cart",
    lambda d: (
        d.get("success") is True
        and d.get("customer_id") == "CUST-004"
        and len(d.get("items", [])) == 4
        and d.get("cart_total") == 11693
    ),
    {"customer_id": "CUST-004"}
)

# Test 10: Support tickets

run_test(
    "Retrieve Customer Support Tickets",
    "/tickets",
    lambda d: (
        d.get("success") is True
        and d.get("total_tickets") == 3
    ),
    {"customer_id": "CUST-004"}
)

# Test 11: Return requests

run_test(
    "Retrieve Customer Return Requests",
    "/returns",
    lambda d: (
        d.get("success") is True
        and d.get("total_returns") == 1
        and d["returns"][0]["status"] == "Approved"
    ),
    {"customer_id": "CUST-004"}
)

# Test 12: Out-of-stock product

run_test(
    "Verify Out-of-Stock Product",
    "/products",
    lambda d: (
        d.get("success") is True
        and d.get("total_products") == 1
        and d["products"][0]["stock_quantity"] == 0
    ),
    {"product_id": "PROD-020"}
)

# Final test summary

total = len(results)
passed = sum(1 for _, status in results if status)
failed = total - passed
success_rate = (passed / total * 100) if total else 0

print("=" * 65)
print("FINAL TEST SUMMARY")
print("=" * 65)

print("Total Tests:", total)
print("Passed Tests:", passed)
print("Failed Tests:", failed)
print(f"Success Rate: {success_rate:.2f}%")

if failed == 0:
    print("RESULT: ALL READ-ONLY API TESTS PASSED")
else:
    print("RESULT: SOME TESTS REQUIRE ATTENTION")

print("=" * 65)

raise SystemExit(0 if failed == 0 else 1)
