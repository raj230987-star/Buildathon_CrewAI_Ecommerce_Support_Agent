
import requests

from frontend.config import (
    API_BASE_URL,
    API_TIMEOUT,
    CHAT_TIMEOUT,
    VOICE_TIMEOUT,
    HEALTH_TIMEOUT
)


# =====================================================
# STANDARD ERROR RESPONSE
# =====================================================

def error_response(message, status_code=None):

    return {
        "success": False,
        "message": message,
        "status_code": status_code
    }


# =====================================================
# CENTRALIZED HTTP REQUEST HANDLER
# =====================================================

def api_request(
    method,
    endpoint,
    params=None,
    payload=None,
    files=None,
    timeout=API_TIMEOUT
):

    method = method.strip().upper()

    if method not in {"GET", "POST"}:

        return error_response(
            "Unsupported HTTP request method."
        )

    if not endpoint.startswith("/"):

        endpoint = "/" + endpoint

    if endpoint.startswith("//"):

        return error_response(
            "Invalid API endpoint."
        )

    url = f"{API_BASE_URL}{endpoint}"

    try:

        response = requests.request(
            method=method,
            url=url,
            params=params,
            json=payload if files is None else None,
            files=files,
            timeout=timeout,
            allow_redirects=False
        )

        # ---------------------------------------------
        # Request validation errors
        # ---------------------------------------------

        if response.status_code == 422:

            try:

                details = response.json().get(
                    "detail", []
                )

                errors = []

                if isinstance(details, list):

                    for item in details:

                        if not isinstance(item, dict):
                            continue

                        location = ".".join(
                            str(value)
                            for value in item.get(
                                "loc", []
                            )
                            if value not in {
                                "body", "query", "path"
                            }
                        )

                        message = item.get(
                            "msg",
                            "Invalid value"
                        )

                        errors.append(
                            f"{location}: {message}"
                            if location else message
                        )

                validation_message = (
                    "; ".join(errors)
                    if errors
                    else "Please check the submitted information."
                )

            except ValueError:

                validation_message = (
                    "Request validation failed."
                )

            return error_response(
                validation_message,
                422
            )

        # ---------------------------------------------
        # Other HTTP errors
        # ---------------------------------------------

        if response.status_code == 401:

            return error_response(
                "Authentication is required.",
                401
            )

        if response.status_code == 403:

            return error_response(
                "Access to this resource is denied.",
                403
            )

        if response.status_code == 404:

            return error_response(
                "The requested resource was not found.",
                404
            )

        if response.status_code == 429:

            return error_response(
                "Too many requests. Please try again later.",
                429
            )

        if response.status_code >= 500:

            return error_response(
                "The backend encountered an internal error.",
                response.status_code
            )

        if not 200 <= response.status_code < 300:

            return error_response(
                "The request could not be completed.",
                response.status_code
            )

        # ---------------------------------------------
        # JSON response processing
        # ---------------------------------------------

        try:

            result = response.json()

        except ValueError:

            return error_response(
                "The backend returned an invalid JSON response.",
                response.status_code
            )

        if not isinstance(result, dict):

            return error_response(
                "Unexpected backend response format.",
                response.status_code
            )

        # Preserve backend business-level failures.
        # Do not overwrite an existing success value.

        result.setdefault("success", True)

        result["status_code"] = response.status_code

        return result

    # -------------------------------------------------
    # Network and connectivity errors
    # -------------------------------------------------

    except requests.exceptions.Timeout:

        return error_response(
            "The request timed out. If you submitted an "
            "action, check its status before trying again."
        )

    except requests.exceptions.ConnectionError:

        return error_response(
            "Unable to connect to the backend. "
            "Please ensure the FastAPI server is running."
        )

    except requests.exceptions.RequestException:

        return error_response(
            "A network error occurred while communicating "
            "with the backend."
        )


# =====================================================
# REUSABLE GET REQUEST
# =====================================================

def api_get(
    endpoint,
    params=None,
    timeout=API_TIMEOUT
):

    return api_request(
        method="GET",
        endpoint=endpoint,
        params=params,
        timeout=timeout
    )


# =====================================================
# REUSABLE POST REQUEST
# =====================================================

