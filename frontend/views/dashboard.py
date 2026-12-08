
# =====================================================
# SHOPSPHERE - LIVE CUSTOMER DASHBOARD
# =====================================================

from datetime import datetime

import streamlit as st
import math
import plotly.graph_objects as go

from frontend.config import (
    THEME_COLORS,
    ORDER_STATUS_COLORS
)

from frontend.dashboard_data import (
    get_dashboard_summary
)

from frontend.components.ui_components import (
    render_ai_banner,
    render_info_card,
    render_hero,
    render_page_header,
    render_metric_card,
    render_empty_state,
    format_currency,
    get_product_icon,
    status_badge,
    safe_text
)
from frontend.components.ui_components import render_ai_banner
from frontend.session_state import set_current_page

# =====================================================
# 1. FORMAT DASHBOARD METRIC VALUES
# =====================================================

def format_metric_value(value):

    if value is None:
        return "Unavailable"

    return str(value)


def format_metric_currency(value):

    if value is None:
        return "Unavailable"

    return format_currency(value)


# =====================================================
# 2. DASHBOARD WELCOME BANNER
# =====================================================

def render_dashboard_welcome(
    customer_id,
    customer_name
):

    render_hero(
        title=f"Welcome, {customer_name}!",
        subtitle=(
            "Manage your orders, shopping cart "
            "and support requests in one place."
        ),
        icon="🛍️"
    )

    st.caption(
        f"Customer ID: {customer_id}"
    )


# =====================================================
# 3. DASHBOARD METRIC CARDS
# =====================================================

def render_dashboard_metrics(statistics):

    total_orders = statistics.get(
        "total_orders"
    )

    active_orders = statistics.get(
        "active_orders"
    )

    delivered_orders = statistics.get(
        "delivered_orders"
    )

    cart_total = statistics.get(
        "cart_total"
    )

    cart_quantity = statistics.get(
        "cart_quantity"
    )

    cart_records = statistics.get(
        "cart_records"
    )

    total_tickets = statistics.get(
        "total_tickets"
    )

    open_tickets = statistics.get(
        "open_tickets"
    )

    resolved_tickets = statistics.get(
        "resolved_tickets"
    )

    total_returns = statistics.get(
        "total_returns"
    )

    approved_refunds = statistics.get(
        "approved_refunds"
    )

    # Prepare metric descriptions.

    order_description = (
        f"{active_orders} active · "
        f"{delivered_orders} delivered"
        if total_orders is not None
        else "Order data unavailable"
    )

    cart_description = (
        f"{cart_quantity} items · "
        f"{cart_records} cart records"
        if cart_total is not None
        else "Shopping cart data unavailable"
    )

    ticket_description = (
        f"{open_tickets} open · "
        f"{resolved_tickets} resolved"
        if total_tickets is not None
        else "Support ticket data unavailable"
    )

    return_description = (
        f"{format_metric_currency(approved_refunds)} "
        "approved refund"
        if total_returns is not None
        else "Return request data unavailable"
    )

    # Display four live metric cards.

    col1, col2, col3, col4 = st.columns(
        4,
        gap="medium"
    )

    with col1:

        render_metric_card(
            label="Total Orders",
            value=format_metric_value(
                total_orders
            ),
            icon="📦",
            description=order_description,
            accent="primary"
        )

    with col2:

        render_metric_card(
            label="Shopping Cart",
            value=format_metric_currency(
                cart_total
            ),
            icon="🛒",
            description=cart_description,
            accent="secondary"
        )

    with col3:

        render_metric_card(
            label="Support Tickets",
            value=format_metric_value(
                total_tickets
            ),
            icon="🎫",
            description=ticket_description,
            accent="info"
        )

    with col4:

        render_metric_card(
            label="Return Requests",
            value=format_metric_value(
                total_returns
            ),
            icon="🔄",
            description=return_description,
            accent="success"
        )


# =====================================================
# 4. DASHBOARD DATA STATUS
# =====================================================

def render_dashboard_data_status(summary):

    if summary.get("partial_failure"):

        st.warning(
            "Some dashboard information is "
            "temporarily unavailable."
        )

        errors = summary.get(
            "errors",
            {}
        )

        with st.expander(
            "View unavailable data"
        ):

            for section, message in errors.items():

                st.write(
                    f"{section.title()}: {message}"
                )

    else:

        st.success(
            "All customer data retrieved successfully."
        )

    st.caption(
        "Last updated: "
        + datetime.now().strftime(
            "%d %b %Y, %I:%M:%S %p"
        )
    )


# =====================================================
# 5. DASHBOARD REFRESH CONTROL
# =====================================================

def render_dashboard_header():

    title_col, refresh_col = st.columns(
        [4, 1],
        gap="medium"
    )

    with title_col:

        render_page_header(
            title="Your Shopping Overview",
            subtitle=(
                "Real-time account activity "
                "and customer support summary."
            ),
            icon="📊"
        )

    with refresh_col:

        st.button(
            "🔄 Refresh Data",
            key="dashboard_refresh_data",
            width="stretch",
            help=(
                "Retrieve the latest customer "
                "information from FastAPI."
            )
        )


