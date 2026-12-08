
# =====================================================
# SHOPSPHERE - SESSION STATE MANAGEMENT
# =====================================================

from copy import deepcopy
from uuid import uuid4

import streamlit as st

from frontend.config import (
    DEFAULT_CUSTOMER_ID,
    CUSTOMER_IDS,
    NAVIGATION_ITEMS,
    ADMIN_ENABLED,
    ADMIN_PAGE_NAME,
    AI_WELCOME_MESSAGE
)


# =====================================================
# 1. SESSION DEFAULT VALUES
# =====================================================

SESSION_DEFAULTS = {
    "customer_id": DEFAULT_CUSTOMER_ID,
    "customer_name": "",
    "current_page": "Dashboard",
    "customer_list": [],
    "chat_histories": {},
    "voice_transcript": "",
    "selected_order_id": "",
    "selected_product_id": "",
    "selected_ticket_id": "",
    "selected_return_id": "",
    "backend_online": False,
    "email_mode": "unknown",
    "flash_message": None,
    "session_id": ""
}


# =====================================================
# 2. INITIALIZE SESSION STATE
# =====================================================

def initialize_session_state():

    for key, default_value in SESSION_DEFAULTS.items():

        if key not in st.session_state:

            st.session_state[key] = deepcopy(
                default_value
            )

    if not st.session_state.session_id:

        st.session_state.session_id = (
            uuid4().hex
        )

    return st.session_state.session_id


# =====================================================
# 3. AVAILABLE NAVIGATION PAGES
# =====================================================

def get_allowed_pages():

    pages = list(
        NAVIGATION_ITEMS.keys()
    )

    if ADMIN_ENABLED:

        pages.append(
            ADMIN_PAGE_NAME
        )

    return pages


# =====================================================
# 4. SET CURRENT PAGE
# =====================================================

def set_current_page(page_name):

    initialize_session_state()

    page_name = str(
        page_name or ""
    ).strip()

    if page_name not in get_allowed_pages():

        return False

    st.session_state.current_page = (
        page_name
    )

    return True


# =====================================================
# 5. GET CURRENT PAGE
# =====================================================

def get_current_page():

    initialize_session_state()

    page = st.session_state.current_page

    if page not in get_allowed_pages():

        st.session_state.current_page = (
            "Dashboard"
        )

    return st.session_state.current_page


# =====================================================
# 6. RESET CUSTOMER-SPECIFIC TEMPORARY STATE
# =====================================================

def reset_customer_context():

    initialize_session_state()

    reset_keys = [
        "voice_transcript",
        "selected_order_id",
        "selected_product_id",
        "selected_ticket_id",
        "selected_return_id",
        "flash_message"
    ]

    for key in reset_keys:

        st.session_state[key] = deepcopy(
            SESSION_DEFAULTS[key]
        )

    # Clear customer-specific widget values.
    # Future page widgets will use these prefixes.

    widget_prefixes = (
        "order_",
        "cart_",
        "ticket_",
        "return_",
        "tracking_",
        "product_",
        "voice_",
        "chat_input_",
        "faq_",
        "profile_"
    )

    protected_keys = set(
        SESSION_DEFAULTS.keys()
    )

    for key in list(st.session_state.keys()):

        if (
            key not in protected_keys
            and key.startswith(widget_prefixes)
        ):

            del st.session_state[key]


# =====================================================
# 7. SET ACTIVE CUSTOMER
# =====================================================

def set_active_customer(
    customer_id,
    customer_name=""
):

    initialize_session_state()

    customer_id = str(
        customer_id or ""
    ).strip().upper()

    customer_name = str(
        customer_name or ""
    ).strip()

    if customer_id not in CUSTOMER_IDS:

        return False

    # When API customer data is available,
    # validate against the retrieved list.

    available_customers = (
        st.session_state.customer_list
    )

    if available_customers:

        customer_record = next(
            (
                customer
                for customer in available_customers
                if customer.get("customer_id")
                == customer_id
            ),
            None
        )

        if customer_record is None:

            return False

        customer_name = customer_record.get(
            "customer_name",
            customer_name
        )

    previous_customer = (
        st.session_state.customer_id
    )

    if previous_customer != customer_id:

        reset_customer_context()

        st.session_state.current_page = (
            "Dashboard"
        )

    st.session_state.customer_id = (
        customer_id
    )

    st.session_state.customer_name = (
        customer_name
    )

    return True


# =====================================================
# 8. GET ACTIVE CUSTOMER
# =====================================================

def get_active_customer():

    initialize_session_state()

    return {
        "customer_id":
            st.session_state.customer_id,

        "customer_name":
            st.session_state.customer_name
    }


# =====================================================
# 9. STORE AVAILABLE CUSTOMERS
# =====================================================

