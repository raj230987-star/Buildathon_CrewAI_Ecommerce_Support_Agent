
# =====================================================
# SHOPSPHERE - REUSABLE UI COMPONENTS
# =====================================================

import math
import streamlit as st

from html import escape
from decimal import Decimal, InvalidOperation
from datetime import datetime

from frontend.config import (
    APP_NAME,
    APP_TAGLINE,
    APP_VERSION,
    THEME_FILE,
    ORDER_TRACKING_STAGES
)


# =====================================================
# 1. HTML SAFETY HELPER
# =====================================================

def safe_text(value):

    if value is None:
        return ""

    return escape(str(value), quote=True)


# =====================================================
# 2. LOAD GLOBAL CSS
# =====================================================

def load_global_css():

    if not THEME_FILE.is_file():

        st.warning("Global theme file not found.")

        return False

    try:

        css = THEME_FILE.read_text(
            encoding="utf-8"
        )

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

        return True

    except (OSError, UnicodeError):

        st.warning("Unable to load application theme.")

        return False


# =====================================================
# 3. CURRENCY FORMATTING
# =====================================================

def format_currency(amount):

    try:

        value = Decimal(str(amount))

        if not value.is_finite():
            return "—"

        if value == value.to_integral_value():

            return f"₹{value:,.0f}"

        return f"₹{value:,.2f}"

    except (
        InvalidOperation,
        ValueError,
        TypeError
    ):

        return "—"


# =====================================================
# 4. STATUS BADGES
# =====================================================

def status_badge(status):

    status_text = str(
        status or "Unknown"
    ).strip()

    status_key = status_text.lower()

    success_statuses = {
        "delivered",
        "paid",
        "approved",
        "resolved",
        "refunded",
        "replaced",
        "in stock",
        "active",
        "sent",
        "product received"
    }

    warning_statuses = {
        "processing",
        "pending",
        "payment pending",
        "in progress",
        "under review",
        "medium",
        "awaiting customer"
    }

    error_statuses = {
        "cancelled",
        "rejected",
        "failed",
        "out of stock",
        "urgent",
        "high"
    }

    info_statuses = {
        "open",
        "requested",
        "shipped",
        "pickup scheduled",
        "out for delivery"
    }

    primary_statuses = {
        "in transit",
        "replacement",
        "dry run"
    }

    if status_key in success_statuses:

        badge_type = "success"

    elif status_key in warning_statuses:

        badge_type = "warning"

    elif status_key in error_statuses:

        badge_type = "error"

    elif status_key in info_statuses:

        badge_type = "info"

    elif status_key in primary_statuses:

        badge_type = "primary"

    else:

        badge_type = "neutral"

    return (
        f'<span class="ss-badge '
        f'ss-badge-{badge_type}">'
        f'{safe_text(status_text)}</span>'
    )


# =====================================================
# 5. APPLICATION BRAND
# =====================================================

def render_brand():

    st.markdown(
        f"""
<div class="ss-brand">
    <div class="ss-brand-title">
        🛍️ {safe_text(APP_NAME)}
    </div>
    <div class="ss-brand-subtitle">
        {safe_text(APP_TAGLINE)}
    </div>
</div>
""",
        unsafe_allow_html=True
    )


# =====================================================
# 6. PAGE HEADER
# =====================================================

def render_page_header(
    title,
    subtitle="",
    icon=""
):

    st.markdown(
        f"""
<div class="ss-page-title">
    {safe_text(icon)} {safe_text(title)}
</div>
<div class="ss-page-subtitle">
    {safe_text(subtitle)}
</div>
""",
        unsafe_allow_html=True
    )


# =====================================================
# 7. HERO BANNER
# =====================================================

def render_hero(
    title,
    subtitle,
    icon="🛍️"
):

    st.markdown(
        f"""
<div class="ss-hero">
    <h1>
        {safe_text(icon)} {safe_text(title)}
    </h1>
    <p>{safe_text(subtitle)}</p>
</div>
""",
        unsafe_allow_html=True
    )


# =====================================================
# 8. DASHBOARD METRIC CARD
# =====================================================

