
from unittest.mock import patch
from types import SimpleNamespace
from agents.managing_agent import classify_customer_query

test_cases = [
    {
        "name": "Simulated API connection failure",
        "exception": ConnectionError(
            "Simulated connection failure"
        )
    },
    {
        "name": "Simulated API timeout",
        "exception": TimeoutError(
            "Simulated API timeout"
        )
    },
    {
        "name": "Invalid JSON response",
        "response": SimpleNamespace(
            pydantic=None,
            raw="This is not valid JSON"
        )
    },
    {
        "name": "Invalid routing category",
        "response": SimpleNamespace(
            pydantic=None,
            raw='{"route":"UNKNOWN","reason":"Invalid route"}'
        )
    },
    {
        "name": "Missing required routing fields",
        "response": SimpleNamespace(
            pydantic=None,
            raw='{"route":"ORDER","reason":"Order tracking"}'
        )
    }
]

passed = 0
failed = 0

print("\n" + "=" * 70)
print("SHOPSPHERE - ROUTING ERROR HANDLING TEST")
print("=" * 70)

for index, test in enumerate(test_cases, start=1):

    print(f"\nTest {index}: {test['name']}")

    try:
        with patch(
            "agents.managing_agent.Crew.kickoff"
        ) as mock_kickoff:

            if "exception" in test:
                mock_kickoff.side_effect = test["exception"]
            else:
                mock_kickoff.return_value = test["response"]

            decision = classify_customer_query(
                "Track my order ORD-1004."
            )

            safe_response = (
                decision.route == "CLARIFY"
                and not decision.order_query
                and not decision.support_query
                and bool(decision.direct_response.strip())
                and mock_kickoff.call_count == 1
            )

        if safe_response:
            passed += 1
        else:
            failed += 1

        print(decision.model_dump_json(indent=4))
        print("Expected Route : CLARIFY")
        print(f"Actual Route   : {decision.route}")
        print(f"Safe Response  : {safe_response}")
        print(
            f"Result         : "
            f"{'PASSED' if safe_response else 'FAILED'}"
        )

    except Exception as error:
        failed += 1
        print(f"Unhandled Error: {type(error).__name__}")
        print("Result: FAILED")

print("\n" + "=" * 70)
print("FINAL ERROR HANDLING TEST REPORT")
print("=" * 70)
print(f"Total Tests  : {len(test_cases)}")
print(f"Passed       : {passed}")
print(f"Failed       : {failed}")
print(f"Success Rate : {passed / len(test_cases) * 100:.2f}%")
print("=" * 70)

if failed == 0:
    print("ALL ERROR HANDLING TESTS PASSED SUCCESSFULLY.")
else:
    print("ERROR HANDLING TEST FAILED. REVIEW REQUIRED.")

raise SystemExit(1 if failed else 0)
