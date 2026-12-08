
# =====================================================
# SHOPSPHERE - PROFESSIONAL SIDEBAR NAVIGATION
# =====================================================

import streamlit as st

from frontend.config import (
    APP_VERSION,
    DEMO_MODE,
    NAVIGATION_ITEMS,
    ADMIN_PAGE_NAME,
    ADMIN_PAGE_ICON
)

from frontend.api_client import (
    check_backend_health,
    get_available_customers
)

from frontend.components.ui_components import (
    render_brand,
    safe_text
)

from frontend.session_state import (
    initialize_session_state,
    get_allowed_pages,
    get_current_page,
    set_current_page,
    get_active_customer,
    set_active_customer,
    get_customer_list,
    set_customer_list,
    update_backend_status,
    set_flash_message
)


# =====================================================
# 1. SIDEBAR CSS STYLING
# =====================================================

def load_sidebar_css():

    st.markdown(
        """
<style>

[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    min-height: 42px;
    text-align: left;
    justify-content: flex-start;
    border-radius: 10px;
    padding: 10px 14px;
    font-size: 14px;
}

[data-testid="stSidebar"]
button[data-testid="stBaseButton-secondary"] {
    background: transparent;
    border: 1px solid transparent;
}

[data-testid="stSidebar"]
button[data-testid="stBaseButton-secondary"]:hover {
    background: rgba(139, 92, 246, 0.12);
    border-color: rgba(139, 92, 246, 0.35);
}

[data-testid="stSidebar"]
button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(
        135deg,
        #6D28D9,
        #4338CA
    );

    border: 1px solid rgba(139, 92, 246, 0.45);

    box-shadow:
        0 4px 15px rgba(139, 92, 246, 0.20);
}

.ss-sidebar-heading {
    color: #AAB7D0;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.2px;
    margin: 14px 0 8px;
}

.ss-customer-card {
    background: linear-gradient(
        145deg,
        #1A2740,
        #111A30
    );

    border: 1px solid #2B3A55;
    border-radius: 12px;

    padding: 14px;
    margin: 10px 0 14px;
}

.ss-customer-name {
    color: #E9EFFF;
    font-size: 16px;
    font-weight: 700;
}

.ss-customer-id {
    color: #AAB7D0;
    font-size: 12px;
    margin-top: 5px;
}

.ss-sidebar-footer {
    text-align: center;
    color: #AAB7D0;
    font-size: 11px;
    padding: 12px 0;
}

</style>
""",
        unsafe_allow_html=True
    )


# =====================================================
# 2. REFRESH BACKEND AND CUSTOMER DATA
# =====================================================

def refresh_sidebar_data():

    initialize_session_state()

    health = check_backend_health()

    backend_online = update_backend_status(
        health
    )

    if not backend_online:

        st.session_state.sidebar_customers_ready = False

        return {
            "success": False,
            "message": "Backend connection unavailable."
        }

    customer_result = get_available_customers()

    if not customer_result.get("success"):

        st.session_state.sidebar_customers_ready = False

        return {
            "success": False,
            "message": "Unable to retrieve customers."
        }

    customers = customer_result.get(
        "customers",
        []
    )

    if not set_customer_list(customers):

        st.session_state.sidebar_customers_ready = False

        return {
            "success": False,
            "message": "No valid customers available."
        }

    st.session_state.sidebar_customers_ready = True

    # Synchronize the customer selector before
    # rendering its Streamlit widget.

    st.session_state.sidebar_customer_selector = (
        get_active_customer()["customer_id"]
    )

    return {
        "success": True,
        "total_customers": len(
            get_customer_list()
        ),
        "partial_failure": customer_result.get(
            "partial_failure",
            False
        ),
        "message": "Customer data refreshed."
    }


# =====================================================
# 3. INITIAL SIDEBAR DATA LOADING
# =====================================================

def initialize_sidebar_data():

    initialize_session_state()

    if not st.session_state.get(
        "sidebar_initialized",
        False
    ):

        result = refresh_sidebar_data()

        st.session_state.sidebar_initialized = True

        st.session_state.sidebar_refresh_result = (
            result
        )

    else:

        # Check backend availability on each rerun.
        # Do not retrieve all customers repeatedly.

        health = check_backend_health()

        update_backend_status(health)

    return st.session_state.get(
        "sidebar_refresh_result",
        {}
    )


# =====================================================
# 4. CUSTOMER SWITCH CALLBACK
# =====================================================

def on_customer_change():

    selected_customer = st.session_state.get(
        "sidebar_customer_selector",
        ""
    )

    previous_customer = (
        get_active_customer()["customer_id"]
    )

    if selected_customer == previous_customer:

        return

    if not set_active_customer(
        selected_customer
    ):

        st.session_state.sidebar_customer_selector = (
            previous_customer
        )

        set_flash_message(
            "Unable to switch customer.",
            "error"
        )

        return

    customer = get_active_customer()

    set_flash_message(
        f"Switched to {customer['customer_name']}.",
        "success"
    )


# =====================================================
# 5. MANUAL REFRESH CALLBACK
# =====================================================

def on_refresh_connection():

    result = refresh_sidebar_data()

    st.session_state.sidebar_refresh_result = (
        result
    )

    if result.get("success"):

        if result.get("partial_failure"):

            set_flash_message(
                "Connection refreshed, but some "
                "customer records are unavailable.",
                "warning"
            )

        else:

            set_flash_message(
                "Connection refreshed successfully.",
                "success"
            )

    else:

        set_flash_message(
            result.get(
                "message",
                "Connection refresh failed."
            ),
            "error"
        )


