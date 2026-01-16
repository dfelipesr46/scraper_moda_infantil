
import sqlite3
from datetime import datetime
import os

class DatabaseManager:
    def __init__(self, db_path="data/market_data.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Crear tabla products
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT,
                external_id TEXT,
                title TEXT,
                handle TEXT,
                vendor TEXT,
                product_type TEXT,
                tags TEXT,
                price_cop REAL,
                sku TEXT,
                available BOOLEAN,
                url TEXT,
                scraped_at TIMESTAMP
            )
        ''')
        
        # Crear tabla de fuentes (Discovery)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                domain TEXT UNIQUE,
                company_name TEXT,
                city TEXT,
                tech_stack TEXT,
                instagram_url TEXT,
                facebook_url TEXT,
                linkedin_url TEXT,
                status TEXT DEFAULT 'Pending',
                last_scanned_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Crear índice para evitar duplicados rápidos (opcional)
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_source_ext_id ON products(source, external_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_source_domain ON sources(domain)')
        
        conn.commit()
        conn.close()

    def save_product(self, product_data: dict):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Insertar registro
            cursor.execute('''
                INSERT INTO products (
                    source, external_id, title, handle, vendor, product_type, 
                    tags, price_cop, sku, available, url, scraped_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                product_data.get('source'),
                str(product_data.get('id')),
                product_data.get('title'),
                product_data.get('handle'),
                product_data.get('vendor'),
                product_data.get('product_type'),
                product_data.get('tags'),
                product_data.get('price_cop'),
                product_data.get('sku'),
                product_data.get('available'),
                product_data.get('url'),
                datetime.now()
            ))
            conn.commit()
        except Exception as e:
            print(f"Error saving product to SQLite: {e}")
        finally:
            conn.close()

    def save_source(self, source_data: dict):
        """Guarda o actualiza una fuente en la tabla de discovery."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO sources (
                    domain, company_name, city, tech_stack, 
                    instagram_url, facebook_url, linkedin_url, status, last_scanned_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(domain) DO UPDATE SET
                    company_name=excluded.company_name,
                    city=excluded.city,
                    tech_stack=excluded.tech_stack,
                    instagram_url=excluded.instagram_url,
                    facebook_url=excluded.facebook_url,
                    linkedin_url=excluded.linkedin_url,
                    status=excluded.status,
                    last_scanned_at=excluded.last_scanned_at
            ''', (
                source_data.get('domain'),
                source_data.get('company_name'),
                source_data.get('city'),
                source_data.get('tech_stack'),
                source_data.get('instagram_url'),
                source_data.get('facebook_url'),
                source_data.get('linkedin_url'),
                source_data.get('status', 'Pending'),
                datetime.now()
            ))
            conn.commit()
        except Exception as e:
            print(f"Error saving source to SQLite: {e}")
        finally:
            conn.close()

    def get_all_sources(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM sources")
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
