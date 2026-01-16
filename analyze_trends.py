import pandas as pd
import glob
import os

def analyze_market_data(data_path="data/automated/*.csv"):
    files = glob.glob(data_path)
    if not files:
        print("No se encontraron archivos CSV de datos.")
        return

    all_products = []
    
    for file in files:
        try:
            df = pd.read_csv(file)
            # Agregar el nombre de la fuente basado en el nombre del archivo
            df['source_name'] = os.path.basename(file).split('_')[0]
            all_products.append(df)
        except Exception as e:
            print(f"Error procesando {file}: {e}")

    if not all_products:
        return

    full_df = pd.concat(all_products, ignore_index=True)
    
    print("\n" + "="*50)
    print("RESUMEN GENERAL DEL MERCADO")
    print("="*50)
    print(f"Total de productos analizados: {len(full_df)}")
    print(f"Total de marcas/tiendas: {full_df['source_name'].nunique()}")
    
    # 1. Análisis de Precios por Marca
    print("\n--- Precios Promedio por Marca (COP) ---")
    price_by_brand = full_df.groupby('source_name')['price_cop'].agg(['mean', 'min', 'max', 'count']).sort_values(by='mean', ascending=False)
    print(price_by_brand)

    # 2. Categorías más comunes (product_type)
    print("\n--- Top 10 Categorías de Producto ---")
    top_categories = full_df['product_type'].value_counts().head(10)
    print(top_categories)

    # 3. Disponibilidad General
    print("\n--- Estado de Disponibilidad ---")
    availability = full_df['available'].value_counts(normalize=True) * 100
    print(availability.map("{:.1f}%".format))

if __name__ == "__main__":
    analyze_market_data()