# =====================================================
# 5A. DASHBOARD QUICK ACTIONS
# =====================================================

def render_dashboard_quick_actions():

    render_page_header(
        title="Quick Actions",
        subtitle=(
            "Access your frequently used shopping "
            "and support services."
        ),
        icon="⚡"
    )

    actions = [
        {
            "label": "Shop Products",
            "icon": "🛍️",
            "description": "Explore our product catalogue.",
            "page": "Product Catalogue",
            "key": "dashboard_action_products"
        },
        {
            "label": "Track Order",
            "icon": "🚚",
            "description": "Check your order delivery status.",
            "page": "Track Order",
            "key": "dashboard_action_tracking"
        },
        {
            "label": "View Cart",
            "icon": "🛒",
            "description": "Review your shopping cart items.",
            "page": "Shopping Cart",
            "key": "dashboard_action_cart"
        },
        {
            "label": "Get Support",
            "icon": "🎧",
            "description": "Create and manage support tickets.",
            "page": "Support Tickets",
            "key": "dashboard_action_support"
        },
        {
            "label": "Returns & Refunds",
            "icon": "🔄",
            "description": "Manage returns and refund requests.",
            "page": "Returns & Refunds",
            "key": "dashboard_action_returns"
        },
        {
            "label": "Ask AI",
            "icon": "🤖",
            "description": "Chat with your shopping assistant.",
            "page": "AI Assistant",
            "key": "dashboard_action_ai"
        }
    ]

    # Display six action cards in two rows.

    for row_start in range(0, len(actions), 3):

        columns = st.columns(
            3,
            gap="medium"
        )

        row_actions = actions[
            row_start:row_start + 3
        ]

        for column, action in zip(
            columns,
            row_actions
        ):

            with column:

                with st.container(border=True):

                    st.markdown(
                        f"### {action['icon']}"
                    )

                    st.markdown(
                        f"**{action['label']}**"
                    )

                    st.caption(
                        action["description"]
                    )

                    st.button(
                        label=(
                            f"Open {action['label']}"
                        ),
                        key=action["key"],
                        width="stretch",
                        type="secondary",
                        on_click=set_current_page,
                        args=(action["page"],)
                    )

    st.divider()


# =====================================================
# 5B. ORDER DATE FORMATTING
# =====================================================

def format_dashboard_date(value):

    if not value:
        return "Not available"

    try:

        return datetime.fromisoformat(
            str(value)
        ).strftime("%d %b %Y")

    except (ValueError, TypeError):

        return str(value)


# =====================================================
# 5C. ORDER DETAILS NAVIGATION
# =====================================================

def open_dashboard_order(order_id):

    if set_current_page("My Orders"):

        st.session_state["selected_order_id"] = (
            str(order_id)
        )


# =====================================================
# 5D. RECENT ORDER CARD
# =====================================================

def render_recent_order_card(order):

    order_id = str(
        order.get("order_id") or ""
    )

    product = order.get(
        "product",
        "Unknown Product"
    )

    order_status = order.get(
        "order_status",
        "Unknown"
    )

    product_icon = get_product_icon(
        product_name=product
    )

    order_amount = format_metric_currency(
        order.get("total_amount")
    )

    order_date = format_dashboard_date(
        order.get("order_date")
    )

    expected_delivery = format_dashboard_date(
        order.get("expected_delivery")
    )

    tracking_id = (
        order.get("tracking_id")
        or "Not available"
    )

    payment_status = (
        order.get("payment_status")
        or "Unknown"
    )

    quantity = order.get(
        "quantity",
        0
    )

    with st.container(border=True):

        icon_col, info_col, amount_col = st.columns(
            [1, 4, 2],
            gap="small"
        )

        with icon_col:

            st.markdown(
                f"## {product_icon}"
            )

        with info_col:

            st.text(str(product))

            st.caption(
                f"Order ID: {order_id}"
            )

            st.caption(
                f"Quantity: {quantity}"
            )

        with amount_col:

            st.markdown(
                f"### {order_amount}"
            )

            st.markdown(
                status_badge(order_status),
                unsafe_allow_html=True
            )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.caption("Order Date")

            st.text(order_date)

            st.caption("Tracking ID")

            st.text(str(tracking_id))

        with col2:

            st.caption("Expected Delivery")

            st.text(expected_delivery)

            st.caption("Payment Status")

            st.markdown(
                status_badge(payment_status),
                unsafe_allow_html=True
            )

        st.button(
            "📦 View Order Details",
            key=f"dashboard_order_details_{order_id}",
            width="stretch",
            disabled=not bool(order_id),
            on_click=open_dashboard_order,
            args=(order_id,)
        )


# =====================================================
# 5E. RECENT ORDERS SECTION
# =====================================================

