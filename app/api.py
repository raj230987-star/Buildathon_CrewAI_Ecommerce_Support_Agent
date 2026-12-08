
import os
from fastapi import UploadFile, File
from starlette.concurrency import run_in_threadpool

from app.schemas import TranscriptionResponse

from tools.voice_tools import (
    transcribe_audio,
    MAX_AUDIO_SIZE
)

from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Query, Path as APIPath

from app.schemas import (
    HealthResponse,
    ChatRequest,
    ChatResponse
)

from agents.multi_agent_system import (
    run_multi_agent_system,
    validate_customer
)

from tools.product_tools import product_query_fetch
from app.schemas import CartAddRequest

from tools.order_tools import order_query_fetch
from tools.cart_tools import cart_query_fetch
from tools.catalog_cart_tools import add_product_to_cart

from app.schemas import FAQSearchRequest, TicketCreateRequest

from tools.faq_tools import faq_rag_search

from tools.ticket_tools import (
    create_support_ticket,
    get_customer_tickets
)
from app.schemas import EscalationRequest
from tools.gmail_tools import gmail_escalate

from app.schemas import ReturnCreateRequest

from tools.return_tools import (
    create_return_request,
    get_customer_returns
)
# =====================================================
# ENVIRONMENT CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

APP_NAME = os.getenv(
    "APP_NAME",
    "Ecommerce Support Agent"
)

APP_VERSION = "1.0.0"

API_HOST = os.getenv(
    "API_HOST",
    "127.0.0.1"
)

API_PORT = int(
    os.getenv("API_PORT", "8000")
)


# =====================================================
# FASTAPI APPLICATION
# =====================================================

app = FastAPI(
    title="ShopSphere - Ecommerce Support API",

    description=(
        "AI-powered ecommerce customer support backend "
        "using CrewAI multi-agent architecture, "
        "FastAPI, Excel databases, FAISS RAG "
        "and Gmail integration."
    ),

    version=APP_VERSION,

    docs_url="/docs",

    redoc_url="/redoc"
)


# =====================================================
# ROOT ENDPOINT
# =====================================================

@app.get("/", tags=["System"])
def root():

    return {
        "success": True,
        "message": "Welcome to ShopSphere Ecommerce Support API",
        "app_name": APP_NAME,
        "version": APP_VERSION,
        "documentation": "/docs",
        "health_check": "/health"
    }


# =====================================================
# HEALTH CHECK ENDPOINT
# =====================================================

@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"]
)
def health_check():

    return HealthResponse(
        status="healthy",
        app_name=APP_NAME,
        version=APP_VERSION,
        email_mode=os.getenv(
            "EMAIL_MODE",
            "dry_run"
        ).strip().lower()
    )

# =====================================================
# MULTI-AGENT AI CHAT ENDPOINT
# =====================================================

@app.post(
    "/chat",
    response_model=ChatResponse,
    tags=["AI Assistant"],
    summary="Process customer queries using CrewAI"
)
def chat(request: ChatRequest):

    try:

        result = run_multi_agent_system(
            customer_id=request.customer_id,
            customer_query=request.customer_query
        )

        return ChatResponse.model_validate(result)

    except Exception as error:

        print(
            "Chat endpoint error:",
            type(error).__name__
        )

        return ChatResponse(
            success=False,
            customer_id=request.customer_id,
            customer_query=request.customer_query,
            route="",
            agents_used=[],
            partial_failure=False,
            response=(
                "The AI assistant could not process "
                "your request. If you requested an action, "
                "please verify its current status "
                "before trying again."
            )
        )


# =====================================================
# PRODUCT API ENDPOINT
# =====================================================

@app.get(
    "/products",
    tags=["Products"],
    summary="Retrieve or search available products"
)
def get_products(
    product_id: str = Query(
        default="",
        max_length=8
    ),
    search_query: str = Query(
        default="",
        max_length=200
    )
):

    try:

        return product_query_fetch(
            product_id=product_id.strip().upper(),
            search_query=search_query.strip()
        )

    except Exception as error:

        print(
            "Product endpoint error:",
            type(error).__name__
        )

        return {
            "success": False,
            "total_products": 0,
            "products": [],
            "message": "Product information is temporarily unavailable."
        }


# =====================================================
# CUSTOMER API ENDPOINT
# =====================================================

