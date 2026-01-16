import sys
import os

# Asegurar que el directorio src sea visible
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.discovery import DiscoveryManager
from src.database import DatabaseManager
from src.scout import CompetitiveScout
import time
import requests

class DiscoveryService:
    """Automatiza el flujo completo: Buscar en Google -> Clasificar -> Guardar."""
    
    def __init__(self):
        self.manager = DiscoveryManager()
        self.db = DatabaseManager()
        self.scout = CompetitiveScout()

    def discover_by_keywords(self, raw_urls: list):
        """Procesa una lista de URLs recolectadas por el Scout."""
        print(f"\nIniciando filtrado de {len(raw_urls)} prospectos...")
        clean_urls = self.scout.harvest_from_search(raw_urls)
        
        print(f"Encontrados {len(clean_urls)} prospectos válidos tras filtrado. Iniciando análisis tecnológico...")
        findings = self.manager.analyze_candidates(clean_urls)
        
        for f in findings:
            if f.get('tech_stack') and f.get('tech_stack') != "Error":
                self.db.save_source(f)
                print(f"Fuente guardada: {f['domain']} ({f['tech_stack']})")

    def sync_to_sheets(self):
        """Exporta la tabla de sources a una nueva pestaña en Google Sheets."""
        from sheets_exporter import GoogleSheetsExporter
        import pandas as pd
        
        print("\nSincronizando directorio de fuentes con Google Sheets...")
        exporter = GoogleSheetsExporter()
        if not exporter.connect():
            print("Error: No se pudo conectar a Google Sheets.")
            return

        sources = self.db.get_all_sources()
        if not sources:
            print("No hay fuentes para exportar.")
            return

        df = pd.DataFrame(sources)
        # Asegurar que todas las columnas sean strings para gspread
        for col in df.columns:
            df[col] = df[col].astype(str)

        try:
            sh = exporter.client.open(exporter.spreadsheet_name)
            
            # Crear o limpiar pestaña "Directorio Proveedores"
            try:
                worksheet = sh.add_worksheet(title="Directorio Proveedores", rows="100", cols="20")
            except:
                worksheet = sh.worksheet("Directorio Proveedores")
                worksheet.clear()

            worksheet.update([df.columns.values.tolist()] + df.values.tolist())
            print("Directorio de proveedores exportado exitosamente.")
        except Exception as e:
            print(f"Error exportando a Sheets: {e}")

if __name__ == "__main__":
    service = DiscoveryService()
    # Ejecutamos una búsqueda de prueba
    # Lista de URLs recolectadas para la primera prueba
    collected_urls = [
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

    print(f"Iniciando descubrimiento para {len(collected_urls)} URLs recolectadas...")
    service.discover_by_keywords(collected_urls)
    # Sincronizamos con Google Sheets
    service.sync_to_sheets()
