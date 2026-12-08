
import os
import time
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
    query,
    expected_route,
    expected_keywords=None,
    customer_id="CUST-004",
    expected_success=True
):

    print("\n" + "-" * 75)
    print("TEST:", name)
    print("QUERY:", query)

    start_time = time.perf_counter()

    try:

        response = requests.post(
            f"{BASE_URL}/chat",
            json={
                "customer_id": customer_id,
                "customer_query": query
            },
            timeout=240
        )

        data = response.json()

        elapsed = time.perf_counter() - start_time

        answer = str(data.get("response", ""))
        route = data.get("route", "")
        agents = data.get("agents_used", [])

        normalized_answer = (
            answer.lower()
            .replace(",", "")
            .replace("–", "-")
            .replace("—", "-")
        )

        keywords_ok = all(
            keyword.lower().replace(",", "")
            in normalized_answer
            for keyword in (expected_keywords or [])
        )

        route_ok = (
            route == expected_route
            if expected_route is not None
            else True
        )

        passed = (
            response.status_code == 200
            and data.get("success") is expected_success
            and route_ok
            and keywords_ok
            and bool(answer.strip())
            and not data.get("partial_failure", False)
        )

        results.append((name, passed))

        print("HTTP Status:", response.status_code)
        print("Success:", data.get("success"))
        print("Expected Route:", expected_route)
        print("Actual Route:", route)
        print("Agents Used:", agents)
        print("Partial Failure:", data.get("partial_failure"))
        print("Keyword Verification:", keywords_ok)
        print(f"Response Time: {elapsed:.2f} seconds")

        print("\nAI RESPONSE:")
        print(answer)

        print(
            f"\nRESULT: {'PASS' if passed else 'FAIL'}"
        )

    except Exception as error:

        results.append((name, False))

        print("RESULT: FAIL")
        print("ERROR:", str(error))


print("=" * 75)
print("SHOPSPHERE - MULTI-AGENT API INTEGRATION TESTING")
print("=" * 75)


# TEST 1: General greeting

run_test(
    name="General Greeting",
    query="Hello, how can you help me?",
    expected_route="GENERAL"
)


# TEST 2: Order tracking

run_test(
    name="Order Tracking",
    query="What is the delivery status of order ORD-1004?",
    expected_route="ORDER",
    expected_keywords=[
        "ORD-1004",
        "In Transit"
    ]
)


# TEST 3: Product information

run_test(
    name="Product Information",
    query="What is the price of the Noise Smartwatch?",
    expected_route="ORDER",
    expected_keywords=[
        "Noise Smartwatch",
        "2999"
    ]
)


# TEST 4: Shopping cart

run_test(
    name="Shopping Cart Retrieval",
    query="Show my shopping cart and its total value.",
    expected_route="ORDER",
    expected_keywords=[
        "11693"
    ]
)


# TEST 5: FAQ RAG

run_test(
    name="Return Policy FAQ",
    query="What is your standard return policy?",
    expected_route="SUPPORT",
    expected_keywords=[
        "7",
        "days"
    ]
)


# TEST 6: Support ticket retrieval

run_test(
    name="Support Ticket Retrieval",
    query="Show my existing customer support tickets.",
    expected_route="SUPPORT",
    expected_keywords=[
        "TKT-"
    ]
)


# TEST 7: Combined order and support query

run_test(
    name="Combined Order and Support Query",
    query=(
        "What is the delivery status of order ORD-1004 "
        "and what is your standard return policy?"
    ),
    expected_route="BOTH",
    expected_keywords=[
        "ORD-1004",
        "In Transit",
        "7",
        "days"
    ]
)


# TEST 8: Ambiguous request

run_test(
    name="Ambiguous Customer Request",
    query="I need something done with it.",
    expected_route="CLARIFY"
)


# TEST 9: Invalid customer

run_test(
    name="Invalid Customer Rejection",
    query="Show my orders.",
    expected_route=None,
    customer_id="CUST-999",
    expected_success=False
)


# FINAL SUMMARY

total = len(results)

passed = sum(
    1 for _, status in results if status
)

failed = total - passed

success_rate = passed / total * 100

print("\n" + "=" * 75)
print("FINAL MULTI-AGENT INTEGRATION TEST SUMMARY")
print("=" * 75)

for name, status in results:

    print(
        f"[{'PASS' if status else 'FAIL'}] {name}"
    )

print("-" * 75)

print("Total Tests:", total)
print("Passed Tests:", passed)
print("Failed Tests:", failed)
print(f"Success Rate: {success_rate:.2f}%")

if failed == 0:

    print("RESULT: ALL MULTI-AGENT API TESTS PASSED")

else:

    print("RESULT: SOME TESTS REQUIRE ATTENTION")

print("=" * 75)

raise SystemExit(0 if failed == 0 else 1)
