
import sys
import os

# Asegurar que el directorio src sea visible
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
sys.path.append(os.path.dirname(__file__))

from src.discovery_service import DiscoveryService

def run_scout_campaign():
    # Estas son las URLs reales encontradas por el Browser Agent en la búsqueda anterior
    raw_results = [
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
    
    service = DiscoveryService()
    print("=== CAMPAÑA DE DESCUBRIMIENTO MASIVO ===")
    service.discover_by_keywords(raw_results)
    service.sync_to_sheets()
    print("\nCampaña de descubrimiento finalizada y exportada.")

if __name__ == "__main__":
    run_scout_campaign()
