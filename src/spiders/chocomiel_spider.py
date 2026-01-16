
from .base_woocommerce_spider import WooCommerceSpider

class ChocomielSpider(WooCommerceSpider):
    def __init__(self):
        super().__init__(
            base_url="https://chocomielbaby.com",
            source_name="Chocomiel",
            output_file="data/chocomiel_products.csv"
        )