def api_post(
    endpoint,
    payload=None,
    files=None,
    timeout=API_TIMEOUT
):

    return api_request(
        method="POST",
        endpoint=endpoint,
        payload=payload,
        files=files,
        timeout=timeout
    )


# =====================================================
# BACKEND WELCOME ENDPOINT
# =====================================================

def get_api_info():

    return api_get(
        endpoint="/",
        timeout=HEALTH_TIMEOUT
    )


# =====================================================
# BACKEND HEALTH CHECK
# =====================================================

def check_backend_health():

    result = api_get(
        endpoint="/health",
        timeout=HEALTH_TIMEOUT
    )

    if not result.get("success"):

        return result

    if result.get("status") != "healthy":

        return error_response(
            "The backend is running but is not healthy.",
            result.get("status_code")
        )

    return result


# =====================================================
# BACKEND CONNECTIVITY STATUS
# =====================================================

def is_backend_online():

    result = check_backend_health()

    return (
        result.get("success", False)
        and result.get("status") == "healthy"
    )



# =====================================================
# PRODUCT API FUNCTIONS
# =====================================================

def get_products(product_id="", search_query=""):

    params = {}

    if product_id:

        params["product_id"] = (
            str(product_id).strip().upper()
        )

    if search_query:

        params["search_query"] = (
            str(search_query).strip()
        )

    return api_get(
        endpoint="/products",
        params=params
    )


# =====================================================
# GET SPECIFIC PRODUCT
# =====================================================

def get_product(product_id):

    product_id = str(product_id or "").strip().upper()

    if not product_id:

        return error_response(
            "Product ID is required."
        )

    return get_products(
        product_id=product_id
    )


# =====================================================
# SEARCH PRODUCTS
# =====================================================

def search_products(search_query):

    search_query = str(search_query or "").strip()

    if not search_query:

        return error_response(
            "Please enter a product search keyword."
        )

    return get_products(
        search_query=search_query
    )


# =====================================================
# CUSTOMER PROFILE API FUNCTION
# =====================================================

def get_customer(customer_id):

    import re

    customer_id = str(customer_id or "").strip().upper()

    if not re.fullmatch(r"CUST-\d{3}", customer_id):

        return error_response(
            "Please enter a valid customer ID."
        )

    return api_get(
        endpoint=f"/customers/{customer_id}"
    )


# =====================================================
# AVAILABLE DEMO CUSTOMERS
# =====================================================

def get_available_customers():

    from frontend.config import CUSTOMER_IDS

    customers = []

    failed_customers = []

    for customer_id in CUSTOMER_IDS:

        result = get_customer(customer_id)

        if result.get("success"):

            customers.append({
                "customer_id": result.get(
                    "customer_id",
                    customer_id
                ),
                "customer_name": result.get(
                    "customer_name",
                    customer_id
                )
            })

        else:

            failed_customers.append(customer_id)

    return {
        "success": len(customers) > 0,
        "total_customers": len(customers),
        "customers": customers,
        "partial_failure": bool(failed_customers),
        "failed_customers": failed_customers,
        "message": (
            "Customer retrieval completed."
            if not failed_customers
            else "Some customer profiles could not be retrieved."
        )
    }



# =====================================================
# CUSTOMER AND ORDER ID VALIDATION
# =====================================================

def is_valid_customer_id(customer_id):

    import re

    return bool(
        re.fullmatch(
            r"CUST-\d{3}",
            customer_id
        )
    )


def is_valid_order_id(order_id):

    import re

    return bool(
        re.fullmatch(
            r"ORD-\d{4}",
            order_id
        )
    )


# =====================================================
# GET CUSTOMER ORDERS
# =====================================================

def get_orders(customer_id, order_id=""):

    customer_id = str(
        customer_id or ""
    ).strip().upper()

    order_id = str(
        order_id or ""
    ).strip().upper()

    if not is_valid_customer_id(customer_id):

        return error_response(
            "Please enter a valid customer ID."
        )

    params = {
        "customer_id": customer_id
    }

    if order_id:

        if not is_valid_order_id(order_id):

            return error_response(
                "Please enter a valid order ID."
            )

        params["order_id"] = order_id

    return api_get(
        endpoint="/orders",
        params=params
    )


# =====================================================
# GET SPECIFIC ORDER
# =====================================================