@app.get(
    "/customers/{customer_id}",
    tags=["Customers"],
    summary="Retrieve basic customer profile"
)
def get_customer(
    customer_id: str = APIPath(
        ...,
        min_length=8,
        max_length=8,
        pattern=r"^CUST-\d{3}$"
    )
):

    try:

        return validate_customer(
            customer_id=customer_id.strip().upper()
        )

    except Exception as error:

        print(
            "Customer endpoint error:",
            type(error).__name__
        )

        return {
            "success": False,
            "message": "Customer information is temporarily unavailable."
        }


# =====================================================
# ORDER API ENDPOINT
# =====================================================

@app.get(
    "/orders",
    tags=["Orders"],
    summary="Retrieve customer order details"
)
def get_orders(
    customer_id: str = Query(
        ...,
        min_length=8,
        max_length=8,
        pattern=r"^CUST-\d{3}$"
    ),
    order_id: str = Query(
        default="",
        pattern=r"^(ORD-\d{4})?$"
    )
):

    try:

        return order_query_fetch(
            customer_id=customer_id,
            order_id=order_id
        )

    except Exception as error:

        print("Order endpoint error:", type(error).__name__)

        return {
            "success": False,
            "message": "Order information is temporarily unavailable."
        }


# =====================================================
# VIEW SHOPPING CART API ENDPOINT
# =====================================================

@app.get(
    "/cart",
    tags=["Shopping Cart"],
    summary="View customer shopping cart"
)
def get_cart(
    customer_id: str = Query(
        ...,
        min_length=8,
        max_length=8,
        pattern=r"^CUST-\d{3}$"
    )
):

    try:

        customer = validate_customer(customer_id)

        if not customer["success"]:
            return customer

        return cart_query_fetch(
            customer_id=customer_id
        )

    except Exception as error:

        print("Cart retrieval error:", type(error).__name__)

        return {
            "success": False,
            "message": "Shopping cart is temporarily unavailable."
        }


# =====================================================
# ADD PRODUCT TO SHOPPING CART API ENDPOINT
# =====================================================

@app.post(
    "/cart",
    tags=["Shopping Cart"],
    summary="Add a product to the shopping cart"
)
def add_to_cart(request: CartAddRequest):

    try:

        return add_product_to_cart(
            customer_id=request.customer_id,
            product_id=request.product_id,
            quantity=request.quantity
        )

    except Exception as error:

        print("Cart addition error:", type(error).__name__)

        return {
            "success": False,
            "message": (
                "Unable to confirm the cart operation. "
                "Please check your shopping cart "
                "before trying again."
            )
        }


# =====================================================
# FAQ KNOWLEDGE SEARCH API ENDPOINT
# =====================================================

@app.post(
    "/faq/search",
    tags=["FAQ and Help Centre"],
    summary="Search FAQ knowledge base using FAISS RAG"
)
def search_faq(request: FAQSearchRequest):

    try:

        return faq_rag_search(
            query=request.query,
            k=request.k
        )

    except Exception as error:

        print("FAQ search error:", type(error).__name__)

        return {
            "success": False,
            "message": "FAQ information is temporarily unavailable."
        }


# =====================================================
# VIEW CUSTOMER SUPPORT TICKETS API ENDPOINT
# =====================================================

@app.get(
    "/tickets",
    tags=["Support Tickets"],
    summary="Retrieve customer support tickets"
)
def get_tickets(
    customer_id: str = Query(
        ...,
        min_length=8,
        max_length=8,
        pattern=r"^CUST-\d{3}$"
    )
):

    try:

        customer = validate_customer(customer_id)

        if not customer["success"]:
            return customer

        return get_customer_tickets(
            customer_id=customer_id
        )

    except Exception as error:

        print("Ticket retrieval error:", type(error).__name__)

        return {
            "success": False,
            "message": "Support tickets are temporarily unavailable."
        }


# =====================================================
# CREATE SUPPORT TICKET API ENDPOINT
# =====================================================

@app.post(
    "/tickets",
    tags=["Support Tickets"],
    summary="Create a new customer support ticket"
)
def create_ticket(request: TicketCreateRequest):

    try:

        return create_support_ticket(
            customer_id=request.customer_id,
            category=request.category,
            subject=request.subject,
            description=request.description,
            order_id=request.order_id,
            priority=request.priority
        )

    except Exception as error:

        print("Ticket creation error:", type(error).__name__)

        return {
            "success": False,
            "message": (
                "Unable to confirm ticket creation. "
                "Please check your support tickets "
                "before trying again."
            )
        }