def render_dashboard_recent_orders(summary):

    render_page_header(
        title="Recent Orders",
        subtitle=(
            "Review your latest purchases "
            "and delivery information."
        ),
        icon="📦"
    )

    errors = summary.get(
        "errors",
        {}
    )

    if "orders" in errors:

        render_empty_state(
            title="Order Data Unavailable",
            description=(
                "Unable to retrieve your orders. "
                "Please refresh and try again."
            ),
            icon="⚠️"
        )

        return

    recent_orders = summary.get(
        "recent_orders",
        []
    )

    if not recent_orders:

        render_empty_state(
            title="No Orders Yet",
            description=(
                "Your recent purchases will "
                "appear here."
            ),
            icon="📦"
        )

        st.button(
            "🛍️ Explore Products",
            key="dashboard_empty_orders_shop",
            width="stretch",
            on_click=set_current_page,
            args=("Product Catalogue",)
        )

        return

    total_orders = summary.get(
        "statistics",
        {}
    ).get(
        "total_orders",
        len(recent_orders)
    )

    st.caption(
        f"Showing {len(recent_orders)} "
        f"of {total_orders} orders"
    )

    for order in recent_orders:

        render_recent_order_card(order)

    st.button(
        "📋 View All Orders",
        key="dashboard_view_all_orders",
        width="stretch",
        type="primary",
        on_click=open_dashboard_order,
        args=("",)
    )

    st.divider()


# =====================================================
# 5F. COMMON PLOTLY CHART THEME
# =====================================================

def apply_dashboard_chart_theme(
    figure,
    height=340
):

    figure.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",

        font=dict(
            color=THEME_COLORS["text"],
            size=12
        ),

        height=height,

        margin=dict(
            l=20,
            r=20,
            t=30,
            b=30
        ),

        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.15,
            xanchor="center",
            x=0.5
        ),

        hoverlabel=dict(
            bgcolor=THEME_COLORS["card"],
            font_color=THEME_COLORS["text"]
        )
    )

    return figure


# =====================================================
# 5G. ORDER STATUS DOUGHNUT CHART
# =====================================================

def create_order_status_chart(
    order_statuses
):

    labels = []
    values = []
    colors = []

    for status, count in order_statuses.items():

        if count <= 0:
            continue

        labels.append(status)
        values.append(count)

        colors.append(
            ORDER_STATUS_COLORS.get(
                status,
                THEME_COLORS["muted_text"]
            )
        )

    if not values:
        return None

    total_orders = sum(values)

    figure = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,

                hole=0.70,

                sort=False,

                marker=dict(
                    colors=colors,
                    line=dict(
                        color=THEME_COLORS[
                            "background"
                        ],
                        width=3
                    )
                ),

                textinfo="percent",
                textposition="inside",

                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Orders: %{value}<br>"
                    "Percentage: %{percent}"
                    "<extra></extra>"
                )
            )
        ]
    )

    figure.add_annotation(
        text=(
            f"<b>{total_orders}</b>"
            "<br>Total Orders"
        ),
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(
            size=18,
            color=THEME_COLORS["text"]
        )
    )

    return apply_dashboard_chart_theme(
        figure,
        height=340
    )


# =====================================================
# 5H. RECENT ORDER VALUE BAR CHART
# =====================================================

def create_order_value_chart(
    recent_orders
):

    order_ids = []
    amounts = []
    colors = []
    hover_details = []
    amount_labels = []

    # Oldest to newest for chronological display.

    sorted_orders = sorted(
        recent_orders,
        key=lambda order: str(
            order.get("order_date") or ""
        )
    )

    for order in sorted_orders:

        try:

            amount = float(
                order.get("total_amount")
            )

            if not math.isfinite(amount):
                continue

            if amount < 0:
                continue

        except (TypeError, ValueError, OverflowError):

            continue

        order_id = str(
            order.get("order_id") or "Unknown"
        )

        product = str(
            order.get("product") or "Unknown"
        )

        status = str(
            order.get("order_status") or "Unknown"
        )

        order_date = format_dashboard_date(
            order.get("order_date")
        )

        order_ids.append(order_id)

        amounts.append(amount)

        amount_labels.append(
            format_currency(amount)
        )

        colors.append(
            ORDER_STATUS_COLORS.get(
                status,
                THEME_COLORS["primary"]
            )
        )

        hover_details.append([
            safe_text(product),
            safe_text(status),
            safe_text(order_date)
        ])

    if not amounts:
        return None

    figure = go.Figure(
        data=[
            go.Bar(
                x=order_ids,
                y=amounts,

                marker=dict(
                    color=colors,
                    line=dict(
                        width=0
                    )
                ),

                text=amount_labels,
                textposition="outside",

                customdata=hover_details,

                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Order: %{x}<br>"
                    "Amount: ₹%{y:,.2f}<br>"
                    "Status: %{customdata[1]}<br>"
                    "Date: %{customdata[2]}"
                    "<extra></extra>"
                ),

                cliponaxis=False
            )
        ]
    )

    figure.update_xaxes(
        title_text="Order ID",
        showgrid=False,
        type="category"
    )

    figure.update_yaxes(
        title_text="Order Value (INR)",
        tickprefix="₹",
        tickformat=",.0f",
        gridcolor=THEME_COLORS["border"],
        range=[
            0,
            max(max(amounts) * 1.25, 1)
        ]
    )

    figure.update_layout(
        showlegend=False,
        bargap=0.45
    )

    return apply_dashboard_chart_theme(
        figure,
        height=340
    )


