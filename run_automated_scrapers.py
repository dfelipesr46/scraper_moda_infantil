
import sys
import os
import logging
from typing import List

# Asegurar que el directorio src sea visible
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'src/spiders'))

from src.database import DatabaseManager
from src.spiders.base_shopify_spider import ShopifySpider
from src.spiders.base_woocommerce_spider import WooCommerceSpider
from src.sheets_exporter import GoogleSheetsExporter

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_all_scrapers():
    db = DatabaseManager()
    sources = db.get_all_sources()
    
    # Filtrar solo los que tienen tecnología conocida y no están completados
    to_process = [s for s in sources if s['tech_stack'] in ['Shopify', 'WooCommerce']]
    
    logger.info(f"Iniciando proceso de scraping para {len(to_process)} fuentes detectadas.")
    
    for source in to_process:
        domain = source['domain']
        tech = source['tech_stack']
        company = source['company_name'] or domain
        
        logger.info(f"\n--- PROCESANDO: {company} ({tech}) ---")
        
        # Preparar URL base (asegurar protocolo)
        url = domain if domain.startswith('http') else f"https://{domain}"
        
        try:
            if tech == 'Shopify':
                # Shopify API endpoint
                api_url = f"{url.rstrip('/')}/products.json"
                output = f"data/automated/{domain}_products.csv"
                spider = ShopifySpider(api_url, company, output)
                spider.run()
            
            elif tech == 'WooCommerce':
                output = f"data/automated/{domain}_products.csv"
                spider = WooCommerceSpider(url, company, output)
                spider.run()
            
            # Actualizar status en DB (opcional, por ahora solo logeamos)
            logger.info(f"Finalizado scraping de {company}")
            
        except Exception as e:
            logger.error(f"Error procesando {domain}: {e}")

    # Exportar todo al final
    logger.info("\nIniciando exportación final a Google Sheets...")
    exporter = GoogleSheetsExporter()
    exporter.export_db_to_sheets()
    logger.info("Proceso masivo completado.")

if __name__ == "__main__":
    run_all_scrapers()
