
from .base_shopify_spider import ShopifySpider

class CielitoSpider(ShopifySpider):
    def __init__(self, output_file: str = "data/cielito_products.json"):
        # Ignoramos output_file del argumento para forzar CSV consistente, 
        # o lo adaptamos (cambiando json a csv para la base)
        
        # Corrección: El output original era json, pero la base usa CSV.
        final_output = output_file.replace(".json", ".csv")
        
        super().__init__(
            base_url="https://cielito.co/products.json",
            source_name="Cielito",
            output_file=final_output
        )
