
from .base_shopify_spider import ShopifySpider

class PolitoSpider(ShopifySpider):
    def __init__(self):
        super().__init__(
            base_url="https://polito.com.co/products.json",
            source_name="Polito",
            output_file="data/polito_products.csv"
        )
