from pathlib import Path
import shutil

ROOT = Path.cwd()
VIEWS = ROOT / 'frontend' / 'views'
if not (ROOT / 'streamlit_app.py').is_file() or not VIEWS.is_dir():
    raise SystemExit('Run this script from the ShopSphere project root.')

COMMON = '''import streamlit as st
from frontend import api_client as api
from frontend.components.ui_components import render_page_header, format_currency, render_empty_state


def records(response, field):
    if not response.get("success"):
        st.error(response.get("message", "Data unavailable."))
        return None
    return response.get(field, [])


def result(response):
    if response.get("success"):
        st.success(response.get("message", "Request completed successfully."))
    else:
        st.error(response.get("message", "Request failed."))


def choose(rows, field, label, key, selected=""):
    ids = [str(r[field]) for r in rows if r.get(field)]
    if not ids:
        st.info("No records available.")
        return None
    return st.selectbox(label, ids, index=ids.index(selected) if selected in ids else 0, key=key)


def render_products(customer_id, customer_name):
    render_page_header(title="Product Catalogue", subtitle="Browse products and add items to your cart.", icon="🛍️")
    query = st.text_input("Search products", key="product_search")
    rows = records(api.get_products(search_query=query), "products")
    if rows is None: return
    if not rows:
        st.info("No matching products.")
        return
    for start in range(0, len(rows), 3):
        for col, p in zip(st.columns(3), rows[start:start+3]):
            with col, st.container(border=True):
                pid = str(p.get("product_id", ""))
                st.subheader(str(p.get("product_name") or p.get("product") or p.get("name") or pid))
                st.caption(str(p.get("category", "")))
                st.markdown("**" + format_currency(p.get("price", p.get("unit_price"))) + "**")
                stock = int(p.get("stock", p.get("stock_quantity", 0)) or 0)
                st.caption(f"Stock: {stock}")
                qty = st.number_input("Quantity", 1, max(1, min(stock, 100)), key=f"product_qty_{pid}", disabled=stock<=0)
                if st.button("Add to Cart", key=f"product_add_{pid}", disabled=stock<=0 or not pid):
                    result(api.add_to_cart(customer_id, pid, int(qty)))


def render_orders(customer_id, customer_name):
    render_page_header(title="My Orders", subtitle="Review your purchases.", icon="📦")
    rows = records(api.get_orders(customer_id), "orders")
    if rows is None: return
    selected = choose(rows, "order_id", "Order", "order_page_select", st.session_state.get("selected_order_id", ""))
    for r in rows:
        with st.expander(f"{r.get('order_id')} · {r.get('product')} · {r.get('order_status')}", expanded=r.get("order_id")==selected):
            st.write(r)


def render_cart(customer_id, customer_name):
    render_page_header(title="Shopping Cart", subtitle="Review your selected products.", icon="🛒")
    response = api.get_cart(customer_id)
    rows = records(response, "items")
    if rows is None: return
    rows = [r for r in rows if r.get("status")=="Active"]
    st.metric("Cart Total", format_currency(response.get("cart_total", 0)))
    if rows: st.dataframe(rows, hide_index=True)
    else: st.info("Your cart is empty.")
    st.caption("Demo cart only. Checkout, payment and item removal are not implemented.")


def render_tracking(customer_id, customer_name):
    render_page_header(title="Track Order", subtitle="Check your delivery status.", icon="🚚")
    rows = records(api.get_orders(customer_id), "orders")
    if rows is None: return
    oid = choose(rows, "order_id", "Order to track", "tracking_select", st.session_state.get("selected_order_id", ""))
    if not oid: return
    order = next(r for r in rows if r.get("order_id")==oid)
    stages = ["Processing", "Shipped", "In Transit", "Out for Delivery", "Delivered"]
    status = order.get("order_status", "Unknown")
    st.subheader(str(order.get("product", "Order")))
    st.write("Current status:", status)
    if status in stages:
        index = stages.index(status)
        st.progress((index+1)/len(stages))
        for i, stage in enumerate(stages): st.write(("✅ " if i<=index else "○ ")+stage)
        st.caption("Order stage completion, not geographic location.")
    st.write("Tracking ID:", order.get("tracking_id") or "Unavailable")
    st.write("Expected delivery:", order.get("expected_delivery") or "Unavailable")


def render_returns(customer_id, customer_name):
    render_page_header(title="Returns & Refunds", subtitle="Submit and track return requests.", icon="🔄")
    rows = records(api.get_returns(customer_id), "returns")
    if rows is not None:
        if rows: st.dataframe(rows, hide_index=True)
        else: st.info("No return requests.")
    orders = records(api.get_orders(customer_id), "orders")
    if orders is None: return
    eligible = [r for r in orders if r.get("order_status")=="Delivered"]
    if not eligible:
        st.info("No delivered orders available for a return.")
        return
    oid = choose(eligible, "order_id", "Select delivered order", "return_order_select")
    with st.form("return_request_form"):
        qty = st.number_input("Quantity", 1, 100, 1)
        kind = st.selectbox("Request type", ["Refund", "Replacement"])
        reason = st.text_area("Reason")
        if st.form_submit_button("Submit Return Request"):
            if not reason.strip(): st.warning("Enter a reason.")
            else: result(api.create_return(customer_id, oid, int(qty), reason, kind))
    st.caption("Eligibility is checked by the backend. No actual refunds are processed.")


def render_tickets(customer_id, customer_name):
    from frontend.config import TICKET_CATEGORIES, TICKET_PRIORITIES
    render_page_header(title="Support Tickets", subtitle="Create and track support requests.", icon="🎫")
    rows = records(api.get_tickets(customer_id), "tickets")
    if rows is not None:
        if rows:
            tid = choose(rows, "ticket_id", "Existing ticket", "ticket_select", st.session_state.get("selected_ticket_id", ""))
            if tid: st.write(next(r for r in rows if r.get("ticket_id")==tid))
            st.dataframe(rows, hide_index=True)
        else: st.info("No support tickets.")
    with st.form("ticket_create_form"):
        category = st.selectbox("Category", TICKET_CATEGORIES)
        priority = st.selectbox("Priority", TICKET_PRIORITIES, index=1)
        order_id = st.text_input("Order ID (optional)")
        subject = st.text_input("Subject")
        description = st.text_area("Description")
        if st.form_submit_button("Create Ticket"):
            if not subject.strip() or not description.strip(): st.warning("Enter subject and description.")
            else: result(api.create_ticket(customer_id, category, subject, description, order_id.strip(), priority))
    st.caption("Email escalation is handled by the AI Assistant workflow; demo mode does not send real email.")


def render_help_centre(customer_id, customer_name):
    render_page_header(title="Help Centre", subtitle="Search the knowledge base.", icon="❓")
    with st.form("faq_search_form"):
        query = st.text_input("Your question")
        submitted = st.form_submit_button("Search FAQs")
    if submitted and query.strip():
        response = api.search_faq(query, k=3)
        if not response.get("success"): result(response)
        else:
            payload = {k:v for k,v in response.items() if k not in {"success", "status_code", "query"}}
            st.write(payload)


def render_profile(customer_id, customer_name):
    render_page_header(title="My Profile", subtitle="Your demo customer account.", icon="👤")
    response = api.get_customer(customer_id)
    if not response.get("success"): result(response); return
    customer = response.get("customer", response)
    st.subheader(customer_name)
    for key in ("customer_id", "name", "customer_name", "email", "phone", "address", "status"):
        if key in customer: st.write(key.replace("_", " ").title()+":", customer[key])
    st.caption("Demo profile is read-only. Customer selection is not authentication.")
'''

routes = {'products':'render_products','orders':'render_orders','cart':'render_cart','tracking':'render_tracking','returns':'render_returns','tickets':'render_tickets','help_centre':'render_help_centre','profile':'render_profile'}
files = {VIEWS / 'customer_portal.py': COMMON}
for module, function in routes.items():
    files[VIEWS / f'{module}.py'] = f'from frontend.views.customer_portal import {function}\n'
for path, source in files.items():
    compile(source, str(path), 'exec')
backup = ROOT / 'portal_page_backup'
backup.mkdir(exist_ok=True)
for path, source in files.items():
    if path.exists() and not (backup / path.name).exists():
        shutil.copy2(path, backup / path.name)
    path.write_text(source, encoding='utf-8')
    print('Created:', path.relative_to(ROOT))
print('DONE: Eight customer portal pages generated. Original files backed up in portal_page_backup.')
