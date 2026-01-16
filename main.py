
import sys
import os

# Asegurar que el directorio src sea visible
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from spiders.cielito_spider import CielitoSpider
from spiders.polito_spider import PolitoSpider
from spiders.chocomiel_spider import ChocomielSpider
from sheets_exporter import GoogleSheetsExporter

def main():
    print("Iniciando sistema de scraping multi-fuente...")
    
    # Crear carpeta data si no existe
    if not os.path.exists("data"):
        os.makedirs("data")

    # 1. Ejecutar Cielito
    print(">>> Ejecutando CielitoSpider")
    spider_cielito = CielitoSpider()
    spider_cielito.run()

    # 2. Ejecutar Polito
    print("\n>>> Ejecutando PolitoSpider")
    spider_polito = PolitoSpider()
    spider_polito.run()

    # 3. Ejecutar Chocomiel (WooCommerce)
    print("\n>>> Ejecutando ChocomielSpider")
    spider_chocomiel = ChocomielSpider()
    spider_chocomiel.run()

    # 4. Exportar todo a Sheets
    print("\n>>> Exportando a Google Sheets")
    exporter = GoogleSheetsExporter()
    exporter.export_db_to_sheets()

    print("\nCiclo completo finalizado.")

if __name__ == "__main__":
    main()
