
# =====================================================
# SHOPSPHERE - MAIN STREAMLIT APPLICATION
# =====================================================

import logging
import importlib

import streamlit as st

from frontend.config import (
    APP_NAME,
    APP_VERSION,
    APP_TAGLINE,
    PAGE_ICON,
    PAGE_LAYOUT,
    DEMO_MODE,
    ADMIN_ENABLED,
    ADMIN_PAGE_NAME,
    NAVIGATION_ITEMS
)

from frontend.components.ui_components import (
    load_global_css,
    render_page_header,
    render_hero,
    render_info_card,
    render_empty_state,
    render_footer
)

from frontend.components.sidebar import (
    render_sidebar
)

from frontend.session_state import (
    initialize_session_state,
    get_current_page,
    get_active_customer,
    get_allowed_pages,
    set_current_page,
    consume_flash_message
)


# =====================================================
# 1. LOGGING CONFIGURATION
# =====================================================

logger = logging.getLogger(__name__)


# =====================================================
# 2. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title=f"{APP_NAME} - Customer Portal",
    page_icon=PAGE_ICON,
    layout=PAGE_LAYOUT,
    initial_sidebar_state="expanded"
)


# =====================================================
# 3. PAGE ROUTING CONFIGURATION
# =====================================================

PAGE_ROUTES = {

    "Dashboard": (
        "frontend.views.dashboard",
        "render_dashboard"
    ),

    "Product Catalogue": (
        "frontend.views.products",
        "render_products"
    ),

    "My Orders": (
        "frontend.views.orders",
        "render_orders"
    ),

    "Shopping Cart": (
        "frontend.views.cart",
        "render_cart"
    ),

    "Track Order": (
        "frontend.views.tracking",
        "render_tracking"
    ),

    "Returns & Refunds": (
        "frontend.views.returns",
        "render_returns"
    ),

    "Support Tickets": (
        "frontend.views.tickets",
        "render_tickets"
    ),

    "Help Centre": (
        "frontend.views.help_centre",
        "render_help_centre"
    ),

    "AI Assistant": (
        "frontend.views.ai_assistant",
        "render_ai_assistant"
    ),

    "My Profile": (
        "frontend.views.profile",
        "render_profile"
    ),

    "Admin Dashboard": (
        "frontend.views.admin",
        "render_admin"
    )
}


# =====================================================
# 4. PAGE DESCRIPTIONS
# =====================================================

PAGE_DESCRIPTIONS = {

    "Dashboard":
        "View your shopping activity, orders, "
        "support tickets and account summary.",

    "Product Catalogue":
        "Explore available products and add "
        "your favourite items to the shopping cart.",

    "My Orders":
        "View your order history, payment "
        "details and current order status.",

    "Shopping Cart":
        "Review your selected products, "
        "quantities and total cart value.",

    "Track Order":
        "Track your order through each "
        "delivery stage.",

    "Returns & Refunds":
        "Submit eligible return requests "
        "and monitor refund or replacement status.",

    "Support Tickets":
        "Create support requests and "
        "monitor their resolution status.",

    "Help Centre":
        "Search our knowledge base for "
        "answers to frequently asked questions.",

    "AI Assistant":
        "Chat with our CrewAI-powered "
        "customer support assistant.",

    "My Profile":
        "View your customer identity "
        "and account information.",

    "Admin Dashboard":
        "Manage customer support tickets "
        "and return requests."
}


# =====================================================
# 5. FLASH NOTIFICATIONS
# =====================================================

def render_flash_message():

    flash = consume_flash_message()

    if not flash:

        return

    message = flash.get("message", "")

    message_type = flash.get("type", "info")

    if not message:

        return

    notification_functions = {
        "success": st.success,
        "error": st.error,
        "warning": st.warning,
        "info": st.info
    }

    notify = notification_functions.get(
        message_type,
        st.info
    )

    notify(message)


# =====================================================
# 6. APPLICATION STATUS BANNER
# =====================================================

def render_application_status():

    if DEMO_MODE:

        st.caption(
            f"{APP_NAME} v{APP_VERSION} | "
            "Demonstration Mode | "
            "No real payments or transactions"
        )


# =====================================================
# 7. BACKEND OFFLINE SCREEN
# =====================================================

