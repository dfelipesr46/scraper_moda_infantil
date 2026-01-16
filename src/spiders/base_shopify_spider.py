
import requests
import time
import pandas as pd
from typing import List, Dict, Optional
import logging
import sys
import os

# Importar utils de DB
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import DatabaseManager

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ShopifySpider:
    """Clase base reutilizable para tiendas Shopify."""
    
    def __init__(self, base_url: str, source_name: str, output_file: str):
        self.base_url = base_url
        self.source_name = source_name
        self.output_file = output_file
        self.products = []

    def fetch_products(self, limit: int = 250, max_pages: int = 20):
        """Itera sobre las páginas de la API de productos."""
        page = 1
        
        while page <= max_pages:
            try:
                logger.info(f"[{self.source_name}] Fetching page {page}...")
                params = {
                    "limit": limit,
                    "page": page
                }
                
                response = requests.get(self.base_url, params=params, timeout=15)
                
                if response.status_code != 200:
                    logger.error(f"[{self.source_name}] Error fetching page {page}: Status {response.status_code}")
                    break
                
                data = response.json()
                items = data.get("products", [])
                
                if not items:
                    logger.info(f"[{self.source_name}] No more products found at page {page}.")
                    break
                
                logger.info(f"[{self.source_name}] Found {len(items)} products on page {page}.")
                
                for item in items:
                    parsed = self.parse_product(item)
                    if parsed:
                        self.products.append(parsed)
                
                page += 1
                time.sleep(1) # Rate limiting manual
                
            except Exception as e:
                logger.error(f"[{self.source_name}] Exception on page {page}: {e}")
                break

    def parse_product(self, item: Dict) -> Optional[Dict]:
        """
        Método por defecto para parsear producto Shopify estándar.
        Puede ser sobreescrito por la clase hija si la estructura varía.
        """
        try:
            variants = item.get("variants", [])
            base_variant = variants[0] if variants else {}
            
            # Construir URL absoluta si handle existe
            handle = item.get("handle")
            # Se asume que base_url es ".../products.json", quitamos el endpoint
            domain = self.base_url.replace("/products.json", "")
            url = f"{domain}/products/{handle}" if handle else ""

            return {
                "source": self.source_name,
                "id": item.get("id"),
                "title": item.get("title"),
                "handle": handle,
                "vendor": item.get("vendor"),
                "product_type": item.get("product_type"),
                "tags": ", ".join(item.get("tags", [])),
                "published_at": item.get("published_at"),
                "price_cop": float(base_variant.get("price", 0)),
                "sku": base_variant.get("sku"),
                "available": base_variant.get("available"),
                "url": url
            }
        except Exception as e:
            logger.error(f"[{self.source_name}] Error parsing product {item.get('id')}: {e}")
            return None

    def save_data(self):
        """Guarda los datos en CSV y SQLite."""
        if not self.products:
            logger.warning(f"[{self.source_name}] No products to save.")
            return

        # 1. Base de Datos
        try:
            db = DatabaseManager()
            logger.info(f"[{self.source_name}] Saving {len(self.products)} products to SQLite...")
            for p in self.products:
                db.save_product(p)
        except Exception as e:
            logger.error(f"[{self.source_name}] Error saving to DB: {e}")

        # 2. CSV Backup
        try:
            df = pd.DataFrame(self.products)
            csv_path = self.output_file
            # Asegurar directorio
            os.makedirs(os.path.dirname(csv_path), exist_ok=True)
            df.to_csv(csv_path, index=False)
            logger.info(f"[{self.source_name}] Saved local backup to {csv_path}")
        except Exception as e:
            logger.error(f"[{self.source_name}] Error saving CSV: {e}")

    def run(self):
        logger.info(f"Starting spider for {self.source_name}...")
        self.fetch_products()
        self.save_data()
        logger.info(f"Finished spider for {self.source_name}.")
