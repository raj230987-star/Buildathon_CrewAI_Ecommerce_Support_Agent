
import json
from crewai.tools import tool

from tools.order_tools import order_query_fetch
from tools.product_tools import product_query_fetch
from tools.catalog_cart_tools import add_product_to_cart
from tools.cart_tools import cart_query_fetch


def create_order_agent_tools(customer_id: str):
    """
    Create CrewAI tools restricted to the current
    customer ID supplied by the application.
    """

    customer_id = customer_id.strip().upper()

    @tool("Order Lookup")
    def order_lookup(order_id: str = "") -> str:
        """
        Retrieve the current customer's orders.

        Provide an order ID to retrieve a specific order.
        Leave the order ID empty to retrieve all orders.
        """

        result = order_query_fetch(
            customer_id=customer_id,
            order_id=order_id
        )

        return json.dumps(
            result,
            ensure_ascii=False,
            default=str
        )

    @tool("Product Search")
    def product_search(
        product_id: str = "",
        search_query: str = ""
    ) -> str:
        """
        Search the product catalogue by product ID,
        product name, brand or category.

        Returns prices, available stock and product details.
        """

        result = product_query_fetch(
            product_id=product_id,
            search_query=search_query
        )

        return json.dumps(
            result,
            ensure_ascii=False,
            default=str
        )

    @tool("Add Product to Cart")
    def add_to_cart(
        product_id: str,
        quantity: int = 1
    ) -> str:
        """
        Add a product to the current customer's cart.

        Requires a valid product ID and positive quantity.
        Prices are retrieved automatically from the catalogue.
        Only use when the customer explicitly requests
        adding a product to their cart.
        """

        result = add_product_to_cart(
            customer_id=customer_id,
            product_id=product_id,
            quantity=quantity
        )

        return json.dumps(
            result,
            ensure_ascii=False,
            default=str
        )

    @tool("View Shopping Cart")
    def view_cart() -> str:
        """
        Retrieve the current customer's shopping cart,
        including products, quantities and total value.
        """

        result = cart_query_fetch(
            customer_id=customer_id
        )

        return json.dumps(
            result,
            ensure_ascii=False,
            default=str
        )

    return [
        order_lookup,
        product_search,
        add_to_cart,
        view_cart
    ]
