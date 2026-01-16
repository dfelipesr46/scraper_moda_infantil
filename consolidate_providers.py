
import sys
import os
from urllib.parse import urlparse

# Asegurar que el directorio src sea visible
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
sys.path.append(os.path.dirname(__file__))

from src.discovery_service import DiscoveryService
from src.database import DatabaseManager

def get_domain(url):
    domain = urlparse(url).netloc
    if not domain:
        domain = url.split('/')[0]
    return domain.lower().replace('www.', '')

def consolidate():
    service = DiscoveryService()
    db = DatabaseManager()
    
    # 1. URLs de discovery_service.py (las 18 originales)
    original_urls = [
        "https://cielito.co/",
        "https://bigboys.com.co/",
        "https://confetexdecolombia.com/",
        "https://www.lilianaesquivia.com/",
        "https://lilocouture.com.co/",
        "https://patprimo.com/",
        "https://mayoristas.lindamia.co/",
        "https://toffybaby.com/",
        "https://bakancitos.com/",
        "https://pamodiz.com/",
        "https://latienditadelbebe.com.co/",
        "https://mic.com.co/",
        "https://babyfresh.com.co/",
        "https://rogalet.com.co/",
        "https://mayork.com.co/",
        "https://jvkids.com.co/",
        "https://citadela.co/",
        "https://paraisoinfantil.com.co/"
    ]
    
    # 2. URLs de run_mass_discovery.py
    mass_urls = [
        "https://polito.com.co",
        "https://mic.com.co",
        "https://bigboys.com.co",
        "https://offcorss.com",
        "https://cielito.co",
        "https://codelin.com",
        "https://custodiamoda.com",
        "https://babyfresh.co",
        "https://confetexdecolombia.com",
        "https://magicbaby.com.co",
        "https://cioccolato.com.co",
        "https://martienda.com.co",
        "https://angelitosjeans.com",
        "https://romeokids.com",
        "https://angelitosropabebe.com",
        "https://elmundodelaura.com",
        "https://coccoylolo.com",
        "https://bakancitos.com",
        "https://sweetkids.com.co",
        "https://distribuidorapomerania.com",
        "https://tienditadelbebe.com"
    ]
    
    # 3. URLs de archivos CSV locales
    csv_dir = "data/automated"
    csv_urls = []
    if os.path.exists(csv_dir):
        for f in os.listdir(csv_dir):
            if f.endswith("_products.csv"):
                domain = f.replace("_products.csv", "")
                csv_urls.append(f"https://{domain}")

    # Consolidar todas las URLs únicas
    all_raw_urls = original_urls + mass_urls + csv_urls
    unique_urls = {}
    
    for url in all_raw_urls:
        domain = get_domain(url)
        if domain not in unique_urls:
            unique_urls[domain] = url
            
    print(f"Total de URLs únicas para procesar: {len(unique_urls)}")
    
    # Procesar
    try:
        service.discover_by_keywords(list(unique_urls.values()))
        
        # Sincronizar al final
        service.sync_to_sheets()
        print("\n[OK] Consolidacion completada.")
    except Exception as e:
        print(f"\n[ERROR] Error durante la consolidacion: {e}")

if __name__ == "__main__":
    consolidate()