# =====================================================
# 5I. DASHBOARD ORDER ANALYTICS SECTION
# =====================================================

def render_dashboard_order_analytics(
    summary
):

    render_page_header(
        title="Order Analytics",
        subtitle=(
            "Visual insights into your "
            "shopping activity."
        ),
        icon="📊"
    )

    if "orders" in summary.get("errors", {}):

        render_empty_state(
            title="Order Analytics Unavailable",
            description=(
                "Order information could not "
                "be retrieved. Please refresh."
            ),
            icon="⚠️"
        )

        return

    statistics = summary.get(
        "statistics",
        {}
    )

    order_statuses = statistics.get(
        "order_statuses",
        {}
    )

    recent_orders = summary.get(
        "recent_orders",
        []
    )

    if not recent_orders and not order_statuses:

        render_empty_state(
            title="No Order Analytics Yet",
            description=(
                "Your shopping activity charts "
                "will appear after your first order."
            ),
            icon="📊"
        )

        return

    status_col, value_col = st.columns(
        2,
        gap="medium"
    )

    chart_config = {
        "displaylogo": False,
        "responsive": True,
        "scrollZoom": False
    }

    # Order status distribution.

    with status_col:

        with st.container(border=True):

            st.subheader(
                "Order Status Overview"
            )

            st.caption(
                "Distribution of all your orders."
            )

            status_figure = (
                create_order_status_chart(
                    order_statuses
                )
            )

            if status_figure is not None:

                st.plotly_chart(
                    status_figure,
                    width="stretch",
                    config=chart_config,
                    key="dashboard_order_status_chart"
                )

            else:

                st.info(
                    "No order status data available."
                )

    # Recent order values.

    with value_col:

        with st.container(border=True):

            st.subheader(
                "Recent Order Values"
            )

            st.caption(
                "Recorded values of your latest orders."
            )

            value_figure = (
                create_order_value_chart(
                    recent_orders
                )
            )

            if value_figure is not None:

                st.plotly_chart(
                    value_figure,
                    width="stretch",
                    config=chart_config,
                    key="dashboard_order_value_chart"
                )

                total_value = sum(
                    value_figure.data[0].y
                )

                st.metric(
                    label="Total Recent Order Value",
                    value=format_currency(
                        total_value
                    )
                )

                st.caption(
                    "Includes recorded order values "
                    "regardless of payment or return status."
                )

            else:

                st.info(
                    "No valid order values available."
                )

    st.divider()


# =====================================================
# 5J. RECENT SHOPPING CART ITEM CARD
# =====================================================

def render_recent_cart_item(item):

    product = str(
        item.get("product") or "Unknown Product"
    )

    quantity = item.get(
        "quantity",
        0
    )

    unit_price = format_metric_currency(
        item.get("unit_price")
    )

    total_price = format_metric_currency(
        item.get("total_price")
    )

    added_date = format_dashboard_date(
        item.get("added_at")
    )

    status = str(
        item.get("status") or "Unknown"
    )

    product_icon = get_product_icon(
        product_name=product
    )

    with st.container(border=True):

        icon_col, info_col, price_col = st.columns(
            [1, 4, 2],
            gap="small"
        )

        with icon_col:

            st.markdown(
                f"## {product_icon}"
            )

        with info_col:

            st.text(product)

            st.caption(
                f"Quantity: {quantity}"
            )

            st.caption(
                f"Unit Price: {unit_price}"
            )

            st.caption(
                f"Added: {added_date}"
            )

        with price_col:

            st.markdown(
                f"### {total_price}"
            )

            st.markdown(
                status_badge(status),
                unsafe_allow_html=True
            )


# =====================================================
# 5K. SHOPPING CART SUMMARY
# =====================================================