def render_metric_card(
    label,
    value,
    icon="📊",
    description="",
    accent="primary"
):

    accent_colors = {
        "primary": "#A78BFA",
        "secondary": "#22D3EE",
        "success": "#86EFAC",
        "warning": "#FCD34D",
        "error": "#FCA5A5",
        "info": "#7DD3FC"
    }

    color = accent_colors.get(
        accent,
        accent_colors["primary"]
    )

    st.markdown(
        f"""
<div class="ss-metric-card">
    <div class="ss-metric-icon">
        {safe_text(icon)}
    </div>
    <div class="ss-metric-label">
        {safe_text(label)}
    </div>
    <div class="ss-metric-value"
         style="color:{color};">
        {safe_text(value)}
    </div>
    <div class="ss-metric-description">
        {safe_text(description)}
    </div>
</div>
""",
        unsafe_allow_html=True
    )



# =====================================================
# 9. GENERAL INFORMATION CARD
# =====================================================

def render_info_card(
    title,
    description,
    icon="ℹ️",
    status=None
):

    badge_html = ""

    if status:

        badge_html = (
            '<div style="margin-top:12px;">'
            f'{status_badge(status)}'
            '</div>'
        )

    card_html = (
        '<div class="ss-card">'

        '<div class="ss-card-title">'
        f'{safe_text(icon)} {safe_text(title)}'
        '</div>'

        '<div class="ss-card-description">'
        f'{safe_text(description)}'
        '</div>'

        f'{badge_html}'

        '</div>'
    )

    st.markdown(
        card_html,
        unsafe_allow_html=True
    )

# =====================================================
# 10. PRODUCT ICON SELECTION
# =====================================================

def get_product_icon(
    product_name="",
    category=""
):

    text = (
        f"{product_name} {category}"
    ).lower()

    icon_rules = [
        ("power bank", "🔋"),
        ("smartwatch", "⌚"),
        ("watch", "⌚"),
        ("laptop", "💻"),
        ("smartphone", "📱"),
        ("mobile", "📱"),
        ("headphone", "🎧"),
        ("earbud", "🎧"),
        ("speaker", "🔊"),
        ("keyboard", "⌨️"),
        ("mouse", "🖱️"),
        ("printer", "🖨️"),
        ("webcam", "📷"),
        ("camera", "📷"),
        ("monitor", "🖥️"),
        ("television", "📺"),
        ("smart tv", "📺"),
        ("tablet", "📱"),
        ("ssd", "💾"),
        ("flash drive", "💾"),
        ("router", "📡"),
        ("air fryer", "🍳"),
        ("kettle", "🫖")
    ]

    for keyword, icon in icon_rules:

        if keyword in text:

            return icon

    return "📦"


# =====================================================
# 11. PRODUCT CATALOGUE CARD
# =====================================================

def render_product_card(product):

    product_name = product.get(
        "product",
        "Unknown Product"
    )

    category = product.get(
        "category",
        ""
    )

    brand = product.get(
        "brand",
        ""
    )

    product_id = product.get(
        "product_id",
        ""
    )

    price = format_currency(
        product.get("unit_price")
    )

    try:

        stock = max(
            0,
            int(product.get("stock_quantity", 0))
        )

    except (TypeError, ValueError):

        stock = 0

    stock_status = (
        "In Stock"
        if stock > 0
        else "Out of Stock"
    )

    icon = get_product_icon(
        product_name,
        category
    )

    st.markdown(
        f"""
<div class="ss-product-card">
    <div class="ss-product-icon">
        {safe_text(icon)}
    </div>
    <div class="ss-product-name">
        {safe_text(product_name)}
    </div>
    <div class="ss-product-category">
        {safe_text(category)} · {safe_text(brand)}
    </div>
    <div class="ss-muted">
        {safe_text(product_id)}
    </div>
    <div class="ss-product-price">
        {safe_text(price)}
    </div>
    {status_badge(stock_status)}
    <div class="ss-muted"
         style="margin-top:10px;">
        Available quantity: {stock}
    </div>
</div>
""",
        unsafe_allow_html=True
    )


# =====================================================
# 12. ORDER TRACKING PROGRESS
# =====================================================