def set_customer_list(customers):

    initialize_session_state()

    if not isinstance(customers, list):

        return False

    validated_customers = []

    seen_ids = set()

    for customer in customers:

        if not isinstance(customer, dict):

            continue

        customer_id = str(
            customer.get("customer_id") or ""
        ).strip().upper()

        customer_name = str(
            customer.get("customer_name") or ""
        ).strip()

        if (
            customer_id in CUSTOMER_IDS
            and customer_id not in seen_ids
            and customer_name
        ):

            validated_customers.append({
                "customer_id": customer_id,
                "customer_name": customer_name
            })

            seen_ids.add(customer_id)

    if not validated_customers:

        return False

    st.session_state.customer_list = (
        validated_customers
    )

    active_id = st.session_state.customer_id

    if active_id not in seen_ids:

        active_id = validated_customers[0][
            "customer_id"
        ]

    return set_active_customer(active_id)


# =====================================================
# 10. GET AVAILABLE CUSTOMERS
# =====================================================

def get_customer_list():

    initialize_session_state()

    return deepcopy(
        st.session_state.customer_list
    )


# =====================================================
# 11. CUSTOMER-SPECIFIC AI CHAT HISTORY
# =====================================================

def get_chat_history():

    initialize_session_state()

    customer_id = st.session_state.customer_id

    histories = st.session_state.chat_histories

    if customer_id not in histories:

        histories[customer_id] = [
            {
                "role": "assistant",
                "content": AI_WELCOME_MESSAGE
            }
        ]

    return deepcopy(
        histories[customer_id]
    )


# =====================================================
# 12. ADD AI CHAT MESSAGE
# =====================================================

def add_chat_message(role, content):

    initialize_session_state()

    role = str(
        role or ""
    ).strip().lower()

    content = str(
        content or ""
    ).strip()

    if role not in (
        "user",
        "assistant"
    ):

        return False

    if not content:

        return False

    if role == "user" and len(content) > 5000:

        return False

    if len(content) > 30000:

        return False

    customer_id = st.session_state.customer_id

    get_chat_history()

    history = (
        st.session_state.chat_histories[
            customer_id
        ]
    )

    history.append({
        "role": role,
        "content": content
    })

    # Limit memory usage for each customer.
    # Retain the most recent 100 messages.

    st.session_state.chat_histories[
        customer_id
    ] = history[-100:]

    return True


# =====================================================
# 13. CLEAR CURRENT CUSTOMER CHAT HISTORY
# =====================================================

def clear_chat_history():

    initialize_session_state()

    customer_id = st.session_state.customer_id

    st.session_state.chat_histories[
        customer_id
    ] = [
        {
            "role": "assistant",
            "content": AI_WELCOME_MESSAGE
        }
    ]

    st.session_state.voice_transcript = ""

    return True


# =====================================================
# 14. VOICE TRANSCRIPTION STATE
# =====================================================

def set_voice_transcript(transcript):

    initialize_session_state()

    transcript = str(
        transcript or ""
    ).strip()

    if len(transcript) > 5000:

        return False

    st.session_state.voice_transcript = (
        transcript
    )

    return True


def get_voice_transcript():

    initialize_session_state()

    return st.session_state.voice_transcript


def clear_voice_transcript():

    initialize_session_state()

    st.session_state.voice_transcript = ""

    return True


# =====================================================
# 15. BACKEND STATUS
# =====================================================

def update_backend_status(health):

    initialize_session_state()

    if not isinstance(health, dict):

        health = {}

    st.session_state.backend_online = (
        health.get("success") is True
        and health.get("status") == "healthy"
    )

    st.session_state.email_mode = (
        health.get("email_mode", "unknown")
        if st.session_state.backend_online
        else "unknown"
    )

    return st.session_state.backend_online


# =====================================================
# 16. TEMPORARY NOTIFICATIONS
# =====================================================

def set_flash_message(
    message,
    message_type="info"
):

    initialize_session_state()

    allowed_types = {
        "success",
        "error",
        "warning",
        "info"
    }

    if message_type not in allowed_types:

        message_type = "info"

    message = str(
        message or ""
    ).strip()

    if not message:

        return False

    st.session_state.flash_message = {
        "message": message,
        "type": message_type
    }

    return True


def consume_flash_message():

    initialize_session_state()

    message = st.session_state.flash_message

    st.session_state.flash_message = None

    return deepcopy(message)


# =====================================================
# 17. SESSION SUMMARY
# =====================================================

def get_session_summary():

    initialize_session_state()

    return {
        "session_id":
            st.session_state.session_id,

        "customer_id":
            st.session_state.customer_id,

        "customer_name":
            st.session_state.customer_name,

        "current_page":
            get_current_page(),

        "available_customers":
            len(st.session_state.customer_list),

        "backend_online":
            st.session_state.backend_online,

        "email_mode":
            st.session_state.email_mode,

        "chat_message_count":
            len(get_chat_history()),

        "voice_transcript_available":
            bool(st.session_state.voice_transcript)
    }