def render_dashboard_cart_summary(summary):

    render_page_header(
        title="Shopping Cart Summary",
        subtitle=(
            "Review your recently added products "
            "and current cart value."
        ),
        icon="🛒"
    )

    errors = summary.get(
        "errors",
        {}
    )

    # Handle unavailable API data.

    if "cart" in errors:

        render_empty_state(
            title="Shopping Cart Unavailable",
            description=(
                "Unable to retrieve your shopping "
                "cart. Please refresh and try again."
            ),
            icon="⚠️"
        )

        return

    statistics = summary.get(
        "statistics",
        {}
    )

    cart_records = statistics.get(
        "cart_records"
    )

    cart_quantity = statistics.get(
        "cart_quantity"
    )

    cart_total = statistics.get(
        "cart_total"
    )

    recent_cart_items = summary.get(
        "recent_cart_items",
        []
    )

    # Display only active shopping cart records.

    active_items = [
        item
        for item in recent_cart_items
        if item.get("status") == "Active"
    ]

    # Shopping cart metric cards.

    col1, col2, col3 = st.columns(
        3,
        gap="medium"
    )

    with col1:

        render_metric_card(
            label="Cart Records",
            value=format_metric_value(
                cart_records
            ),
            icon="🛍️",
            description="Active cart records",
            accent="primary"
        )

    with col2:

        render_metric_card(
            label="Total Quantity",
            value=format_metric_value(
                cart_quantity
            ),
            icon="📦",
            description="Total units in your cart",
            accent="info"
        )

    with col3:

        render_metric_card(
            label="Cart Value",
            value=format_metric_currency(
                cart_total
            ),
            icon="💳",
            description="Current cart subtotal",
            accent="success"
        )

    # Handle an empty shopping cart.

    if cart_records == 0:

        render_empty_state(
            title="Your Shopping Cart Is Empty",
            description=(
                "Explore our product catalogue "
                "and add your favourite products."
            ),
            icon="🛒"
        )

        st.button(
            "🛍️ Explore Products",
            key="dashboard_empty_cart_shop",
            width="stretch",
            type="primary",
            on_click=set_current_page,
            args=("Product Catalogue",)
        )

        st.divider()

        return

    # Display recently added active items.

    if active_items:

        st.caption(
            f"Showing {len(active_items)} "
            f"of {cart_records} active cart records"
        )

        for item in active_items:

            render_recent_cart_item(item)

    else:

        st.info(
            "No recent active cart items are available. "
            "Open your shopping cart to review all items."
        )

    # Display the complete active cart subtotal.

    st.divider()

    total_col, amount_col = st.columns(
        [3, 2]
    )

    with total_col:

        st.subheader(
            "Current Cart Total"
        )

        st.caption(
            "Subtotal before shipping or other "
            "checkout adjustments."
        )

    with amount_col:

        st.metric(
            label="Cart Subtotal",
            value=format_metric_currency(
                cart_total
            )
        )

    # Navigation buttons.

    cart_col, shop_col = st.columns(
        2,
        gap="medium"
    )

    with cart_col:

        st.button(
            "🛒 View Shopping Cart",
            key="dashboard_view_shopping_cart",
            width="stretch",
            type="primary",
            on_click=set_current_page,
            args=("Shopping Cart",)
        )

    with shop_col:

        st.button(
            "🛍️ Continue Shopping",
            key="dashboard_continue_shopping",
            width="stretch",
            on_click=set_current_page,
            args=("Product Catalogue",)
        )

    st.divider()


# =====================================================
# 5L. SUPPORT TICKET NAVIGATION
# =====================================================

def open_dashboard_ticket(ticket_id=""):

    if set_current_page("Support Tickets"):

        st.session_state["selected_ticket_id"] = (
            str(ticket_id)
        )


# =====================================================
# 5M. SUPPORT TICKET EMAIL STATUS
# =====================================================

def format_ticket_email_status(email_status):

    status = str(
        email_status or "Unknown"
    ).strip()

    status_messages = {
        "Dry Run": "Dry Run - No emails sent",
        "Sent": "Email notification sent",
        "Pending": "Email notification pending",
        "Processing": "Email notification processing",
        "Partial": "Email notification partially completed",
        "Failed": "Email notification failed"
    }

    return status_messages.get(
        status,
        "Email notification status unavailable"
    )


# =====================================================
# 5N. RECENT SUPPORT TICKET CARD
# =====================================================

def render_recent_ticket_card(ticket):

    ticket_id = str(
        ticket.get("ticket_id") or ""
    )

    subject = str(
        ticket.get("subject") or "Support Request"
    )

    category = str(
        ticket.get("category") or "General Enquiry"
    )

    priority = str(
        ticket.get("priority") or "Unknown"
    )

    status = str(
        ticket.get("status") or "Unknown"
    )

    order_id = str(
        ticket.get("order_id") or "Not applicable"
    )

    created_date = format_dashboard_date(
        ticket.get("created_at")
    )

    updated_date = format_dashboard_date(
        ticket.get("updated_at")
    )

    email_status = format_ticket_email_status(
        ticket.get("email_status")
    )

    with st.container(border=True):

        info_col, status_col = st.columns(
            [4, 1],
            gap="small"
        )

        with info_col:

            st.markdown(
                f"**{safe_text(subject)}**"
            )

            st.caption(
                f"Ticket ID: {ticket_id}"
            )

        with status_col:

            st.markdown(
                status_badge(status),
                unsafe_allow_html=True
            )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.caption("Category")

            st.text(category)

            st.caption("Related Order")

            st.text(order_id)

            st.caption("Created Date")

            st.text(created_date)

        with col2:

            st.caption("Priority")

            st.markdown(
                status_badge(priority),
                unsafe_allow_html=True
            )

            st.caption("Last Updated")

            st.text(updated_date)

        st.caption(
            f"Email Status: {email_status}"
        )

        st.button(
            "🎫 View Ticket Details",
            key=f"dashboard_ticket_details_{ticket_id}",
            width="stretch",
            disabled=not bool(ticket_id),
            on_click=open_dashboard_ticket,
            args=(ticket_id,)
        )