def get_tracking_progress(order_status):

    status = str(
        order_status or ""
    ).strip().lower()

    stages = [
        stage.lower()
        for stage in ORDER_TRACKING_STAGES
    ]

    if status not in stages:

        return {
            "active_index": -1,
            "progress": 0,
            "trackable": False
        }

    active_index = stages.index(status)

    progress = round(
        (active_index + 1)
        / len(stages) * 100
    )

    return {
        "active_index": active_index,
        "progress": progress,
        "trackable": True
    }


# =====================================================
# 13. VISUAL ORDER TRACKING
# =====================================================

def render_order_tracking(order_status):

    tracking = get_tracking_progress(
        order_status
    )

    if not tracking["trackable"]:

        st.markdown(
            f"""
<div class="ss-tracking-container">
    {status_badge(order_status)}
    <p class="ss-muted">
        Standard delivery tracking is not
        available for this order status.
    </p>
</div>
""",
            unsafe_allow_html=True
        )

        return

    active_index = tracking["active_index"]

    progress = tracking["progress"]

    icons = [
        "📋",
        "📦",
        "🚚",
        "📍",
        "✅"
    ]

    steps = []

    for index, stage in enumerate(
        ORDER_TRACKING_STAGES
    ):

        if index < active_index:

            step_class = "completed"
            step_icon = "✓"

        elif index == active_index:

            step_class = (
                "completed"
                if progress == 100
                else "active"
            )

            step_icon = icons[index]

        else:

            step_class = "pending"
            step_icon = icons[index]

        steps.append(
            f'<div class="ss-tracking-step '
            f'{step_class}">'
            f'<div class="ss-tracking-icon">'
            f'{safe_text(step_icon)}</div>'
            f'<div class="ss-tracking-label">'
            f'{safe_text(stage)}</div></div>'
        )

    steps_html = "".join(steps)

    st.markdown(
        f"""
<div class="ss-tracking-container">
    <div class="ss-tracking-timeline">
        {steps_html}
    </div>
    <div class="ss-progress-track"
         role="progressbar"
         aria-label="Order stage progress"
         aria-valuemin="0"
         aria-valuemax="100"
         aria-valuenow="{progress}">
        <div class="ss-progress-fill"
             style="width:{progress}%;">
        </div>
    </div>
    <div>
        {status_badge(order_status)}
    </div>
</div>
""",
        unsafe_allow_html=True
    )


# =====================================================
# 14. EMPTY STATE COMPONENT
# =====================================================

def render_empty_state(
    title,
    description,
    icon="📭"
):

    st.markdown(
        f"""
<div class="ss-empty-state">
    <div class="ss-empty-icon">
        {safe_text(icon)}
    </div>
    <div class="ss-empty-title">
        {safe_text(title)}
    </div>
    <div class="ss-empty-description">
        {safe_text(description)}
    </div>
</div>
""",
        unsafe_allow_html=True
    )


# =====================================================
# 15. AI ASSISTANT BANNER
# =====================================================

def render_ai_banner():

    st.markdown(
        """
<div class="ss-ai-banner">
    <h2>🤖 ShopSphere AI</h2>
    <p class="ss-card-description">
        Your intelligent shopping and customer
        support assistant. Ask about products,
        orders, shopping carts, returns,
        refunds and support requests.
    </p>
</div>
""",
        unsafe_allow_html=True
    )


# =====================================================
# 16. VOICE ASSISTANT PANEL
# =====================================================

def render_voice_panel():

    st.markdown(
        """
<div class="ss-voice-panel">
    <div class="ss-card-title">
        🎙️ Voice Assistant
    </div>
    <div class="ss-card-description">
        Record your question using the microphone.
        Audio is processed by OpenAI for
        transcription. Review the converted text
        before submitting your request.
    </div>
</div>
""",
        unsafe_allow_html=True
    )


# =====================================================
# 17. APPLICATION FOOTER
# =====================================================

def render_footer():

    year = datetime.now().year

    st.markdown(
        f"""
<div class="ss-footer">
    © {year} {safe_text(APP_NAME)}
    · Version {safe_text(APP_VERSION)}
    · AI-powered customer support
    <br>
    CrewAI · FastAPI · Streamlit · OpenAI
    <br>
    Demonstration application
</div>
""",
        unsafe_allow_html=True
    )
