
import sys
import time
import subprocess

from pathlib import Path

from frontend import api_client as api
from frontend import config


# =====================================================
# TEST RESULT STORAGE
# =====================================================

results = []

start_time = time.time()


def run_test(name, test_function):

    try:

        passed = bool(test_function())

        results.append((name, passed))

        status = "PASS" if passed else "FAIL"

        print(f"[{status}] {name}")

    except Exception as error:

        results.append((name, False))

        print(f"[FAIL] {name}: {error}")


# =====================================================
# TEST HEADER
# =====================================================

print("=" * 65)
print("SHOPSPHERE - FRONTEND API INTEGRATION TEST")
print("=" * 65)


# =====================================================
# SECTION 1 - CONFIGURATION AND CONNECTIVITY
# =====================================================

print("\nSECTION 1: CONFIGURATION AND CONNECTIVITY")

run_test(
    "Application name",
    lambda: config.APP_NAME == "ShopSphere"
)

run_test(
    "API base URL",
    lambda: config.API_BASE_URL == "http://127.0.0.1:8000"
)

run_test(
    "Demo mode enabled",
    lambda: config.DEMO_MODE is True
)

run_test(
    "Backend connectivity",
    lambda: api.is_backend_online() is True
)

run_test(
    "Backend health status",
    lambda: api.check_backend_health().get("status") == "healthy"
)

run_test(
    "Email dry-run mode",
    lambda: api.check_backend_health().get("email_mode") == "dry_run"
)

run_test(
    "API root endpoint",
    lambda: api.get_api_info().get("success") is True
)


# =====================================================
# SECTION 2 - PRODUCTS AND CUSTOMERS
# =====================================================

print("\nSECTION 2: PRODUCTS AND CUSTOMERS")

run_test(
    "Product catalogue - 20 products",
    lambda: api.get_products().get("total_products") == 20
)

run_test(
    "Specific product lookup",
    lambda: api.get_product("PROD-004").get("success") is True
)

run_test(
    "Samsung product search",
    lambda: api.search_products("Samsung").get("total_products") == 3
)

run_test(
    "Invalid product rejection",
    lambda: api.get_product("PROD-999").get("success") is False
)

run_test(
    "Valid customer lookup",
    lambda: api.get_customer("CUST-004").get("success") is True
)

run_test(
    "Invalid customer rejection",
    lambda: api.get_customer("CUST-999").get("success") is False
)

run_test(
    "Available customers - 10 customers",
    lambda: api.get_available_customers().get("total_customers") == 10
)


# =====================================================
# SECTION 3 - ORDERS AND SHOPPING CART
# =====================================================

print("\nSECTION 3: ORDERS AND SHOPPING CART")

run_test(
    "Customer order retrieval",
    lambda: api.get_orders("CUST-004").get("total_orders") == 2
)

run_test(
    "Specific order retrieval",
    lambda: api.get_order(
        "CUST-004", "ORD-1004"
    ).get("success") is True
)

run_test(
    "Order tracking status",
    lambda: api.track_order(
        "CUST-004", "ORD-1004"
    ).get("order_status") == "In Transit"
)

run_test(
    "Order tracking ID",
    lambda: api.track_order(
        "CUST-004", "ORD-1004"
    ).get("tracking_id") == "TRK-2004"
)

run_test(
    "Cross-customer order protection",
    lambda: api.get_order(
        "CUST-002", "ORD-1004"
    ).get("success") is False
)

run_test(
    "Shopping cart retrieval",
    lambda: api.get_cart("CUST-004").get("success") is True
)

run_test(
    "Shopping cart total value",
    lambda: float(
        api.get_cart("CUST-004").get("cart_total", 0)
    ) == 15192
)

run_test(
    "Empty shopping cart",
    lambda: api.get_cart("CUST-010").get("items") == []
)

run_test(
    "Invalid cart quantity rejection",
    lambda: api.add_to_cart(
        "CUST-004", "PROD-004", 0
    ).get("success") is False
)


# =====================================================
# SECTION 4 - FAQ AND SUPPORT TICKETS
# =====================================================

print("\nSECTION 4: FAQ AND SUPPORT TICKETS")

run_test(
    "FAQ search function available",
    lambda: callable(api.search_faq)
)

run_test(
    "Empty FAQ query rejection",
    lambda: api.search_faq("").get("success") is False
)

run_test(
    "Customer support tickets",
    lambda: api.get_tickets("CUST-004").get("total_tickets") == 3
)

run_test(
    "Specific support ticket retrieval",
    lambda: api.get_ticket(
        "CUST-004", "TKT-9252F527B6FA"
    ).get("success") is True
)

run_test(
    "Cross-customer ticket protection",
    lambda: api.get_ticket(
        "CUST-002", "TKT-9252F527B6FA"
    ).get("success") is False
)