# =====================================================
# 5O. SUPPORT TICKETS SUMMARY
# =====================================================

def render_dashboard_ticket_summary(summary):

    render_page_header(
        title="Support Tickets Summary",
        subtitle=(
            "Track your customer support requests "
            "and their resolution status."
        ),
        icon="🎫"
    )

    errors = summary.get(
        "errors",
        {}
    )

    # Handle unavailable ticket information.

    if "tickets" in errors:

        render_empty_state(
            title="Support Tickets Unavailable",
            description=(
                "Unable to retrieve your support "
                "tickets. Please refresh and try again."
            ),
            icon="⚠️"
        )

        return

    statistics = summary.get(
        "statistics",
        {}
    )

    total_tickets = statistics.get(
        "total_tickets"
    )

    open_tickets = statistics.get(
        "open_tickets"
    )

    resolved_tickets = statistics.get(
        "resolved_tickets"
    )

    recent_tickets = summary.get(
        "recent_tickets",
        []
    )

    # Support ticket metric cards.

    col1, col2, col3 = st.columns(
        3,
        gap="medium"
    )

    with col1:

        render_metric_card(
            label="Total Tickets",
            value=format_metric_value(
                total_tickets
            ),
            icon="🎫",
            description="All support requests",
            accent="primary"
        )

    with col2:

        render_metric_card(
            label="Open Tickets",
            value=format_metric_value(
                open_tickets
            ),
            icon="📂",
            description="Unresolved support requests",
            accent="info"
        )

    with col3:

        render_metric_card(
            label="Resolved Tickets",
            value=format_metric_value(
                resolved_tickets
            ),
            icon="✅",
            description="Successfully resolved tickets",
            accent="success"
        )

    # Handle empty ticket history.

    if total_tickets == 0:

        render_empty_state(
            title="No Support Tickets Yet",
            description=(
                "Your support requests will appear "
                "here whenever you need assistance."
            ),
            icon="🎫"
        )

        st.button(
            "🎧 Get Customer Support",
            key="dashboard_empty_ticket_support",
            width="stretch",
            type="primary",
            on_click=open_dashboard_ticket,
            args=("",)
        )

        st.divider()

        return

    # Display recent support ticket cards.

    if recent_tickets:

        st.caption(
            f"Showing {len(recent_tickets)} "
            f"of {total_tickets} support tickets"
        )

        for ticket in recent_tickets:

            render_recent_ticket_card(ticket)

    else:

        st.info(
            "No recent ticket records available. "
            "Open Support Tickets to review all requests."
        )

    # Navigation buttons.

    ticket_col, support_col = st.columns(
        2,
        gap="medium"
    )

    with ticket_col:

        st.button(
            "🎫 View All Tickets",
            key="dashboard_view_all_tickets",
            width="stretch",
            type="primary",
            on_click=open_dashboard_ticket,
            args=("",)
        )

    with support_col:

        st.button(
            "🎧 Get Support",
            key="dashboard_get_customer_support",
            width="stretch",
            on_click=open_dashboard_ticket,
            args=("",)
        )

    st.divider()


# =====================================================
# 5P. RETURN REQUEST NAVIGATION
# =====================================================

def open_dashboard_return(return_id=""):

    if set_current_page("Returns & Refunds"):

        st.session_state["selected_return_id"] = (
            str(return_id)
        )


# =====================================================
# 5Q. RETURN REQUEST AMOUNT FORMATTING
# =====================================================

def format_return_request_amount(return_request):

    request_type = str(
        return_request.get("request_type") or ""
    )

    if request_type == "Replacement":

        return "Replacement"

    if request_type == "Refund":

        return format_metric_currency(
            return_request.get("refund_amount")
        )

    return "Not available"


# =====================================================
# 5R. RETURN STATUS MESSAGE
# =====================================================

def get_return_status_message(
    status,
    request_type
):

    status_messages = {

        "Requested": (
            "Your request is awaiting review."
        ),

        "Under Review": (
            "Your request is currently under review."
        ),

        "Rejected": (
            "Your request was not approved. "
            "Contact support for further assistance."
        ),

        "Pickup Scheduled": (
            "Product pickup has been scheduled."
        ),

        "Product Received": (
            "The returned product has been received."
        ),

        "Refunded": (
            "Refund marked as completed "
            "in the demo system."
        ),

        "Replaced": (
            "Replacement marked as completed "
            "in the demo system."
        )
    }

    if status == "Approved":

        if request_type == "Refund":

            return (
                "Refund approved. Payment "
                "completion is not yet confirmed."
            )

        if request_type == "Replacement":

            return (
                "Replacement approved. "
                "Delivery completion is not yet confirmed."
            )

        return "Return request approved."

    return status_messages.get(
        status,
        "Return status information unavailable."
    )