# =====================================================
# 6. CUSTOMER DISPLAY LABEL
# =====================================================

def format_customer_label(customer_id):

    customers = get_customer_list()

    for customer in customers:

        if customer.get("customer_id") == customer_id:

            return (
                f"{customer_id} - "
                f"{customer.get('customer_name', '')}"
            )

    return str(customer_id)


# =====================================================
# 7. CUSTOMER SELECTION COMPONENT
# =====================================================

def render_customer_selector():

    st.markdown(
        '<div class="ss-sidebar-heading">'
        'ACTIVE CUSTOMER</div>',
        unsafe_allow_html=True
    )

    customers = get_customer_list()

    if not customers:

        st.warning(
            "Customer records are unavailable. "
            "Refresh the connection to retry."
        )

        return False

    customer_ids = [
        customer["customer_id"]
        for customer in customers
    ]

    active_customer = get_active_customer()

    active_id = active_customer["customer_id"]

    if active_id not in customer_ids:

        set_active_customer(customer_ids[0])

        active_id = customer_ids[0]

    # Synchronize state before widget creation.

    if (
        st.session_state.get(
            "sidebar_customer_selector"
        ) != active_id
    ):

        st.session_state.sidebar_customer_selector = (
            active_id
        )

    st.selectbox(
        "Select Customer",
        options=customer_ids,
        format_func=format_customer_label,
        key="sidebar_customer_selector",
        on_change=on_customer_change,
        disabled=(
            not st.session_state.backend_online
            or not st.session_state.get(
                "sidebar_customers_ready",
                False
            )
        ),
        label_visibility="collapsed"
    )

    customer = get_active_customer()

    st.markdown(
        f"""
<div class="ss-customer-card">
    <div class="ss-customer-name">
        👤 {safe_text(customer["customer_name"])}
    </div>
    <div class="ss-customer-id">
        {safe_text(customer["customer_id"])}
    </div>
</div>
""",
        unsafe_allow_html=True
    )

    return True


# =====================================================
# 8. PROFESSIONAL NAVIGATION BUTTONS
# =====================================================

def render_navigation():

    st.markdown(
        '<div class="ss-sidebar-heading">'
        'CUSTOMER PORTAL</div>',
        unsafe_allow_html=True
    )

    current_page = get_current_page()

    pages = get_allowed_pages()

    for page in pages:

        if page == ADMIN_PAGE_NAME:

            icon = ADMIN_PAGE_ICON

        else:

            icon = NAVIGATION_ITEMS.get(
                page,
                "📄"
            )

        button_type = (
            "primary"
            if page == current_page
            else "secondary"
        )

        button_key = (
            "sidebar_nav_"
            + page.lower()
            .replace(" ", "_")
            .replace("&", "and")
        )

        st.button(
            f"{icon}  {page}",
            key=button_key,
            type=button_type,
            width="stretch",
            on_click=set_current_page,
            args=(page,)
        )

    return get_current_page()


# =====================================================
# 9. BACKEND CONNECTION STATUS
# =====================================================

def render_connection_status():

    st.markdown(
        '<div class="ss-sidebar-heading">'
        'SYSTEM STATUS</div>',
        unsafe_allow_html=True
    )

    if st.session_state.backend_online:

        st.success("Backend Online")

    else:

        st.error("Backend Offline")

    email_mode = st.session_state.email_mode

    email_label = {
        "dry_run": "Dry Run",
        "live": "Live"
    }.get(
        email_mode,
        "Unknown"
    )

    st.caption(
        f"Email mode: {email_label}"
    )

    if DEMO_MODE:

        st.caption(
            "Demo mode - No secure login"
        )

    st.button(
        "🔄 Refresh Connection",
        key="sidebar_refresh_connection",
        width="stretch",
        on_click=on_refresh_connection
    )

    result = st.session_state.get(
        "sidebar_refresh_result",
        {}
    )

    if not result.get("success"):

        st.caption(
            result.get(
                "message",
                "Customer data unavailable."
            )
        )

    elif result.get("partial_failure"):

        st.warning(
            "Some customer records are unavailable."
        )


# =====================================================
# 10. SIDEBAR FOOTER
# =====================================================

def render_sidebar_footer():

    st.markdown(
        f"""
<div class="ss-sidebar-footer">
    ShopSphere v{safe_text(APP_VERSION)}
    <br>
    Powered by CrewAI &amp; FastAPI
</div>
""",
        unsafe_allow_html=True
    )


# =====================================================
# 11. MAIN SIDEBAR RENDERER
# =====================================================

def render_sidebar():

    initialize_session_state()

    initialize_sidebar_data()

    load_sidebar_css()

    with st.sidebar:

        render_brand()

        render_customer_selector()

        st.divider()

        render_navigation()

        st.divider()

        render_connection_status()

        render_sidebar_footer()

    return {
        "current_page": get_current_page(),

        "customer": get_active_customer(),

        "backend_online":
            st.session_state.backend_online,

        "email_mode":
            st.session_state.email_mode,

        "customers_ready":
            st.session_state.get(
                "sidebar_customers_ready",
                False
            )
    }
