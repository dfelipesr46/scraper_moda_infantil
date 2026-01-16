
import logging
from typing import List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CompetitiveScout:
    """
    Módulo encargado de recolectar URLs de prospectos desde la web.
    Actualmente sirve como interfaz para los hallazgos del 'Browser Agent'.
    """
    
    def __init__(self):
        # Lista de dominios que queremos ignorar siempre (Marketplaces/RRSS)
        self.blacklist = [
            "mercadolibre.com", "instagram.com", "facebook.com", 
            "amazon.com", "linio.com", "falabella.com", "tiktok.com",
            "youtube.com", "pinterest.com"
        ]

    def harvest_from_search(self, raw_urls: List[str]) -> List[str]:
        """Limpia y filtra una lista de URLs encontradas."""
        clean_list = []
        for url in raw_urls:
            url = url.strip().lower()
            if not any(bad in url for bad in self.blacklist):
                if not url.startswith("http"):
                    url = "https://" + url
                clean_list.append(url)
        
        # Eliminar duplicados manteniendo orden
        return list(dict.fromkeys(clean_list))

if __name__ == "__main__":
    # Test simple
    scout = CompetitiveScout()
    test_urls = ["https://mercadolibre.com.co/ropa", "https://tienda-bebe.co", "instagram.com/marca"]
    print(f"Limpias: {scout.harvest_from_search(test_urls)}")