def get_order(customer_id, order_id):

    order_id = str(
        order_id or ""
    ).strip().upper()

    if not order_id:

        return error_response(
            "Order ID is required."
        )

    return get_orders(
        customer_id=customer_id,
        order_id=order_id
    )


# =====================================================
# TRACK CUSTOMER ORDER
# =====================================================

def track_order(customer_id, order_id):

    result = get_order(
        customer_id=customer_id,
        order_id=order_id
    )

    if not result.get("success"):

        return result

    orders = result.get("orders", [])

    if not orders:

        return error_response(
            "Order tracking information is unavailable."
        )

    order = orders[0]

    return {
        "success": True,
        "customer_id": result.get("customer_id"),
        "order_id": order.get("order_id"),
        "product": order.get("product"),
        "order_status": order.get("order_status"),
        "tracking_id": order.get("tracking_id"),
        "order_date": order.get("order_date"),
        "expected_delivery": order.get(
            "expected_delivery"
        ),
        "delivery_city": order.get("delivery_city"),
        "payment_status": order.get("payment_status"),
        "status_code": result.get("status_code")
    }


# =====================================================
# GET CUSTOMER SHOPPING CART
# =====================================================

def get_cart(customer_id):

    customer_id = str(
        customer_id or ""
    ).strip().upper()

    if not is_valid_customer_id(customer_id):

        return error_response(
            "Please enter a valid customer ID."
        )

    return api_get(
        endpoint="/cart",
        params={
            "customer_id": customer_id
        }
    )


# =====================================================
# ADD PRODUCT TO SHOPPING CART
# =====================================================

def add_to_cart(
    customer_id,
    product_id,
    quantity=1
):

    import re

    customer_id = str(
        customer_id or ""
    ).strip().upper()

    product_id = str(
        product_id or ""
    ).strip().upper()

    if not is_valid_customer_id(customer_id):

        return error_response(
            "Please enter a valid customer ID."
        )

    if not re.fullmatch(
        r"PROD-\d{3}",
        product_id
    ):

        return error_response(
            "Please enter a valid product ID."
        )

    if type(quantity) is not int:

        return error_response(
            "Quantity must be a whole number."
        )

    if not 1 <= quantity <= 100:

        return error_response(
            "Quantity must be between 1 and 100."
        )

    payload = {
        "customer_id": customer_id,
        "product_id": product_id,
        "quantity": quantity
    }

    return api_post(
        endpoint="/cart",
        payload=payload
    )



# =====================================================
# FAQ KNOWLEDGE BASE SEARCH
# =====================================================

def search_faq(query, k=3):

    query = str(query or "").strip()

    if not query:

        return error_response(
            "Please enter a question."
        )

    if len(query) > 2000:

        return error_response(
            "Question must not exceed 2000 characters."
        )

    if type(k) is not int or not 1 <= k <= 5:

        return error_response(
            "Number of results must be between 1 and 5."
        )

    return api_post(
        endpoint="/faq/search",
        payload={
            "query": query,
            "k": k
        },
        timeout=API_TIMEOUT
    )


# =====================================================
# SUPPORT TICKET ID VALIDATION
# =====================================================

def is_valid_ticket_id(ticket_id):

    import re

    return bool(
        re.fullmatch(
            r"TKT-[A-F0-9]{12}",
            ticket_id
        )
    )


# =====================================================
# GET CUSTOMER SUPPORT TICKETS
# =====================================================

def get_tickets(customer_id):

    customer_id = str(
        customer_id or ""
    ).strip().upper()

    if not is_valid_customer_id(customer_id):

        return error_response(
            "Please enter a valid customer ID."
        )

    return api_get(
        endpoint="/tickets",
        params={
            "customer_id": customer_id
        }
    )


# =====================================================
# GET SPECIFIC SUPPORT TICKET
# =====================================================

def get_ticket(customer_id, ticket_id):

    ticket_id = str(
        ticket_id or ""
    ).strip().upper()

    if not is_valid_ticket_id(ticket_id):

        return error_response(
            "Please enter a valid ticket ID."
        )

    result = get_tickets(customer_id)

    if not result.get("success"):

        return result

    for ticket in result.get("tickets", []):

        if ticket.get("ticket_id") == ticket_id:

            return {
                "success": True,
                "customer_id": result.get("customer_id"),
                "ticket": ticket,
                "status_code": result.get("status_code")
            }

    return error_response(
        "Ticket not found for this customer.",
        result.get("status_code")
    )


