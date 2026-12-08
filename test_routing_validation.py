
from pydantic import ValidationError
from agents.managing_agent import RoutingDecision

test_cases = [
    (
        "Valid ORDER",
        {
            "route": "ORDER",
            "reason": "Order tracking",
            "order_query": "Track order ORD-1004"
        },
        True
    ),
    (
        "Valid SUPPORT",
        {
            "route": "SUPPORT",
            "reason": "Return policy enquiry",
            "support_query": "Explain return policy"
        },
        True
    ),
    (
        "Valid BOTH",
        {
            "route": "BOTH",
            "reason": "Combined request",
            "order_query": "Track order ORD-1004",
            "support_query": "Explain return policy"
        },
        True
    ),
    (
        "Valid GENERAL",
        {
            "route": "GENERAL",
            "reason": "Greeting",
            "direct_response": "Welcome to ShopSphere!"
        },
        True
    ),
    (
        "Valid CLARIFY",
        {
            "route": "CLARIFY",
            "reason": "Ambiguous request",
            "direct_response": "Please provide more details."
        },
        True
    ),
    (
        "Invalid ORDER - Missing query",
        {
            "route": "ORDER",
            "reason": "Order tracking"
        },
        False
    ),
    (
        "Invalid SUPPORT - Extra order query",
        {
            "route": "SUPPORT",
            "reason": "Complaint registration",
            "order_query": "Track order",
            "support_query": "Register complaint"
        },
        False
    ),
    (
        "Invalid BOTH - Duplicate queries",
        {
            "route": "BOTH",
            "reason": "Combined request",
            "order_query": "Register complaint",
            "support_query": "Register complaint"
        },
        False
    ),
    (
        "Invalid GENERAL - Missing response",
        {
            "route": "GENERAL",
            "reason": "Greeting"
        },
        False
    ),
    (
        "Invalid routing category",
        {
            "route": "UNKNOWN",
            "reason": "Invalid route"
        },
        False
    ),
    (
        "Invalid empty reason",
        {
            "route": "ORDER",
            "reason": " ",
            "order_query": "Track order"
        },
        False
    ),
    (
        "Invalid BOTH - Missing support query",
        {
            "route": "BOTH",
            "reason": "Combined request",
            "order_query": "Track order"
        },
        False
    )
]

passed = 0
failed = 0

print("\n" + "=" * 70)
print("SHOPSPHERE - ROUTING VALIDATION TEST")
print("=" * 70)

for index, (name, data, expected_valid) in enumerate(
    test_cases, start=1
):
    try:
        decision = RoutingDecision(**data)
        actual_valid = True

    except ValidationError:
        actual_valid = False

    status = (
        "PASSED"
        if actual_valid == expected_valid
        else "FAILED"
    )

    if status == "PASSED":
        passed += 1
    else:
        failed += 1

    expected = "ACCEPTED" if expected_valid else "REJECTED"
    actual = "ACCEPTED" if actual_valid else "REJECTED"

    print(f"\nTest {index}: {name}")
    print(f"Expected : {expected}")
    print(f"Actual   : {actual}")
    print(f"Result   : {status}")

print("\n" + "=" * 70)
print("FINAL ROUTING VALIDATION REPORT")
print("=" * 70)
print(f"Total Tests  : {len(test_cases)}")
print(f"Passed       : {passed}")
print(f"Failed       : {failed}")
print(f"Success Rate : {passed / len(test_cases) * 100:.2f}%")
print("=" * 70)

if failed == 0:
    print("ALL ROUTING VALIDATION TESTS PASSED SUCCESSFULLY.")
else:
    print("VALIDATION TEST FAILED. REVIEW REQUIRED.")

raise SystemExit(1 if failed else 0)
