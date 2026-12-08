
# =====================================================
# SHOPSPHERE - FRONTEND SESSION STATE TESTING
# =====================================================

import sys
import time

from streamlit.testing.v1 import AppTest


results = []

start_time = time.time()


# =====================================================
# 1. TEST APPLICATION
# =====================================================

TEST_APP = """
import streamlit as st

from frontend import session_state as ss

ss.initialize_session_state()

st.write("Session State Test Application")
"""


app = AppTest.from_string(
    TEST_APP,
    default_timeout=30
)

app.run()


# =====================================================
# 2. TEST EXECUTION HELPER
# =====================================================

def run_test(name, condition):

    try:

        passed = bool(condition())

        results.append((name, passed))

        status = "PASS" if passed else "FAIL"

        print(f"[{status}] {name}")

    except Exception as error:

        results.append((name, False))

        print(f"[FAIL] {name}: {error}")


def execute_session_code(code):

    app.session_state["test_code"] = code

    app.run()

    if len(app.exception):

        raise RuntimeError(
            str(app.exception[0].message)
        )

    return app.session_state["test_result"]


# =====================================================
# 3. SESSION TEST APPLICATION
# =====================================================

SESSION_TEST_APP = """
import streamlit as st

from frontend import session_state as ss

ss.initialize_session_state()

if "test_code" in st.session_state:

    namespace = {
        "ss": ss,
        "st": st
    }

    exec(
        st.session_state["test_code"],
        namespace
    )

    st.session_state["test_result"] = (
        namespace.get("result")
    )

st.write("Session State Testing")
"""


app = AppTest.from_string(
    SESSION_TEST_APP,
    default_timeout=30
)

app.run()


print("=" * 65)
print("SHOPSPHERE - FRONTEND SESSION STATE TEST")
print("=" * 65)


# =====================================================
# SECTION 1 - SESSION INITIALIZATION
# =====================================================

print("\nSECTION 1: SESSION INITIALIZATION")

run_test(
    "Application initialized without exceptions",
    lambda: len(app.exception) == 0
)

run_test(
    "Default customer ID",
    lambda: app.session_state["customer_id"]
    == "CUST-004"
)

run_test(
    "Default navigation page",
    lambda: app.session_state["current_page"]
    == "Dashboard"
)

run_test(
    "Unique session ID generated",
    lambda: len(
        app.session_state["session_id"]
    ) == 32
)

original_session_id = app.session_state[
    "session_id"
]

run_test(
    "Session ID persists across reruns",
    lambda: execute_session_code(
        "result = ss.initialize_session_state()"
    ) == original_session_id
)


# =====================================================
# SECTION 2 - CUSTOMER MANAGEMENT
# =====================================================

print("\nSECTION 2: CUSTOMER MANAGEMENT")

run_test(
    "Customer list initialization",
    lambda: execute_session_code(
        """
result = ss.set_customer_list([
    {
        "customer_id": "CUST-004",
        "customer_name": "Meena Ravi"
    },
    {
        "customer_id": "CUST-001",
        "customer_name": "Arun Kumar"
    }
])
"""
    ) is True
)

run_test(
    "Default customer name assigned",
    lambda: app.session_state["customer_name"]
    == "Meena Ravi"
)

run_test(
    "Customer list contains two test customers",
    lambda: execute_session_code(
        "result = len(ss.get_customer_list())"
    ) == 2
)

run_test(
    "Invalid customer rejected",
    lambda: execute_session_code(
        "result = ss.set_active_customer('CUST-999')"
    ) is False
)

run_test(
    "Unavailable customer rejected",
    lambda: execute_session_code(
        "result = ss.set_active_customer('CUST-002')"
    ) is False
)


# =====================================================
# SECTION 3 - NAVIGATION MANAGEMENT
# =====================================================

print("\nSECTION 3: NAVIGATION MANAGEMENT")

run_test(
    "Ten customer navigation pages",
    lambda: execute_session_code(
        "result = len(ss.get_allowed_pages())"
    ) == 10
)

run_test(
    "Navigate to My Orders",
    lambda: execute_session_code(
        "result = ss.set_current_page('My Orders')"
    ) is True
)

run_test(
    "Selected navigation page retained",
    lambda: app.session_state["current_page"]
    == "My Orders"
)

run_test(
    "Invalid navigation rejected",
    lambda: execute_session_code(
        "result = ss.set_current_page('Invalid Page')"
    ) is False
)

run_test(
    "Admin navigation disabled",
    lambda: execute_session_code(
        "result = ss.set_current_page('Admin Dashboard')"
    ) is False
)


# =====================================================
# SECTION 4 - CHAT HISTORY AND VOICE STATE
# =====================================================

print("\nSECTION 4: CHAT HISTORY AND VOICE STATE")

run_test(
    "Default AI welcome message",
    lambda: execute_session_code(
        "result = len(ss.get_chat_history())"
    ) == 1
)

run_test(
    "Add customer chat message",
    lambda: execute_session_code(
        """
result = ss.add_chat_message(
    "user",
    "Track my order ORD-1004."
)
"""
    ) is True
)

run_test(
    "Add assistant response",
    lambda: execute_session_code(
        """
result = ss.add_chat_message(
    "assistant",
    "Your order is In Transit."
)
"""
    ) is True
)

run_test(
    "Customer chat history contains three messages",
    lambda: execute_session_code(
        "result = len(ss.get_chat_history())"
    ) == 3
)

run_test(
    "Invalid chat role rejected",
    lambda: execute_session_code(
        "result = ss.add_chat_message('system', 'Test')"
    ) is False
)