# =====================================================
# CREATE CUSTOMER SUPPORT TICKET
# =====================================================

def create_ticket(
    customer_id,
    category,
    subject,
    description,
    order_id="",
    priority="Medium"
):

    from frontend.config import (
        TICKET_CATEGORIES,
        TICKET_PRIORITIES
    )

    customer_id = str(
        customer_id or ""
    ).strip().upper()

    order_id = str(
        order_id or ""
    ).strip().upper()

    category = str(category or "").strip()

    subject = str(subject or "").strip()

    description = str(description or "").strip()

    priority = str(priority or "").strip()

    if not is_valid_customer_id(customer_id):

        return error_response(
            "Please enter a valid customer ID."
        )

    if category not in TICKET_CATEGORIES:

        return error_response(
            "Please select a valid ticket category."
        )

    if priority not in TICKET_PRIORITIES:

        return error_response(
            "Please select a valid ticket priority."
        )

    if not subject or len(subject) > 200:

        return error_response(
            "Subject is required and must not exceed "
            "200 characters."
        )

    if not description or len(description) > 5000:

        return error_response(
            "Description is required and must not exceed "
            "5000 characters."
        )

    if order_id and not is_valid_order_id(order_id):

        return error_response(
            "Please enter a valid order ID."
        )

    payload = {
        "customer_id": customer_id,
        "category": category,
        "subject": subject,
        "description": description,
        "order_id": order_id,
        "priority": priority
    }

    return api_post(
        endpoint="/tickets",
        payload=payload
    )


# =====================================================
# GMAIL SUPPORT ESCALATION
# =====================================================

def escalate_ticket(customer_id, ticket_id):

    customer_id = str(
        customer_id or ""
    ).strip().upper()

    ticket_id = str(
        ticket_id or ""
    ).strip().upper()

    if not is_valid_customer_id(customer_id):

        return error_response(
            "Please enter a valid customer ID."
        )

    if not is_valid_ticket_id(ticket_id):

        return error_response(
            "Please enter a valid ticket ID."
        )

    return api_post(
        endpoint="/escalate",
        payload={
            "customer_id": customer_id,
            "ticket_id": ticket_id
        },
        timeout=90
    )



# =====================================================
# RETURN ID VALIDATION
# =====================================================

def is_valid_return_id(return_id):

    import re

    return bool(
        re.fullmatch(
            r"RET-[A-F0-9]{12}",
            return_id
        )
    )


# =====================================================
# GET CUSTOMER RETURN REQUESTS
# =====================================================

def get_returns(customer_id):

    customer_id = str(
        customer_id or ""
    ).strip().upper()

    if not is_valid_customer_id(customer_id):

        return error_response(
            "Please enter a valid customer ID."
        )

    return api_get(
        endpoint="/returns",
        params={
            "customer_id": customer_id
        }
    )


# =====================================================
# GET SPECIFIC RETURN REQUEST
# =====================================================

def get_return(customer_id, return_id):

    return_id = str(
        return_id or ""
    ).strip().upper()

    if not is_valid_return_id(return_id):

        return error_response(
            "Please enter a valid return ID."
        )

    result = get_returns(customer_id)

    if not result.get("success"):

        return result

    for item in result.get("returns", []):

        if item.get("return_id") == return_id:

            return {
                "success": True,
                "customer_id": result.get("customer_id"),
                "return_request": item,
                "status_code": result.get("status_code")
            }

    return error_response(
        "Return request not found for this customer.",
        result.get("status_code")
    )


# =====================================================
# CREATE RETURN OR REFUND REQUEST
# =====================================================