# =====================================================
# 5S. RECENT RETURN REQUEST CARD
# =====================================================

def render_recent_return_card(return_request):

    return_id = str(
        return_request.get("return_id") or ""
    )

    order_id = str(
        return_request.get("order_id") or "Not available"
    )

    product = str(
        return_request.get("product") or "Unknown Product"
    )

    quantity = return_request.get(
        "quantity",
        0
    )

    request_type = str(
        return_request.get("request_type") or "Unknown"
    )

    status = str(
        return_request.get("status") or "Unknown"
    )

    reason = str(
        return_request.get("reason") or "Not available"
    )

    remarks = str(
        return_request.get("remarks") or ""
    )

    created_date = format_dashboard_date(
        return_request.get("created_at")
    )

    updated_date = format_dashboard_date(
        return_request.get("updated_at")
    )

    request_amount = format_return_request_amount(
        return_request
    )

    status_message = get_return_status_message(
        status,
        request_type
    )

    product_icon = get_product_icon(
        product_name=product
    )

    with st.container(border=True):

        icon_col, info_col, amount_col = st.columns(
            [1, 4, 2],
            gap="small"
        )

        with icon_col:

            st.markdown(
                f"## {product_icon}"
            )

        with info_col:

            st.text(product)

            st.caption(
                f"Return ID: {return_id}"
            )

        with amount_col:

            st.markdown(
                f"### {request_amount}"
            )

            st.markdown(
                status_badge(status),
                unsafe_allow_html=True
            )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.caption("Related Order")

            st.text(order_id)

            st.caption("Quantity")

            st.text(str(quantity))

            st.caption("Requested Date")

            st.text(created_date)

        with col2:

            st.caption("Request Type")

            st.text(request_type)

            st.caption("Last Updated")

            st.text(updated_date)

        st.caption("Return Reason")

        st.text(reason)

        if remarks.strip():

            st.caption("Latest Remarks")

            st.text(remarks)

        st.caption(status_message)

        st.button(
            "🔄 View Return Details",
            key=f"dashboard_return_details_{return_id}",
            width="stretch",
            disabled=not bool(return_id),
            on_click=open_dashboard_return,
            args=(return_id,)
        )


# =====================================================
# 5T. RETURNS AND REFUNDS SUMMARY
# =====================================================

def render_dashboard_return_summary(summary):

    render_page_header(
        title="Returns & Refunds Summary",
        subtitle=(
            "Monitor your return requests, "
            "replacements and refund approval status."
        ),
        icon="🔄"
    )

    errors = summary.get(
        "errors",
        {}
    )

    # Handle unavailable return information.

    if "returns" in errors:

        render_empty_state(
            title="Return Requests Unavailable",
            description=(
                "Unable to retrieve your return "
                "requests. Please refresh and try again."
            ),
            icon="⚠️"
        )

        return

    statistics = summary.get(
        "statistics",
        {}
    )

    total_returns = statistics.get(
        "total_returns"
    )

    approved_refunds = statistics.get(
        "approved_refunds"
    )

    return_statuses = statistics.get(
        "return_statuses",
        {}
    )

    approved_requests = return_statuses.get(
        "Approved",
        0
    )

    recent_returns = summary.get(
        "recent_returns",
        []
    )

    # Return request metric cards.

    col1, col2, col3 = st.columns(
        3,
        gap="medium"
    )

    with col1:

        render_metric_card(
            label="Return Requests",
            value=format_metric_value(
                total_returns
            ),
            icon="🔄",
            description="All refund and replacement requests",
            accent="primary"
        )

    with col2:

        render_metric_card(
            label="Approved Requests",
            value=format_metric_value(
                approved_requests
            ),
            icon="📋",
            description="Requests currently marked Approved",
            accent="info"
        )

    with col3:

        render_metric_card(
            label="Approved Refunds",
            value=format_metric_currency(
                approved_refunds
            ),
            icon="💰",
            description="Approved amounts, not confirmed payments",
            accent="success"
        )

    # Handle empty return history.

    if total_returns == 0:

        render_empty_state(
            title="No Return Requests Yet",
            description=(
                "Your refund and replacement "
                "requests will appear here."
            ),
            icon="🔄"
        )

        st.button(
            "🔄 Request a Return",
            key="dashboard_empty_return_request",
            width="stretch",
            type="primary",
            on_click=open_dashboard_return,
            args=("",)
        )

        st.divider()

        return

    # Display recent return request cards.

    if recent_returns:

        st.caption(
            f"Showing {len(recent_returns)} "
            f"of {total_returns} return requests"
        )

        for return_request in recent_returns:

            render_recent_return_card(
                return_request
            )

    else:

        st.info(
            "No recent return records available. "
            "Open Returns & Refunds to review all requests."
        )

    st.caption(
        "Refund approval does not indicate payment "
        "completion. This portal uses demo transactions."
    )

    # Navigation buttons.

    return_col, request_col = st.columns(
        2,
        gap="medium"
    )

    with return_col:

        st.button(
            "🔄 View All Returns",
            key="dashboard_view_all_returns",
            width="stretch",
            type="primary",
            on_click=open_dashboard_return,
            args=("",)
        )

    with request_col:

        st.button(
            "📋 Request a Return",
            key="dashboard_create_return_request",
            width="stretch",
            on_click=open_dashboard_return,
            args=("",)
        )

    st.divider()


