
import gspread
import pandas as pd
import sqlite3
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GoogleSheetsExporter:
    def __init__(self, credentials_path="credentials.json", spreadsheet_name="Scraper Moda Infantil"):
        self.credentials_path = credentials_path
        self.spreadsheet_name = spreadsheet_name
        self.client = None

    def connect(self):
        try:
            if not os.path.exists(self.credentials_path):
                logger.warning(f"No se encontró el archivo de credenciales en {self.credentials_path}")
                return False
            
            self.client = gspread.service_account(filename=self.credentials_path)
            logger.info("Conectado a Google Sheets exitosamente.")
            return True
        except Exception as e:
            logger.error(f"Error conectando a Google Sheets: {e}")
            return False

    def export_db_to_sheets(self, db_path="data/market_data.db"):
        if not self.client:
            if not self.connect():
                return

        try:
            # Leer datos de SQLite nativo
            conn = sqlite3.connect(db_path)
            df = pd.read_sql_query("SELECT * FROM products ORDER BY scraped_at DESC", conn)
            conn.close()
            
            # Limpieza básica para Sheets
            df['scraped_at'] = df['scraped_at'].astype(str)
            df['available'] = df['available'].astype(str)

            # DEBUG: Verificar visibilidad
            try:
                # Intento obtener email de credenciales crudas si es posible, si no omito
                logger.info(f"Listando hojas visibles...")
            except:
                pass

            shared_sheets = self.client.openall()
            logger.info(f"Hojas visibles para el bot ({len(shared_sheets)}): {[s.title for s in shared_sheets]}")

            # Abrir hoja de cálculo
            try:
                sh = self.client.open(self.spreadsheet_name)
            except gspread.SpreadsheetNotFound:
                logger.warning(f"No encontré la hoja '{self.spreadsheet_name}'. Intentando crearla...")
                sh = self.client.create(self.spreadsheet_name)
                logger.info(f"Hoja de cálculo creada: {self.spreadsheet_name}")
                logger.warning(f"IMPORTANTE: Comparte la hoja '{self.spreadsheet_name}' con tu email personal.")

            try:
                worksheet = sh.worksheet("Hoja 1")
            except gspread.WorksheetNotFound:
                logger.warning("No encontré la pestaña 'Hoja 1'. Usando la primera pestaña disponible.")
                worksheet = sh.get_worksheet(0)
            
            # Limpiar y subir
            worksheet.clear()
            worksheet.update([df.columns.values.tolist()] + df.values.tolist())
            
            logger.info(f"Datos exportados exitosamente a '{self.spreadsheet_name}' ({len(df)} filas).")

        except Exception as e:
            logger.error(f"Error en exportación: {e}")

if __name__ == "__main__":
    exporter = GoogleSheetsExporter()
    exporter.export_db_to_sheets()
