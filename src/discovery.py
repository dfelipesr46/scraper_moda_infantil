import requests
import logging
import re
from typing import Optional, Dict, List
from bs4 import BeautifulSoup
from urllib.parse import urlparse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TechDetector:
    """Detecta la tecnología de e-commerce de un sitio web analizando su HTML y headers."""

    @staticmethod
    def detect(url: str) -> Dict[str, str]:
        """Detecta la tecnología y retorna un diccionario con el stack."""
        try:
            print(f"[*] Analizando: {url}")
            logger.info(f"Analizando tecnología de: {url}")
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
                'Accept-Language': 'es-ES,es;q=0.9,en;q=0.8',
            }
            
            # Timeout más corto para evitar cuelgues
            response = requests.get(url, timeout=5, headers=headers, allow_redirects=True)
            html = response.text.lower()
            
            # También chequear headers de respuesta
            resp_headers = str(response.headers).lower()

            tech = "Unknown"
            
            # 1. Detección Shopify
            if any(x in html for x in ["cdn.shopify.com", "window.shopify", "shopify-payment-button"]) or "x-shopid" in resp_headers:
                tech = "Shopify"
            
            # 2. Detección WooCommerce
            elif any(x in html for x in ["wp-content/plugins/woocommerce", "woocommerce-", "wp-json/wc/v3"]):
                tech = "WooCommerce"
            
            # 3. Detección VTEX
            elif any(x in html for x in ["vtex-assets", "vtex-io", "v5.vteximg.com.br"]) or "x-vtex-proxy" in resp_headers:
                tech = "VTEX"
            
            # 4. Detección Wix
            elif "wixstatic.com" in html or "wix-image" in html or "wix-stores" in html:
                tech = "Wix"

            print(f"[OK] {url} -> {tech}")
            logger.info(f"Tecnología detectada para {url}: {tech}")
            return {
                "url": url,
                "domain": urlparse(url).netloc or url,
                "tech": tech,
                "status_code": response.status_code,
                "html": html # Devolvemos el HTML para el extractor de metadatos
            }

        except requests.exceptions.Timeout:
            print(f"[TIMEOUT] {url} (no respondio en 5 segundos)")
            logger.error(f"Timeout para {url}")
            return {
                "url": url,
                "tech": "Error",
                "error": "Timeout - El sitio no respondió a tiempo"
            }
        except requests.exceptions.ConnectionError:
            print(f"[ERROR] ERROR DE CONEXION: {url}")
            logger.error(f"Error de conexión para {url}")
            return {
                "url": url,
                "tech": "Error",
                "error": "Error de conexión - El sitio no está disponible"
            }
        except Exception as e:
            print(f"[ERROR] {url} - {str(e)[:50]}")
            logger.error(f"Error detectando tecnología para {url}: {e}")
            return {
                "url": url,
                "tech": "Error",
                "error": str(e)
            }

class MetadataExtractor:
    """Extrae metadatos (RRSS, Ciudad, Empresa) de una página web."""

    @staticmethod
    def extract(html: str, url: str) -> Dict[str, str]:
        soup = BeautifulSoup(html, 'html.parser')
        metadata = {
            "company_name": "",
            "city": "",
            "instagram_url": "",
            "facebook_url": "",
            "linkedin_url": ""
        }

        # 1. Nombre de la empresa (del título o meta tags)
        title = soup.title.string if soup.title else ""
        metadata["company_name"] = title.split('|')[0].split('-')[0].strip()

        # 2. Redes Sociales
        links = soup.find_all('a', href=True)
        for link in links:
            href = link['href']
            if "instagram.com" in href and not metadata["instagram_url"]:
                metadata["instagram_url"] = href
            elif "facebook.com" in href and not metadata["facebook_url"]:
                metadata["facebook_url"] = href
            elif "linkedin.com" in href and not metadata["linkedin_url"]:
                metadata["linkedin_url"] = href

        # 3. Ciudad (Búsqueda heurística en el pie de página o contacto)
        # Buscamos ciudades comunes en Colombia
        common_cities = ["Medellín", "Bogotá", "Cali", "Barranquilla", "Bucaramanga", "Pereira", "Ibagué"]
        footer = soup.find('footer')
        text_to_search = (footer.get_text() if footer else "") + html
        for city in common_cities:
            if city.lower() in text_to_search.lower():
                metadata["city"] = city
                break

        return metadata

class DiscoveryManager:
    """Orquestador para buscar nuevos competidores y clasificarlos."""
    
    def __init__(self):
        self.detector = TechDetector()
        self.metadata_extractor = MetadataExtractor()

    def analyze_candidates(self, urls: List[str]) -> List[Dict]:
        """Toma una lista de URLs y las clasifica."""
        results = []
        total = len(urls)
        
        print(f"\n{'='*60}")
        print(f"[INFO] Procesando {total} URLs...")
        print(f"{'='*60}\n")
        
        for idx, url in enumerate(urls, 1):
            print(f"\n[{idx}/{total}] Procesando URL...")
            
            if not url.startswith("http"):
                url = "https://" + url
            
            # Detectar tecnología
            tech_info = self.detector.detect(url)
            
            if tech_info.get("tech") != "Error":
                # Extraer metadatos
                metadata = self.metadata_extractor.extract(tech_info["html"], url)
                
                # Combinar resultados
                final_info = {
                    "domain": tech_info["domain"],
                    "url": tech_info["url"],
                    "tech_stack": tech_info["tech"],
                    **metadata
                }
                results.append(final_info)
            else:
                results.append(tech_info)
        
        print(f"\n{'='*60}")
        print(f"[COMPLETADO] {len(results)} URLs procesadas")
        print(f"{'='*60}\n")
                
        return results

    def report_findings(self, findings: List[Dict]):
        """Genera un reporte legible de los hallazgos."""
        print("\n=== REPORTE DE DESCUBRIMIENTO ===")
        print(f"{'URL':<40} | {'Tecnología':<15}")
        print("-" * 60)
        for f in findings:
            print(f"{f.get('url', 'N/A')[:40]:<40} | {f.get('tech', 'N/A'):<15}")
        print("================================\n")

if __name__ == "__main__":
    # Test con DiscoveryManager
    from typing import List
    manager = DiscoveryManager()
    urls = [
        "cielito.co",
        "polito.com.co",
        "bigboys.com.co",
        "bakancitos.com"
    ]
    findings = manager.analyze_candidates(urls)
    manager.report_findings(findings)