# =====================================================
# 5U. DASHBOARD AI ASSISTANT SECTION
# =====================================================

def render_dashboard_ai_assistant():

    render_page_header(
        title="Your Intelligent Shopping Assistant",
        subtitle=(
            "Get personalised shopping and customer "
            "support assistance through our AI agents."
        ),
        icon="🤖"
    )

    # Reuse the existing styled AI banner.

    render_ai_banner()

    # AI assistant capabilities.

    capabilities = [
        {
            "title": "Order Tracking",
            "description": (
                "Check order status, tracking details "
                "and expected delivery dates."
            ),
            "icon": "📦"
        },
        {
            "title": "Shopping Assistance",
            "description": (
                "Explore products, check availability "
                "and manage your shopping cart."
            ),
            "icon": "🛒"
        },
        {
            "title": "Customer Support",
            "description": (
                "Find answers to frequently asked "
                "questions and manage support tickets."
            ),
            "icon": "🎧"
        },
        {
            "title": "Returns & Refunds",
            "description": (
                "Understand return policies and "
                "review refund or replacement requests."
            ),
            "icon": "🔄"
        }
    ]

    # Display four capability cards.

    for row_start in range(
        0,
        len(capabilities),
        2
    ):

        columns = st.columns(
            2,
            gap="medium"
        )

        row_capabilities = capabilities[
            row_start:row_start + 2
        ]

        for column, capability in zip(
            columns,
            row_capabilities
        ):

            with column:

                render_info_card(
                    title=capability["title"],
                    description=capability["description"],
                    icon=capability["icon"]
                )

    # Supported interaction modes.

    with st.container(border=True):

        st.subheader(
            "AI Interaction Modes"
        )

        chat_col, voice_col = st.columns(
            2,
            gap="medium"
        )

        with chat_col:

            st.markdown("### 💬 Text Chat")

            st.caption(
                "Type your questions and receive "
                "AI-powered customer support."
            )

        with voice_col:

            st.markdown("### 🎙️ Voice Assistance")

            st.caption(
                "Record your question, review the "
                "transcription and submit it to the assistant."
            )

        st.info(
            "Text chat and voice interaction will "
            "be available when the AI Assistant "
            "page is completed."
        )

    # Navigation to AI Assistant.

    st.button(
        "🤖 Open AI Assistant",
        key="dashboard_open_ai_assistant",
        width="stretch",
        type="primary",
        on_click=set_current_page,
        args=("AI Assistant",)
    )

    st.caption(
        "Powered by CrewAI, FastAPI, OpenAI "
        "and FAISS RAG."
    )

    st.caption(
        "Demo environment: No real payments or "
        "automatic email transmissions from this dashboard."
    )

    st.divider()

# =====================================================
# 6. MAIN DASHBOARD PAGE
# =====================================================

def render_dashboard(
    customer_id,
    customer_name
):

    render_dashboard_welcome(
        customer_id,
        customer_name
    )

    render_dashboard_header()

    # Retrieve fresh data on every dashboard rerun.
    # Clicking Refresh Data also triggers a rerun.

    with st.spinner(
        "Loading your dashboard..."
    ):

        summary = get_dashboard_summary(
            customer_id
        )

    if not summary.get("success"):

        st.error(
            summary.get(
                "message",
                "Unable to retrieve dashboard data."
            )
        )

        render_empty_state(
            title="Dashboard Unavailable",
            description=(
                "Please refresh the dashboard "
                "or check the backend connection."
            ),
            icon="⚠️"
        )

        return

    statistics = summary.get(
        "statistics",
        {}
    )

    render_dashboard_metrics(
        statistics
    )

    render_dashboard_data_status(
        summary
    )

    st.divider()

    render_dashboard_quick_actions()

    render_dashboard_recent_orders(summary)

    render_dashboard_order_analytics(summary)

    render_dashboard_cart_summary(summary)

    render_dashboard_ticket_summary(summary)

    render_dashboard_return_summary(summary)

    render_dashboard_ai_assistant()

    # All customer dashboard sections integrated.
    # Step 14.5E.6 - Automated integration testing.
