
import os
from pathlib import Path

from dotenv import load_dotenv


# =====================================================
# PROJECT PATH CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = BASE_DIR / "frontend"

ASSETS_DIR = BASE_DIR / "assets"

STYLES_DIR = FRONTEND_DIR / "styles"

THEME_FILE = STYLES_DIR / "theme.css"

load_dotenv(BASE_DIR / ".env")


# =====================================================
# APPLICATION CONFIGURATION
# =====================================================

APP_NAME = "ShopSphere"

APP_TAGLINE = "Your Intelligent Shopping Companion"

APP_VERSION = "1.0.0"

APP_CURRENCY = "INR"

CURRENCY_SYMBOL = "₹"

PAGE_ICON = "🛍️"

PAGE_LAYOUT = "wide"

DEMO_MODE = True


# =====================================================
# FASTAPI CONFIGURATION
# =====================================================

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

API_TIMEOUT = 30

CHAT_TIMEOUT = 240

VOICE_TIMEOUT = 120

HEALTH_TIMEOUT = 5

MAX_AUDIO_SIZE = 25_000_000


# =====================================================
# CUSTOMER CONFIGURATION
# =====================================================

DEFAULT_CUSTOMER_ID = "CUST-004"

CUSTOMER_IDS = [
    f"CUST-{number:03d}"
    for number in range(1, 11)
]


# =====================================================
# CUSTOMER PORTAL NAVIGATION
# =====================================================

NAVIGATION_ITEMS = {
    "Dashboard": "🏠",
    "Product Catalogue": "🛍️",
    "My Orders": "📦",
    "Shopping Cart": "🛒",
    "Track Order": "🚚",
    "Returns & Refunds": "🔄",
    "Support Tickets": "🎫",
    "Help Centre": "❓",
    "AI Assistant": "🤖",
    "My Profile": "👤"
}


# =====================================================
# ADMIN CONFIGURATION
# =====================================================

ADMIN_PAGE_NAME = "Admin Dashboard"

ADMIN_PAGE_ICON = "⚙️"

# Admin access will be developed separately in Step 16.

ADMIN_ENABLED = True


# =====================================================
# DARK 3D THEME CONFIGURATION
# =====================================================

THEME_COLORS = {
    "background": "#090E1C",
    "sidebar": "#0E1629",
    "card": "#111A30",
    "card_secondary": "#1A2740",
    "primary": "#8B5CF6",
    "secondary": "#22D3EE",
    "accent": "#6366F1",
    "text": "#E9EFFF",
    "muted_text": "#AAB7D0",
    "border": "#2B3A55",
    "success": "#22C55E",
    "warning": "#F59E0B",
    "error": "#EF4444",
    "info": "#38BDF8"
}


# =====================================================
# ORDER STATUS CONFIGURATION
# =====================================================

ORDER_TRACKING_STAGES = [
    "Processing",
    "Shipped",
    "In Transit",
    "Out for Delivery",
    "Delivered"
]

ORDER_STATUS_COLORS = {
    "Processing": "#F59E0B",
    "Shipped": "#38BDF8",
    "In Transit": "#8B5CF6",
    "Out for Delivery": "#22D3EE",
    "Delivered": "#22C55E",
    "Cancelled": "#EF4444",
    "Returned": "#94A3B8",
    "Payment Pending": "#F59E0B"
}


# =====================================================
# SUPPORT TICKET CONFIGURATION
# =====================================================

TICKET_CATEGORIES = [
    "Damaged Product",
    "Delivery Delay",
    "Missing Product",
    "Wrong Product",
    "Payment Issue",
    "Refund Issue",
    "Warranty Issue",
    "Order Cancellation",
    "Account Issue",
    "General Enquiry"
]

TICKET_PRIORITIES = [
    "Low",
    "Medium",
    "High",
    "Urgent"
]

TICKET_STATUS_COLORS = {
    "Open": "#38BDF8",
    "In Progress": "#F59E0B",
    "Awaiting Customer": "#8B5CF6",
    "Resolved": "#22C55E",
    "Closed": "#94A3B8"
}


# =====================================================
# RETURN AND REFUND CONFIGURATION
# =====================================================

RETURN_REQUEST_TYPES = [
    "Refund",
    "Replacement"
]

RETURN_STATUS_COLORS = {
    "Requested": "#38BDF8",
    "Under Review": "#F59E0B",
    "Approved": "#22C55E",
    "Rejected": "#EF4444",
    "Pickup Scheduled": "#8B5CF6",
    "Product Received": "#22D3EE",
    "Refunded": "#22C55E",
    "Replaced": "#22C55E"
}


# =====================================================
# AI ASSISTANT CONFIGURATION
# =====================================================

AI_ASSISTANT_NAME = "ShopSphere AI"

AI_WELCOME_MESSAGE = (
    "Hello! Welcome to ShopSphere. "
    "I can help you track orders, explore products, "
    "manage your shopping cart, understand return policies "
    "and create customer support requests."
)

AI_SUGGESTED_QUERIES = [
    "Show my recent orders.",
    "Track my order ORD-1004.",
    "Show my shopping cart.",
    "What is your return policy?",
    "Show my support tickets.",
    "What is the price of the Noise Smartwatch?"
]