# =========================================================
# EMAIL ESCALATION ENDPOINT
# =========================================================

@app.post(
    "/escalate",
    tags=["Email Escalation"],
    summary="Escalate a customer support ticket"
)
def escalate_support_ticket(request: EscalationRequest):

    try:
        result = gmail_escalate(
            customer_id=request.customer_id,
            ticket_id=request.ticket_id
        )

        # Return only customer-facing information.
        # Internal email content is not exposed.

        support_email = result.get("support_email") or {}
        acknowledgement = (
            result.get("customer_acknowledgement") or {}
        )

        return {
            "success": result.get("success", False),
            "message": result.get(
                "message",
                "Email escalation could not be confirmed."
            ),
            "customer_id": request.customer_id,
            "ticket_id": request.ticket_id,
            "email_mode": result.get(
                "email_mode",
                os.getenv("EMAIL_MODE", "dry_run")
            ),
            "email_status": result.get("email_status", ""),
            "support_email_sent": support_email.get(
                "email_sent", False
            ),
            "customer_acknowledgement_sent": acknowledgement.get(
                "email_sent", False
            ),
            "duplicate_prevented": result.get(
                "duplicate_prevented", False
            )
        }

    except Exception as error:

        print(
            "Email escalation error:",
            type(error).__name__
        )

        return {
            "success": False,
            "message": (
                "Unable to confirm email escalation. "
                "Please check the ticket email status "
                "before trying again."
            )
        }

# =========================================================
# RETURN AND REFUND ENDPOINTS
# =========================================================

@app.get(
    "/returns",
    tags=["Returns and Refunds"],
    summary="Retrieve customer return requests"
)
def get_returns(
    customer_id: str = Query(
        ...,
        min_length=8,
        max_length=8,
        pattern=r"^CUST-\d{3}$"
    )
):

    try:
        customer = validate_customer(customer_id)

        if not customer["success"]:
            return customer

        return get_customer_returns(
            customer_id=customer_id
        )

    except Exception as error:

        print(
            "Return retrieval error:",
            type(error).__name__
        )

        return {
            "success": False,
            "message": (
                "Return information is temporarily "
                "unavailable."
            )
        }


@app.post(
    "/returns",
    tags=["Returns and Refunds"],
    summary="Create a refund or replacement request"
)
def create_return(request: ReturnCreateRequest):

    try:
        return create_return_request(
            customer_id=request.customer_id,
            order_id=request.order_id,
            quantity=request.quantity,
            reason=request.reason,
            request_type=request.request_type
        )

    except Exception as error:

        print(
            "Return creation error:",
            type(error).__name__
        )

        return {
            "success": False,
            "message": (
                "Unable to confirm return request creation. "
                "Please check your existing return requests "
                "before trying again."
            )
        }

# =========================================================
# VOICE TRANSCRIPTION API
# =========================================================

@app.post(
    "/transcribe",
    response_model=TranscriptionResponse,
    tags=["Voice Transcription"],
    summary="Convert customer voice recording into text"
)
async def transcribe_customer_voice(
    file: UploadFile = File(...)
):
    try:

        filename = file.filename or ""

        # Read only up to the permitted size plus one byte
        audio_bytes = await file.read(MAX_AUDIO_SIZE + 1)

        if len(audio_bytes) > MAX_AUDIO_SIZE:

            return {
                "success": False,
                "text": "",
                "message": "Audio file exceeds the 25 MB limit."
            }

        # Execute the blocking OpenAI API call in a thread
        result = await run_in_threadpool(
            transcribe_audio,
            audio_bytes,
            filename
        )

        return result

    except Exception as error:

        print(
            "Voice transcription API error:",
            type(error).__name__
        )

        return {
            "success": False,
            "text": "",
            "message": (
                "Unable to process the audio recording. "
                "Please try again."
            )
        }

    finally:

        await file.close()

# =====================================================
# LOCAL SERVER EXECUTION
# =====================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "app.api:app",
        host=API_HOST,
        port=API_PORT,
        reload=False
    )
