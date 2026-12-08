
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator
)


# =====================================================
# BASE REQUEST MODEL
# =====================================================

class BaseRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )


# =====================================================
# CUSTOMER REQUEST
# =====================================================

class CustomerRequest(BaseRequest):

    customer_id: str = Field(
        ...,
        min_length=8,
        max_length=8,
        pattern=r"^CUST-\d{3}$",
        examples=["CUST-004"]
    )

    @field_validator("customer_id", mode="before")
    @classmethod
    def normalize_customer_id(cls, value):

        if isinstance(value, str):
            return value.strip().upper()

        return value


# =====================================================
# AI CHAT REQUEST
# =====================================================

class ChatRequest(CustomerRequest):

    customer_query: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        examples=[
            "Track my order ORD-1004."
        ]
    )


# =====================================================
# AI CHAT RESPONSE
# =====================================================

class ChatResponse(BaseModel):

    success: bool
    customer_id: str
    customer_query: str
    route: Literal[
        "",
        "ORDER",
        "SUPPORT",
        "BOTH",
        "GENERAL",
        "CLARIFY"
    ]

    agents_used: list[str] = Field(
        default_factory=list
    )

    partial_failure: bool = False
    response: str


# =====================================================
# ADD PRODUCT TO CART REQUEST
# =====================================================

class CartAddRequest(CustomerRequest):

    product_id: str = Field(
        ...,
        pattern=r"^PROD-\d{3}$",
        examples=["PROD-005"]
    )

    quantity: int = Field(
        default=1,
        ge=1,
        le=100,
        strict=True
    )

    @field_validator("product_id", mode="before")
    @classmethod
    def normalize_product_id(cls, value):

        if isinstance(value, str):
            return value.strip().upper()

        return value


# =====================================================
# FAQ SEARCH REQUEST
# =====================================================

class FAQSearchRequest(BaseRequest):

    query: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        examples=["What is your return policy?"]
    )

    k: int = Field(
        default=3,
        ge=1,
        le=5,
        strict=True
    )


# =====================================================
# SUPPORT TICKET REQUEST
# =====================================================

class TicketCreateRequest(CustomerRequest):

    category: Literal[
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

    subject: str = Field(
        ...,
        min_length=1,
        max_length=200
    )

    description: str = Field(
        ...,
        min_length=1,
        max_length=5000
    )

    order_id: str = Field(
        default="",
        pattern=r"^(ORD-\d{4})?$"
    )

    priority: Literal[
        "Low",
        "Medium",
        "High",
        "Urgent"
    ] = "Medium"

    @field_validator("order_id", mode="before")
    @classmethod
    def normalize_order_id(cls, value):

        if isinstance(value, str):
            return value.strip().upper()

        return value


# =====================================================
# EMAIL ESCALATION REQUEST
# =====================================================

class EscalationRequest(CustomerRequest):

    ticket_id: str = Field(
        ...,
        pattern=r"^TKT-[A-F0-9]{12}$",
        examples=["TKT-AA1110C38F1B"]
    )

    @field_validator("ticket_id", mode="before")
    @classmethod
    def normalize_ticket_id(cls, value):

        if isinstance(value, str):
            return value.strip().upper()

        return value


# =====================================================
# RETURN REQUEST
# =====================================================

class ReturnCreateRequest(CustomerRequest):

    order_id: str = Field(
        ...,
        pattern=r"^ORD-\d{4}$",
        examples=["ORD-1014"]
    )

    quantity: int = Field(
        default=1,
        ge=1,
        le=100,
        strict=True
    )

    reason: str = Field(
        ...,
        min_length=1,
        max_length=5000
    )

    request_type: Literal[
        "Refund",
        "Replacement"
    ] = "Refund"

    @field_validator("order_id", mode="before")
    @classmethod
    def normalize_order_id(cls, value):

        if isinstance(value, str):
            return value.strip().upper()

        return value


# =====================================================
# HEALTH CHECK RESPONSE
# =====================================================

class HealthResponse(BaseModel):

    status: str
    app_name: str
    version: str
    email_mode: str


# =====================================================
# VOICE TRANSCRIPTION RESPONSE
# =====================================================

class TranscriptionResponse(BaseModel):

    success: bool
    text: str = ""
    message: str = ""
