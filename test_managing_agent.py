
from agents.managing_agent import classify_customer_query

test_cases = [
    {
        "name": "Combined Order and Support Query",
        "query": "Track my order ORD-1004 and explain your return policy.",
        "expected": "BOTH"
    },
    {
        "name": "Order Tracking",
        "query": "What is the current status of my order ORD-1004?",
        "expected": "ORDER"
    },
    {
        "name": "Product Search",
        "query": "Show me all Samsung products with their prices and available stock.",
        "expected": "ORDER"
    },
    {
        "name": "Add to Shopping Cart",
        "query": "Please add 2 Noise Smartwatches to my shopping cart.",
        "expected": "ORDER"
    },
    {
        "name": "FAQ Policy",
        "query": "What is your return policy and how long does it take to receive a refund?",
        "expected": "SUPPORT"
    }
]

passed = 0
failed = 0
results = []

print("\n" + "=" * 65)
print("SHOPSPHERE - MANAGING AGENT REGRESSION TEST")
print("=" * 65)

for index, test in enumerate(test_cases, start=1):

    print(f"\nTest {index}: {test['name']}")

    try:
        decision = classify_customer_query(test["query"])

        actual = decision.route
        expected = test["expected"]

        if expected == "ORDER":
            fields_valid = (
                bool(decision.order_query.strip())
                and not decision.support_query.strip()
                and not decision.direct_response.strip()
            )

        elif expected == "SUPPORT":
            fields_valid = (
                bool(decision.support_query.strip())
                and not decision.order_query.strip()
                and not decision.direct_response.strip()
            )

        elif expected == "BOTH":
            fields_valid = (
                bool(decision.order_query.strip())
                and bool(decision.support_query.strip())
                and not decision.direct_response.strip()
            )

        else:
            fields_valid = False

        if actual == expected and fields_valid:
            status = "PASSED"
            passed += 1
        else:
            status = "FAILED"
            failed += 1

        results.append({
            "test": test["name"],
            "expected": expected,
            "actual": actual,
            "status": status
        })

        print(decision.model_dump_json(indent=4))
        print(f"Result: {status}")

    except Exception as error:
        failed += 1

        results.append({
            "test": test["name"],
            "expected": test["expected"],
            "actual": "ERROR",
            "status": "FAILED"
        })

        print(f"Error: {error}")

print("\n" + "=" * 65)
print("FINAL REGRESSION TEST REPORT")
print("=" * 65)

for result in results:
    print(
        f"{result['test']} | "
        f"Expected: {result['expected']} | "
        f"Actual: {result['actual']} | "
        f"{result['status']}"
    )

print("-" * 65)
print(f"Total Tests : {len(test_cases)}")
print(f"Passed      : {passed}")
print(f"Failed      : {failed}")
print(f"Success Rate: {passed / len(test_cases) * 100:.2f}%")
print("=" * 65)

if failed == 0:
    print("ALL REGRESSION TESTS PASSED SUCCESSFULLY.")
else:
    print("REGRESSION TEST FAILED. REVIEW REQUIRED.")