def create_return(
    customer_id,
    order_id,
    quantity,
    reason,
    request_type="Refund"
):

    from frontend.config import RETURN_REQUEST_TYPES

    customer_id = str(
        customer_id or ""
    ).strip().upper()

    order_id = str(
        order_id or ""
    ).strip().upper()

    reason = str(
        reason or ""
    ).strip()

    request_type = str(
        request_type or ""
    ).strip().title()

    # Customer validation

    if not is_valid_customer_id(customer_id):

        return error_response(
            "Please enter a valid customer ID."
        )

    # Order validation

    if not is_valid_order_id(order_id):

        return error_response(
            "Please enter a valid order ID."
        )

    # Quantity validation

    if type(quantity) is not int:

        return error_response(
            "Quantity must be a whole number."
        )

    if not 1 <= quantity <= 100:

        return error_response(
            "Quantity must be between 1 and 100."
        )

    # Reason validation

    if not reason or len(reason) > 5000:

        return error_response(
            "Return reason is required and must not "
            "exceed 5000 characters."
        )

    # Request type validation

    if request_type not in RETURN_REQUEST_TYPES:

        return error_response(
            "Please select Refund or Replacement."
        )

    # Prepare request payload

    payload = {
        "customer_id": customer_id,
        "order_id": order_id,
        "quantity": quantity,
        "reason": reason,
        "request_type": request_type
    }

    return api_post(
        endpoint="/returns",
        payload=payload
    )



# =====================================================
# AI CHAT API FUNCTION
# =====================================================

def send_chat_message(customer_id, customer_query):

    customer_id = str(
        customer_id or ""
    ).strip().upper()

    customer_query = str(
        customer_query or ""
    ).strip()

    if not is_valid_customer_id(customer_id):

        return error_response(
            "Please enter a valid customer ID."
        )

    if not customer_query:

        return error_response(
            "Please enter your message."
        )

    if len(customer_query) > 5000:

        return error_response(
            "Message must not exceed 5000 characters."
        )

    return api_post(
        endpoint="/chat",
        payload={
            "customer_id": customer_id,
            "customer_query": customer_query
        },
        timeout=CHAT_TIMEOUT
    )


# =====================================================
# VOICE QUERY NORMALIZATION
# =====================================================

def normalize_voice_query(query):

    import re

    query = str(query or "").strip()

    id_patterns = [
        (r"\bORD[\s-]*(\d{4})\b", "ORD"),
        (r"\bCUST[\s-]*(\d{3})\b", "CUST"),
        (r"\bPROD[\s-]*(\d{3})\b", "PROD"),
        (r"\bTRK[\s-]*(\d{4})\b", "TRK"),
        (r"\bTKT[\s-]*([A-F0-9]{12})\b", "TKT"),
        (r"\bRET[\s-]*([A-F0-9]{12})\b", "RET")
    ]

    for pattern, prefix in id_patterns:

        query = re.sub(
            pattern,
            lambda match: (
                f"{prefix}-{match.group(1).upper()}"
            ),
            query,
            flags=re.IGNORECASE
        )

    return query


# =====================================================
# VOICE TRANSCRIPTION API FUNCTION
# =====================================================

def transcribe_audio(
    audio_bytes,
    filename="recording.wav"
):

    from pathlib import Path
    from frontend.config import MAX_AUDIO_SIZE

    allowed_formats = {
        ".wav": "audio/wav",
        ".mp3": "audio/mpeg",
        ".mp4": "audio/mp4",
        ".mpeg": "audio/mpeg",
        ".mpga": "audio/mpeg",
        ".m4a": "audio/mp4",
        ".webm": "audio/webm"
    }

    # Validate audio content

    if not isinstance(
        audio_bytes,
        (bytes, bytearray)
    ):

        return error_response(
            "Invalid audio content."
        )

    if not audio_bytes:

        return error_response(
            "Please record or upload an audio file."
        )

    if len(audio_bytes) > MAX_AUDIO_SIZE:

        return error_response(
            "Audio file must not exceed 25 MB."
        )

    # Validate filename and extension

    filename = Path(
        str(filename or "recording.wav")
    ).name

    extension = Path(
        filename
    ).suffix.lower()

    if extension not in allowed_formats:

        return error_response(
            "Unsupported audio file format."
        )

    # Prepare multipart upload

    files = {
        "file": (
            filename,
            bytes(audio_bytes),
            allowed_formats[extension]
        )
    }

    result = api_post(
        endpoint="/transcribe",
        files=files,
        timeout=VOICE_TIMEOUT
    )

    # Normalize the transcribed text

    if result.get("success"):

        original_text = str(
            result.get("text") or ""
        ).strip()

        if not original_text:

            return error_response(
                "No speech was detected.",
                result.get("status_code")
            )

        result["original_text"] = original_text

        result["normalized_text"] = (
            normalize_voice_query(original_text)
        )

    return result

