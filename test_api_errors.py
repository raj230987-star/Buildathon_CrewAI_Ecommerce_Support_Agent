
import os
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

results = []


def run_test(
    name,
    method,
    endpoint,
    expected_status,
    validator,
    params=None,
    payload=None
):

    try:

        response = requests.request(
            method=method,
            url=f"{BASE_URL}{endpoint}",
            params=params,
            json=payload,
            timeout=30
        )

        data = response.json()

        passed = (
            response.status_code == expected_status
            and validator(data)
        )

        results.append((name, passed))

        print(
            f"[{'PASS' if passed else 'FAIL'}] "
            f"{name} | HTTP {response.status_code}"
        )

        if not passed:
            print("Response:", data)

    except Exception as error:

        results.append((name, False))

        print(f"[FAIL] {name}")
        print("Error:", str(error))


def validation_error(data):

    return (
        isinstance(data.get("detail"), list)
        and len(data["detail"]) > 0
    )


def business_error(data):

    return (
        data.get("success") is False
        and bool(data.get("message"))
    )


print("=" * 75)
print("SHOPSPHERE - AUTOMATED API ERROR-HANDLING TESTING")
print("=" * 75)


# Test 1: Invalid customer ID format

run_test(
    "Invalid Customer ID Format",
    "GET",
    "/customers/INVALID",
    422,
    validation_error
)


# Test 2: Nonexistent customer

run_test(
    "Nonexistent Customer",
    "GET",
    "/customers/CUST-999",
    200,
    business_error
)


# Test 3: Nonexistent product

run_test(
    "Nonexistent Product",
    "GET",
    "/products",
    200,
    business_error,
    params={"product_id": "PROD-999"}
)


# Test 4: Nonexistent order

run_test(
    "Nonexistent Order",
    "GET",
    "/orders",
    200,
    business_error,
    params={
        "customer_id": "CUST-004",
        "order_id": "ORD-9999"
    }
)


# Test 5: Cross-customer order access

run_test(
    "Cross-Customer Order Access",
    "GET",
    "/orders",
    200,
    business_error,
    params={
        "customer_id": "CUST-001",
        "order_id": "ORD-1004"
    }
)


# Test 6: Zero cart quantity

run_test(
    "Zero Cart Quantity",
    "POST",
    "/cart",
    422,
    validation_error,
    payload={
        "customer_id": "CUST-004",
        "product_id": "PROD-004",
        "quantity": 0
    }
)


# Test 7: Negative cart quantity

run_test(
    "Negative Cart Quantity",
    "POST",
    "/cart",
    422,
    validation_error,
    payload={
        "customer_id": "CUST-004",
        "product_id": "PROD-004",
        "quantity": -1
    }
)


# Test 8: Out-of-stock product

run_test(
    "Out-of-Stock Product Addition",
    "POST",
    "/cart",
    200,
    business_error,
    payload={
        "customer_id": "CUST-004",
        "product_id": "PROD-020",
        "quantity": 1
    }
)


# Test 9: Unauthorized price modification

run_test(
    "Unauthorized Price Modification",
    "POST",
    "/cart",
    422,
    validation_error,
    payload={
        "customer_id": "CUST-004",
        "product_id": "PROD-004",
        "quantity": 1,
        "unit_price": 1
    }
)


# Test 10: Empty chat message

run_test(
    "Empty Chat Message",
    "POST",
    "/chat",
    422,
    validation_error,
    payload={
        "customer_id": "CUST-004",
        "customer_query": ""
    }
)


# Test 11: Empty FAQ query

run_test(
    "Empty FAQ Query",
    "POST",
    "/faq/search",
    422,
    validation_error,
    payload={
        "query": "",
        "k": 3
    }
)


# Test 12: Invalid FAQ result limit

run_test(
    "Invalid FAQ Result Limit",
    "POST",
    "/faq/search",
    422,
    validation_error,
    payload={
        "query": "Return policy",
        "k": 10
    }
)


# Test 13: Invalid ticket category

run_test(
    "Invalid Ticket Category",
    "POST",
    "/tickets",
    422,
    validation_error,
    payload={
        "customer_id": "CUST-004",
        "category": "Invalid Category",
        "subject": "Test ticket",
        "description": "Validation testing",
        "priority": "Medium"
    }
)


# Test 14: Empty ticket subject

run_test(
    "Empty Ticket Subject",
    "POST",
    "/tickets",
    422,
    validation_error,
    payload={
        "customer_id": "CUST-004",
        "category": "General Enquiry",
        "subject": "",
        "description": "Validation testing",
        "priority": "Medium"
    }
)


# Test 15: Invalid ticket ID format

run_test(
    "Invalid Ticket ID Format",
    "POST",
    "/escalate",
    422,
    validation_error,
    payload={
        "customer_id": "CUST-004",
        "ticket_id": "TKT-123"
    }
)


# Test 16: Invalid return request type

run_test(
    "Invalid Return Request Type",
    "POST",
    "/returns",
    422,
    validation_error,
    payload={
        "customer_id": "CUST-004",
        "order_id": "ORD-1014",
        "quantity": 1,
        "reason": "Validation testing",
        "request_type": "Exchange"
    }
)


# Test 17: Cross-customer return request

run_test(
    "Cross-Customer Return Request",
    "POST",
    "/returns",
    200,
    business_error,
    payload={
        "customer_id": "CUST-003",
        "order_id": "ORD-1014",
        "quantity": 1,
        "reason": "Validation testing",
        "request_type": "Refund"
    }
)


# Test 18: Missing audio file

run_test(
    "Missing Audio File",
    "POST",
    "/transcribe",
    422,
    validation_error
)


# Final summary

total = len(results)

passed = sum(
    1 for _, status in results if status
)

failed = total - passed

success_rate = (
    passed / total * 100
    if total else 0
)

print("=" * 75)
print("FINAL ERROR-HANDLING TEST SUMMARY")
print("=" * 75)

print("Total Tests:", total)
print("Passed Tests:", passed)
print("Failed Tests:", failed)
print(f"Success Rate: {success_rate:.2f}%")

if failed == 0:

    print("RESULT: ALL ERROR-HANDLING TESTS PASSED")

else:

    print("RESULT: SOME TESTS REQUIRE ATTENTION")

print("=" * 75)

raise SystemExit(0 if failed == 0 else 1)
