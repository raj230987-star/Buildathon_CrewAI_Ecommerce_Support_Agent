
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

PRODUCT_FILE = DATA_DIR / "products.xlsx"


def product_query_fetch(
    product_id: str = "",
    search_query: str = ""
) -> dict:
    """
    Retrieve products from the product catalogue.
    Search by product ID, name, brand or category.
    """

    try:
        product_id = str(product_id).strip().upper()
        search_query = str(search_query).strip()

        products = pd.read_excel(
            PRODUCT_FILE,
            keep_default_na=False
        )

        # Search by exact product ID
        if product_id:
            products = products[
                products["product_id"] == product_id
            ]

        # Search by product name, brand or category
        if search_query:
            products = products[
                products["product"].str.contains(
                    search_query,
                    case=False,
                    regex=False,
                    na=False
                )
                |
                products["brand"].str.contains(
                    search_query,
                    case=False,
                    regex=False,
                    na=False
                )
                |
                products["category"].str.contains(
                    search_query,
                    case=False,
                    regex=False,
                    na=False
                )
            ]

        if products.empty:
            return {
                "success": False,
                "message": "No matching products found."
            }

        return {
            "success": True,
            "total_products": len(products),
            "products": products.to_dict(
                orient="records"
            )
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Product lookup failed: {error}"
        }
