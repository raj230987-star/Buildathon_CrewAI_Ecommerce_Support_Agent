
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

from agents.managing_agent import classify_customer_query
from agents.order_agent import run_order_agent
from agents.support_agent import run_support_agent
from agents.reply_editor_agent import run_reply_editor


load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
CUSTOMER_FILE = BASE_DIR / "data" / "customers.xlsx"


def validate_customer(customer_id: str) -> dict:
    """Validate an active customer in the demo database."""

    customer_id = customer_id.strip().upper()

    if not customer_id:
        return {
            "success": False,
            "message": "Please provide your customer ID."
        }

    try:
        customers = pd.read_excel(
            CUSTOMER_FILE,
            keep_default_na=False
        )

        matching = customers[
            (customers["customer_id"] == customer_id)
            & (
                customers["status"]
                .astype(str)
                .str.lower() == "active"
            )
        ]

        if matching.empty:
            return {
                "success": False,
                "message": "Invalid or inactive customer ID."
            }

        customer = matching.iloc[0]

        return {
            "success": True,
            "customer_id": customer_id,
            "customer_name": str(customer["customer_name"])
        }

    except Exception as error:
        print("Customer validation error:", type(error).__name__)

        return {
            "success": False,
            "message": (
                "Customer information is temporarily unavailable."
            )
        }


def run_multi_agent_system(
    customer_id: str,
    customer_query: str
) -> dict:
    """Coordinate the ShopSphere multi-agent system."""

    customer_id = customer_id.strip().upper()
    customer_query = customer_query.strip()

    result = {
        "success": False,
        "customer_id": customer_id,
        "customer_query": customer_query,
        "route": "",
        "agents_used": [],
        "partial_failure": False,
        "response": ""
    }

    # STEP 1: Validate customer query
    if not customer_query:
        result["response"] = "Please enter your question."
        return result

    # STEP 2: Validate customer
    customer = validate_customer(customer_id)

    if not customer["success"]:
        result["response"] = customer["message"]
        return result

    # STEP 3: Managing Agent routing
    try:
        result["agents_used"].append("Managing Agent")

        decision = classify_customer_query(customer_query)

        result["route"] = decision.route

    except Exception as error:
        print("Routing error:", type(error).__name__)

        result["response"] = (
            "I could not safely process your request. "
            "Please try again."
        )

        return result

    # STEP 4: Handle direct responses
    if decision.route in ("GENERAL", "CLARIFY"):

        result["success"] = True
        result["response"] = decision.direct_response

        return result

    # STEP 5: Prepare specialist responses
    order_response = ""
    support_response = ""
    specialist_errors = []

    # For combined requests, require separate submissions
    # when a database-changing action may be involved.
    # This is a conservative demo safeguard, not a complete
    # transaction authorization mechanism.

    action_words = (
        "add", "remove", "create", "register",
        "cancel", "escalate", "send", "submit",
        "request a refund", "request a return",
        "replace", "update", "purchase"
    )

    if decision.route == "BOTH":

        combined_query = " ".join([
            customer_query,
            decision.order_query,
            decision.support_query
        ]).lower()

        if any(word in combined_query for word in action_words):

            result["route"] = "CLARIFY"
            result["success"] = True

            result["response"] = (
                "Your request contains multiple services "
                "and may involve a transaction. "
                "Please submit each action separately "
                "so it can be processed safely."
            )

            return result

    # STEP 6: Execute Order Agent
    if decision.route in ("ORDER", "BOTH"):

        try:
            result["agents_used"].append("Order Agent")

            order_response = run_order_agent(
                customer_id=customer_id,
                customer_query=decision.order_query
            )

            if not order_response or not order_response.strip():
                raise ValueError("Empty Order Agent response")

        except Exception as error:
            print("Order Agent error:", type(error).__name__)

            order_response = ""
            specialist_errors.append("Order Agent")

    # STEP 7: Execute Support Agent
    if decision.route in ("SUPPORT", "BOTH"):

        try:
            result["agents_used"].append("Support Agent")

            support_response = run_support_agent(
                customer_id=customer_id,
                customer_query=decision.support_query
            )

            if not support_response or not support_response.strip():
                raise ValueError("Empty Support Agent response")

        except Exception as error:
            print("Support Agent error:", type(error).__name__)

            support_response = ""
            specialist_errors.append("Support Agent")

    # STEP 8: Handle complete specialist failure
    if not order_response and not support_response:

        result["response"] = (
            "I could not retrieve the required information. "
            "If you requested an action, please check its "
            "current status before trying again."
        )

        return result

    # STEP 9: Generate final customer response
    try:
        result["agents_used"].append("Reply Editor Agent")

        final_response = run_reply_editor(
            customer_query=customer_query,
            order_response=order_response,
            support_response=support_response
        )

        if not final_response or not final_response.strip():
            raise ValueError("Empty final response")

        if final_response.startswith(
            "I could not prepare the final response."
        ):
            result["response"] = final_response
            return result

        # STEP 10: Handle partial specialist failure
        if specialist_errors:

            result["partial_failure"] = True

            final_response += (
                "\n\n**Please note:** Some requested information "
                "could not be retrieved. If you requested an "
                "action, verify its current status before retrying."
            )

        result["success"] = not specialist_errors
        result["response"] = final_response

        return result

    except Exception as error:
        print("Final response error:", type(error).__name__)

        result["response"] = (
            "I could not prepare the final response. "
            "Please verify the status of any requested action "
            "before trying again."
        )

        return result


if __name__ == "__main__":

    import json

    print("\n" + "=" * 70)
    print("SHOPSPHERE - MULTI-AGENT SYSTEM")
    print("=" * 70)

    result = run_multi_agent_system(
        customer_id="CUST-004",
        customer_query=(
            "Track my order ORD-1004 "
            "and explain your return policy."
        )
    )

    print("\n" + "=" * 70)
    print("MULTI-AGENT EXECUTION RESULT")
    print("=" * 70)

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )

    print("\n" + "=" * 70)
    print("FINAL CUSTOMER RESPONSE")
    print("=" * 70)

    print(result["response"])
