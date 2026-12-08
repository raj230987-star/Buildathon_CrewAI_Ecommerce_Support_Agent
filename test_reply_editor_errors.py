
from unittest.mock import patch, MagicMock
from agents.reply_editor_agent import run_reply_editor


def run_tests():

    passed = 0
    failed = 0

    def check(test_name, condition, response):
        nonlocal passed, failed

        print("\n" + "=" * 70)
        print("TEST:", test_name)
        print("Response:", response)

        if condition:
            passed += 1
            print("RESULT: PASSED")
        else:
            failed += 1
            print("RESULT: FAILED")

    # TEST 1: Empty customer query
    response = run_reply_editor(
        customer_query=""
    )

    check(
        "Empty Customer Query",
        response == "Please enter your question.",
        response
    )

    # TEST 2: Missing specialist responses
    response = run_reply_editor(
        customer_query="Track my order."
    )

    check(
        "Missing Specialist Responses",
        "could not retrieve" in response.lower(),
        response
    )

    # TEST 3: Simulated API connection failure
    with patch(
        "agents.reply_editor_agent.Crew.kickoff",
        side_effect=ConnectionError("Simulated API failure")
    ):
        response = run_reply_editor(
            customer_query="Track my order ORD-1004.",
            order_response="Order status: In Transit."
        )

        check(
            "API Connection Failure",
            "could not prepare" in response.lower()
            and "Simulated API failure" not in response,
            response
        )

    # TEST 4: Simulated API timeout
    with patch(
        "agents.reply_editor_agent.Crew.kickoff",
        side_effect=TimeoutError("Simulated timeout")
    ):
        response = run_reply_editor(
            customer_query="Show my shopping cart.",
            order_response="Cart total: INR 7596."
        )

        check(
            "API Timeout",
            "could not prepare" in response.lower()
            and "Simulated timeout" not in response,
            response
        )

    # TEST 5: Empty LLM response
    mock_result = MagicMock()
    mock_result.raw = ""

    with patch(
        "agents.reply_editor_agent.Crew.kickoff",
        return_value=mock_result
    ):
        response = run_reply_editor(
            customer_query="Explain your return policy.",
            support_response="Return period: 7 days."
        )

        check(
            "Empty LLM Response",
            "could not prepare" in response.lower(),
            response
        )

    # TEST 6: Agent initialization failure
    with patch(
        "agents.reply_editor_agent.create_reply_editor_agent",
        side_effect=RuntimeError("Initialization failed")
    ):
        response = run_reply_editor(
            customer_query="Track my order.",
            order_response="Order status: In Transit."
        )

        check(
            "Agent Initialization Failure",
            "could not prepare" in response.lower()
            and "Initialization failed" not in response,
            response
        )

    # FINAL REPORT
    total = passed + failed
    percentage = (passed / total) * 100

    print("\n" + "=" * 70)
    print("REPLY EDITOR - ERROR HANDLING TEST REPORT")
    print("=" * 70)

    print("Total Tests :", total)
    print("Passed      :", passed)
    print("Failed      :", failed)
    print(f"Success Rate: {percentage:.2f}%")

    if failed == 0:
        print("\nALL ERROR HANDLING TESTS PASSED.")
    else:
        print("\nSOME TESTS REQUIRE CORRECTION.")

    print("=" * 70)

    raise SystemExit(0 if failed == 0 else 1)


if __name__ == "__main__":
    run_tests()