run_test(
    "Empty chat message rejected",
    lambda: execute_session_code(
        "result = ss.add_chat_message('user', '')"
    ) is False
)

run_test(
    "Voice transcript stored",
    lambda: execute_session_code(
        """
result = ss.set_voice_transcript(
    "Track order ORD-1004"
)
"""
    ) is True
)

run_test(
    "Voice transcript retrieved",
    lambda: execute_session_code(
        "result = ss.get_voice_transcript()"
    ) == "Track order ORD-1004"
)


# =====================================================
# SECTION 5 - CUSTOMER SWITCHING
# =====================================================

print("\nSECTION 5: CUSTOMER SWITCHING")

run_test(
    "Prepare customer-specific temporary state",
    lambda: execute_session_code(
        """
st.session_state.selected_order_id = "ORD-1004"
st.session_state.selected_product_id = "PROD-004"
st.session_state.selected_ticket_id = "TKT-TEST"
st.session_state.selected_return_id = "RET-TEST"
st.session_state.order_test_widget = "Old value"

result = True
"""
    ) is True
)

run_test(
    "Switch to CUST-001",
    lambda: execute_session_code(
        "result = ss.set_active_customer('CUST-001')"
    ) is True
)

run_test(
    "New customer name assigned",
    lambda: app.session_state["customer_name"]
    == "Arun Kumar"
)

run_test(
    "Customer switch returns to Dashboard",
    lambda: app.session_state["current_page"]
    == "Dashboard"
)

run_test(
    "Selected order cleared",
    lambda: app.session_state["selected_order_id"]
    == ""
)

run_test(
    "Selected product cleared",
    lambda: app.session_state["selected_product_id"]
    == ""
)

run_test(
    "Selected ticket cleared",
    lambda: app.session_state["selected_ticket_id"]
    == ""
)

run_test(
    "Selected return cleared",
    lambda: app.session_state["selected_return_id"]
    == ""
)

run_test(
    "Voice transcript cleared",
    lambda: app.session_state["voice_transcript"]
    == ""
)

run_test(
    "Customer-specific widget state cleared",
    lambda: execute_session_code(
        """
result = "order_test_widget" not in st.session_state
"""
    ) is True
)

run_test(
    "New customer has separate chat history",
    lambda: execute_session_code(
        "result = len(ss.get_chat_history())"
    ) == 1
)

run_test(
    "Add message for second customer",
    lambda: execute_session_code(
        """
result = ss.add_chat_message(
    "user",
    "Show my recent orders."
)
"""
    ) is True
)

run_test(
    "Switch back to CUST-004",
    lambda: execute_session_code(
        "result = ss.set_active_customer('CUST-004')"
    ) is True
)

run_test(
    "Original customer chat history restored",
    lambda: execute_session_code(
        "result = len(ss.get_chat_history())"
    ) == 3
)

run_test(
    "Original customer message preserved",
    lambda: execute_session_code(
        "result = ss.get_chat_history()[1]['content']"
    ) == "Track my order ORD-1004."
)

run_test(
    "Clear active customer chat history",
    lambda: execute_session_code(
        "result = ss.clear_chat_history()"
    ) is True
)

run_test(
    "Cleared chat contains welcome message only",
    lambda: execute_session_code(
        "result = len(ss.get_chat_history())"
    ) == 1
)

run_test(
    "Other customer chat history remains unchanged",
    lambda: execute_session_code(
        """
ss.set_active_customer("CUST-001")

result = len(ss.get_chat_history())
"""
    ) == 2
)


# =====================================================
# SECTION 6 - BACKEND STATUS MANAGEMENT
# =====================================================

print("\nSECTION 6: BACKEND STATUS MANAGEMENT")

run_test(
    "Healthy backend status accepted",
    lambda: execute_session_code(
        """
result = ss.update_backend_status({
    "success": True,
    "status": "healthy",
    "email_mode": "dry_run"
})
"""
    ) is True
)

run_test(
    "Dry-run email mode stored",
    lambda: app.session_state["email_mode"]
    == "dry_run"
)

run_test(
    "Offline backend status handled",
    lambda: execute_session_code(
        """
result = ss.update_backend_status({
    "success": False
})
"""
    ) is False
)

run_test(
    "Offline email mode reset",
    lambda: app.session_state["email_mode"]
    == "unknown"
)


# =====================================================
# SECTION 7 - FLASH NOTIFICATIONS
# =====================================================

print("\nSECTION 7: FLASH NOTIFICATIONS")

run_test(
    "Flash notification created",
    lambda: execute_session_code(
        """
result = ss.set_flash_message(
    "Test notification",
    "success"
)
"""
    ) is True
)

run_test(
    "Flash notification retrieved",
    lambda: execute_session_code(
        "result = ss.consume_flash_message()"
    ) == {
        "message": "Test notification",
        "type": "success"
    }
)

run_test(
    "Flash notification consumed only once",
    lambda: execute_session_code(
        "result = ss.consume_flash_message()"
    ) is None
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
    passed / total * 100
    if total else 0
)

elapsed = time.time() - start_time


print("\n" + "=" * 65)
print("FINAL SESSION STATE TEST SUMMARY")
print("=" * 65)

print(f"Total tests       : {total}")
print(f"Passed tests      : {passed}")
print(f"Failed tests      : {failed}")
print(f"Success rate      : {percentage:.2f}%")
print(f"Execution time    : {elapsed:.2f} seconds")

if failed == 0:

    print("\nSESSION STATE: ALL TESTS PASSED")

else:

    print("\nFAILED TESTS:")

    for name, status in results:

        if not status:

            print(f" - {name}")

print("=" * 65)

sys.exit(0 if failed == 0 else 1)
