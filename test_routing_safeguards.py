
from agents.managing_agent import classify_customer_query

test_cases = [
    {
        "name": "Preserve cart restriction",
        "query": (
            "Show me the price and stock of Noise Smartwatch. "
            "Do not add it to my shopping cart."
        ),
        "expected_route": "ORDER"
    },
    {
        "name": "Preserve email restriction",
        "query": (
            "Register a complaint for order ORD-1014 "
            "because my Anker Power Bank was damaged. "
            "Set priority to High. Do not escalate by email."
        ),
        "expected_route": "SUPPORT"
    },
    {
        "name": "Preserve conditional request",
        "query": (
            "Add 2 Noise Smartwatches to my cart "
            "only if the unit price is below INR 3000."
        ),
        "expected_route": "ORDER"
    },
    {
        "name": "Preserve refund restriction",
        "query": (
            "Explain the return policy for order ORD-1001. "
            "Do not create a return or refund request."
        ),
        "expected_route": "SUPPORT"
    }
]

passed = 0
failed = 0

print("\n" + "=" * 70)
print("SHOPSPHERE - CUSTOMER INTENT PRESERVATION TEST")
print("=" * 70)

for index, test in enumerate(test_cases, start=1):

    print(f"\nTest {index}: {test['name']}")

    try:
        decision = classify_customer_query(test["query"])

        if decision.route == "ORDER":
            actual_query = decision.order_query

        elif decision.route == "SUPPORT":
            actual_query = decision.support_query

        else:
            actual_query = ""

        route_valid = (
            decision.route == test["expected_route"]
        )

        intent_preserved = (
            actual_query == test["query"].strip()
        )

        success = route_valid and intent_preserved

        if success:
            passed += 1
        else:
            failed += 1

        print(decision.model_dump_json(indent=4))
        print(f"Expected Route   : {test['expected_route']}")
        print(f"Actual Route     : {decision.route}")
        print(f"Intent Preserved : {intent_preserved}")
        print(f"Result           : {'PASSED' if success else 'FAILED'}")

    except Exception as error:
        failed += 1
        print(f"Error: {type(error).__name__}")
        print("Result: FAILED")

print("\n" + "=" * 70)
print("FINAL CUSTOMER INTENT PRESERVATION REPORT")
print("=" * 70)
print(f"Total Tests  : {len(test_cases)}")
print(f"Passed       : {passed}")
print(f"Failed       : {failed}")
print(f"Success Rate : {passed / len(test_cases) * 100:.2f}%")
print("=" * 70)

if failed == 0:
    print("ALL INTENT PRESERVATION TESTS PASSED SUCCESSFULLY.")
else:
    print("INTENT PRESERVATION TEST FAILED. REVIEW REQUIRED.")

raise SystemExit(1 if failed else 0)