def render_backend_offline():

    render_page_header(
        "Connection Unavailable",
        "Unable to connect to the ShopSphere backend.",
        "⚠️"
    )

    render_empty_state(
        "Backend Offline",
        "Please ensure the FastAPI server "
        "is running on port 8000.",
        "🔌"
    )

    st.info(
        "Start the FastAPI backend and use "
        "Refresh Connection in the sidebar."
    )

    st.code(
        "python -m uvicorn app.api:app "
        "--host 127.0.0.1 --port 8000 --reload",
        language="bash"
    )


# =====================================================
# 8. CUSTOMER UNAVAILABLE SCREEN
# =====================================================

def render_customer_unavailable():

    render_page_header(
        "Customer Unavailable",
        "Customer information could not be loaded.",
        "👤"
    )

    render_empty_state(
        "No Customer Available",
        "Refresh the connection to retrieve "
        "available customer records.",
        "👥"
    )


# =====================================================
# 9. TEMPORARY PAGE PLACEHOLDER
# =====================================================

def render_page_placeholder(
    page_name,
    customer_id,
    customer_name
):

    icon = NAVIGATION_ITEMS.get(
        page_name,
        "📄"
    )

    description = PAGE_DESCRIPTIONS.get(
        page_name,
        ""
    )

    if page_name == "Dashboard":

        render_hero(
            f"Welcome, {customer_name}!",
            APP_TAGLINE
        )

        col1, col2 = st.columns(2)

        with col1:

            render_info_card(
                "Active Customer",
                f"{customer_name} | {customer_id}",
                "👤"
            )

        with col2:

            render_info_card(
                "System Connection",
                "FastAPI backend connected successfully.",
                "🔌"
            )

    render_page_header(
        page_name,
        description,
        icon
    )

    st.info(
        "This page is currently under development. "
        "Navigation and customer session "
        "management are available."
    )

    render_empty_state(
        f"{page_name} - Coming Soon",
        "The complete page functionality "
        "will be added in the upcoming "
        "development steps.",
        "🚧"
    )


# =====================================================
# 10. DYNAMIC PAGE ROUTER
# =====================================================

def render_selected_page(
    page_name,
    customer_id,
    customer_name
):

    allowed_pages = get_allowed_pages()

    if page_name not in allowed_pages:

        page_name = "Dashboard"

        set_current_page(page_name)

    if (
        page_name == ADMIN_PAGE_NAME
        and not ADMIN_ENABLED
    ):

        st.error(
            "Admin Dashboard is not enabled."
        )

        return

    route = PAGE_ROUTES.get(page_name)

    if route is None:

        st.error("Page route not available.")

        return

    module_name, function_name = route

    try:

        page_module = importlib.import_module(
            module_name
        )

        page_renderer = getattr(
            page_module,
            function_name,
            None
        )

        if not callable(page_renderer):

            render_page_placeholder(
                page_name,
                customer_id,
                customer_name
            )

            return

        # All page renderers will use this
        # common function signature.

        page_renderer(
            customer_id=customer_id,
            customer_name=customer_name
        )

    except Exception:

        logger.exception(
            "Unable to render page: %s",
            page_name
        )

        st.error(
            "Unable to load this page. "
            "Please try again or select "
            "another navigation option."
        )


# =====================================================
# 11. MAIN APPLICATION
# =====================================================

def main():

    initialize_session_state()

    load_global_css()

    sidebar_context = render_sidebar()

    render_flash_message()

    render_application_status()

    # Prevent customer-specific page rendering
    # when the backend is unavailable.

    if not sidebar_context.get("backend_online"):

        render_backend_offline()

        render_footer()

        return

    if not sidebar_context.get("customers_ready"):

        render_customer_unavailable()

        render_footer()

        return

    customer = get_active_customer()

    customer_id = customer.get(
        "customer_id",
        ""
    )

    customer_name = customer.get(
        "customer_name",
        ""
    )

    if not customer_id or not customer_name:

        render_customer_unavailable()

        render_footer()

        return

    current_page = get_current_page()

    render_selected_page(
        current_page,
        customer_id,
        customer_name
    )

    render_footer()


# =====================================================
# 12. APPLICATION ENTRY POINT
# =====================================================

if __name__ == "__main__":

    main()
