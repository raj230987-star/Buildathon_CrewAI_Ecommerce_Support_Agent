
# =====================================================
# SHOPSPHERE - TEMPORARY THEME PREVIEW
# =====================================================

import streamlit as st
import pandas as pd

from frontend.config import (
    APP_NAME,
    PAGE_ICON,
    PAGE_LAYOUT
)

from frontend.api_client import (
    check_backend_health
)

from frontend.components.ui_components import (
    load_global_css,
    format_currency,
    status_badge,
    render_brand,
    render_page_header,
    render_hero,
    render_metric_card,
    render_info_card,
    render_product_card,
    render_order_tracking,
    render_empty_state,
    render_ai_banner,
    render_voice_panel,
    render_footer
)


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title=f"{APP_NAME} - Theme Preview",
    page_icon=PAGE_ICON,
    layout=PAGE_LAYOUT,
    initial_sidebar_state="expanded"
)

load_global_css()


# =====================================================
# 2. SIDEBAR PREVIEW
# =====================================================

with st.sidebar:

    render_brand()

    st.caption("CUSTOMER PORTAL")

    st.radio(
        "Navigation Preview",
        [
            "🏠 Dashboard",
            "🛍️ Product Catalogue",
            "📦 My Orders",
            "🛒 Shopping Cart",
            "🚚 Track Order",
            "🔄 Returns & Refunds",
            "🎫 Support Tickets",
            "❓ Help Centre",
            "🤖 AI Assistant",
            "👤 My Profile"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.selectbox(
        "Customer ID",
        ["CUST-004", "CUST-001", "CUST-002"]
    )

    health = check_backend_health()

    if health.get("status") == "healthy":

        st.success("Backend Online")

    else:

        st.error("Backend Offline")

    st.caption(
        f"Email mode: "
        f"{health.get('email_mode', 'Unknown')}"
    )

    st.info("Theme Preview - Demo Mode")


# =====================================================
# 3. PAGE HEADER AND HERO
# =====================================================

render_page_header(
    "ShopSphere Theme Preview",
    "Reusable UI components and visual testing",
    "🎨"
)

render_hero(
    "Welcome to ShopSphere!",
    "Your intelligent shopping and customer "
    "support companion."
)

st.caption(
    "Preview values are fixed demonstration data. "
    "Navigation and forms do not perform real actions."
)


# =====================================================
# 4. DASHBOARD METRIC CARDS
# =====================================================

st.subheader("Dashboard Metric Cards")

col1, col2, col3, col4 = st.columns(4)

with col1:

    render_metric_card(
        "My Orders",
        "2",
        "📦",
        "Total customer orders",
        "primary"
    )

with col2:

    render_metric_card(
        "Shopping Cart",
        format_currency(15192),
        "🛒",
        "8 items in your cart",
        "secondary"
    )

with col3:

    render_metric_card(
        "Support Tickets",
        "3",
        "🎫",
        "2 open support requests",
        "info"
    )

with col4:

    render_metric_card(
        "Return Requests",
        "1",
        "🔄",
        "Approved return request",
        "success"
    )


# =====================================================
# 5. PRODUCT CATALOGUE PREVIEW
# =====================================================

st.subheader("Product Catalogue")

sample_products = [

    {
        "product_id": "PROD-004",
        "product": "Noise Smartwatch",
        "category": "Wearables",
        "brand": "Noise",
        "unit_price": 2999,
        "stock_quantity": 14
    },

    {
        "product_id": "PROD-007",
        "product": "JBL Bluetooth Speaker",
        "category": "Audio",
        "brand": "JBL",
        "unit_price": 3499,
        "stock_quantity": 17
    },

    {
        "product_id": "PROD-020",
        "product": "HP Webcam",
        "category": "Accessories",
        "brand": "HP",
        "unit_price": 1999,
        "stock_quantity": 0
    }
]

product_columns = st.columns(3)

for column, product in zip(
    product_columns,
    sample_products
):

    with column:

        render_product_card(product)

        st.button(
            "🛒 Add to Cart",
            key=f"preview_{product['product_id']}",
            type="primary",
            width="stretch",
            disabled=product["stock_quantity"] == 0,
            on_click=None
        )


# =====================================================
# 6. ORDER TRACKING PREVIEW
# =====================================================

st.subheader("Visual Order Tracking")

tracking_col1, tracking_col2 = st.columns([1, 2])

with tracking_col1:

    render_info_card(
        "ORD-1004",
        "Noise Smartwatch | TRK-2004",
        "📦",
        "In Transit"
    )

with tracking_col2:

    selected_status = st.selectbox(
        "Preview Order Status",
        [
            "Processing",
            "Shipped",
            "In Transit",
            "Out for Delivery",
            "Delivered",
            "Cancelled",
            "Returned",
            "Payment Pending"
        ],
        index=2
    )

    render_order_tracking(selected_status)


# =====================================================
# 7. STATUS BADGES
# =====================================================

st.subheader("Status Badge Preview")

statuses = [
    "Delivered",
    "In Transit",
    "Processing",
    "Cancelled",
    "Open",
    "Resolved",
    "Approved",
    "Out of Stock",
    "Dry Run"
]

badges_html = " ".join(
    status_badge(status)
    for status in statuses
)

st.markdown(
    badges_html,
    unsafe_allow_html=True
)


# =====================================================
# 8. TABLE PREVIEW
# =====================================================

st.subheader("Order History Table")

sample_orders = pd.DataFrame([

    {
        "Order ID": "ORD-1004",
        "Product": "Noise Smartwatch",
        "Amount": 2999,
        "Status": "In Transit"
    },

    {
        "Order ID": "ORD-1014",
        "Product": "Anker Power Bank",
        "Amount": 2499,
        "Status": "Delivered"
    }
])

st.dataframe(
    sample_orders,
    hide_index=True,
    width="stretch",
    column_config={
        "Amount": st.column_config.NumberColumn(
            "Amount (INR)",
            format="₹%.2f"
        )
    }
)


# =====================================================
# 9. FORM AND INPUT PREVIEW
# =====================================================

st.subheader("Customer Support Form")

with st.form("preview_support_form"):

    form_col1, form_col2 = st.columns(2)

    with form_col1:

        st.text_input(
            "Customer ID",
            value="CUST-004"
        )

        st.selectbox(
            "Category",
            [
                "Delivery Delay",
                "Damaged Product",
                "Payment Issue",
                "General Enquiry"
            ]
        )

    with form_col2:

        st.text_input(
            "Order ID",
            value="ORD-1004"
        )

        st.selectbox(
            "Priority",
            ["Low", "Medium", "High", "Urgent"],
            index=1
        )

    st.text_input(
        "Subject",
        placeholder="Enter your support subject"
    )

    st.text_area(
        "Description",
        placeholder="Describe your issue..."
    )

    submitted = st.form_submit_button(
        "Submit Support Request",
        type="primary",
        width="stretch"
    )

    if submitted:

        st.success(
            "Preview form submitted successfully. "
            "No support ticket was created."
        )


# =====================================================
# 10. AI ASSISTANT PREVIEW
# =====================================================

st.subheader("AI Assistant Interface")

render_ai_banner()

with st.chat_message("assistant"):

    st.write(
        "Hello! Welcome to ShopSphere. "
        "How can I assist you today?"
    )

with st.chat_message("user"):

    st.write(
        "What is the status of my order ORD-1004?"
    )

with st.chat_message("assistant"):

    st.write(
        "Your Noise Smartwatch order is "
        "currently In Transit."
    )

render_voice_panel()

st.audio_input(
    "Microphone Preview",
    key="preview_microphone"
)

st.caption(
    "Audio recording preview only. "
    "No transcription request is sent."
)


# =====================================================
# 11. EMPTY STATE AND ALERTS
# =====================================================

st.subheader("Empty State Preview")

render_empty_state(
    "No Support Tickets",
    "Your support requests will appear here.",
    "🎫"
)

st.subheader("Alert Components")

alert_col1, alert_col2 = st.columns(2)

with alert_col1:

    st.success("Operation completed successfully.")

    st.info("This is an information message.")

with alert_col2:

    st.warning("Please review your input.")

    st.error("This is a sample error message.")


# =====================================================
# 12. FOOTER
# =====================================================

render_footer()
