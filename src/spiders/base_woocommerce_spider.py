
import requests
import pandas as pd
from bs4 import BeautifulSoup
import logging
import os
import sys
from typing import List, Dict, Optional

# Importar utils de DB
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import DatabaseManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WooCommerceSpider:
    """Clase base para tiendas WooCommerce (parsing HTML)."""
    
    def __init__(self, base_url: str, source_name: str, output_file: str):
        self.base_url = base_url.rstrip('/')
        self.source_name = source_name
        self.output_file = output_file
        self.products = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

    def fetch_products(self, max_pages: int = 5):
        """Busca productos navegando por la tienda (/shop o /tienda)."""
        # Intentar rutas comunes
        shop_paths = ["/tienda", "/shop", "/coleccion", "/"]
        
        found_products = False
        for path in shop_paths:
            url = f"{self.base_url}{path}"
            logger.info(f"[{self.source_name}] Intentando ruta de tienda: {url}")
            if self._scrape_page(url, max_pages):
                found_products = True
                break
        
        if not found_products:
            logger.warning(f"[{self.source_name}] No se encontraron productos en las rutas estándar.")

    def _scrape_page(self, url: str, max_pages: int):
        page = 1
        success = False
        
        while page <= max_pages:
            target_url = f"{url}/page/{page}/" if page > 1 else url
            try:
                response = requests.get(target_url, headers=self.headers, timeout=20)
                if response.status_code != 200:
                    break
                
                soup = BeautifulSoup(response.text, 'html.parser')
                # Selectores típicos de WooCommerce
                items = soup.select('.product') or soup.select('li.product')
                
                if not items:
                    break
                
                success = True
                logger.info(f"[{self.source_name}] Encontrados {len(items)} productos en página {page}")
                
                for item in items:
                    parsed = self.parse_item(item)
                    if parsed:
                        self.products.append(parsed)
                
                page += 1
            except Exception as e:
                logger.error(f"[{self.source_name}] Error en página {page}: {e}")
                break
        return success

    def parse_item(self, item) -> Optional[Dict]:
        """Extrae datos de un tag de producto de WooCommerce."""
        try:
            title_tag = item.select_one('.woocommerce-loop-product__title') or item.select_one('h2') or item.select_one('h3')
            price_tag = item.select_one('.price')
            link_tag = item.select_one('a')
            
            if not title_tag: return None
            
            title = title_tag.get_text(strip=True)
            price_text = price_tag.get_text(strip=True) if price_tag else "0"
            
            # Limpiar precio (ej: "$ 50.000" -> 50000)
            import re
            price_clean = re.sub(r'[^\d]', '', price_text)
            price_val = float(price_clean) if price_clean else 0.0

            url = link_tag['href'] if link_tag else ""
            if url and not url.startswith('http'):
                url = self.base_url + url

            return {
                "source": self.source_name,
                "id": None, 
                "title": title,
                "price_cop": price_val,
                "url": url,
                "available": True 
            }
        except Exception:
            return None

    def save_data(self):
        if not self.products: return
        
        db = DatabaseManager()
        for p in self.products:
            db.save_product(p)
            
        df = pd.DataFrame(self.products)
        os.makedirs(os.path.dirname(self.output_file), exist_ok=True)
        df.to_csv(self.output_file, index=False)
        logger.info(f"[{self.source_name}] Guardados {len(self.products)} productos.")

    def run(self):
        self.fetch_products()
        self.save_data()