run_test(
    "Customer with no support tickets",
    lambda: api.get_tickets("CUST-010").get("total_tickets") == 0
)

run_test(
    "Ticket creation function available",
    lambda: callable(api.create_ticket)
)

run_test(
    "Email escalation function available",
    lambda: callable(api.escalate_ticket)
)


# =====================================================
# SECTION 5 - RETURNS AND REFUNDS
# =====================================================

print("\nSECTION 5: RETURNS AND REFUNDS")

run_test(
    "Customer return retrieval",
    lambda: api.get_returns("CUST-004").get("total_returns") == 1
)

run_test(
    "Approved refund amount",
    lambda: api.get_return(
        "CUST-004", "RET-AA8CF1953F86"
    ).get("return_request", {}).get("refund_amount") == 2499
)

run_test(
    "New refund request persistence",
    lambda: api.get_return(
        "CUST-002", "RET-DF25FB7C712E"
    ).get("return_request", {}).get("status") == "Requested"
)

run_test(
    "Replacement request verification",
    lambda: api.get_return(
        "CUST-005", "RET-34DDFE4B2170"
    ).get("return_request", {}).get("request_type") == "Replacement"
)

run_test(
    "Cross-customer return protection",
    lambda: api.get_return(
        "CUST-002", "RET-AA8CF1953F86"
    ).get("success") is False
)

run_test(
    "Customer with no returns",
    lambda: api.get_returns("CUST-010").get("total_returns") == 0
)

run_test(
    "Invalid return quantity rejection",
    lambda: api.create_return(
        "CUST-004",
        "ORD-1014",
        0,
        "Test validation",
        "Refund"
    ).get("success") is False
)


# =====================================================
# SECTION 6 - AI CHAT AND VOICE
# =====================================================

print("\nSECTION 6: AI CHAT AND VOICE")

run_test(
    "AI chat function available",
    lambda: callable(api.send_chat_message)
)

run_test(
    "Empty chat message rejection",
    lambda: api.send_chat_message(
        "CUST-004", ""
    ).get("success") is False
)

run_test(
    "Maximum chat message length",
    lambda: api.send_chat_message(
        "CUST-004", "A" * 5001
    ).get("success") is False
)

run_test(
    "Voice transcription function available",
    lambda: callable(api.transcribe_audio)
)

run_test(
    "Voice order ID normalization",
    lambda: api.normalize_voice_query(
        "Track order ORD 1004"
    ) == "Track order ORD-1004"
)

run_test(
    "Multiple ID normalization",
    lambda: api.normalize_voice_query(
        "cust004 ord1004 prod004"
    ) == "CUST-004 ORD-1004 PROD-004"
)

run_test(
    "Empty audio rejection",
    lambda: api.transcribe_audio(
        b""
    ).get("success") is False
)

run_test(
    "Unsupported audio format rejection",
    lambda: api.transcribe_audio(
        b"test", "sample.txt"
    ).get("success") is False
)


# =====================================================
# SECTION 7 - SECURITY AND CLEANUP
# =====================================================

print("\nSECTION 7: SECURITY AND CLEANUP")


def is_git_ignored(path):

    result = subprocess.run(
        ["git", "check-ignore", "--quiet", path],
        capture_output=True
    )

    return result.returncode == 0


run_test(
    "Environment credentials protected",
    lambda: is_git_ignored(".env")
)

run_test(
    "Virtual environment protected",
    lambda: is_git_ignored("venv/")
)

run_test(
    "Shopping cart database protected",
    lambda: is_git_ignored("data/carts.xlsx")
)

run_test(
    "Support ticket database protected",
    lambda: is_git_ignored("data/tickets.xlsx")
)

run_test(
    "Return database protected",
    lambda: is_git_ignored("data/returns.xlsx")
)

run_test(
    "Audio storage directory protected",
    lambda: is_git_ignored("assets/audio/")
)

run_test(
    "Temporary voice recording removed",
    lambda: not any(Path(".").glob("voice_test.*"))
)


# =====================================================
# FINAL TEST SUMMARY
# =====================================================

total = len(results)

passed = sum(
    1 for _, status in results if status
)

failed = total - passed

percentage = (
    passed / total * 100 if total else 0
)

elapsed = time.time() - start_time


print("\n" + "=" * 65)
print("FINAL FRONTEND API INTEGRATION TEST SUMMARY")
print("=" * 65)

print(f"Total tests       : {total}")
print(f"Passed tests      : {passed}")
print(f"Failed tests      : {failed}")
print(f"Success rate      : {percentage:.2f}%")
print(f"Execution time    : {elapsed:.2f} seconds")


if failed == 0:

    print("\nFRONTEND API CLIENT: ALL TESTS PASSED")

else:

    print("\nFAILED TESTS:")

    for name, status in results:

        if not status:

            print(f" - {name}")


print("=" * 65)

sys.exit(0 if failed == 0 else 1)
