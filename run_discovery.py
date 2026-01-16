
from src.discovery import DiscoveryManager

def discover_new_competitors():
    manager = DiscoveryManager()
    
    # Lista de prospectos extraídos de la investigación web
    prospects = [
        "https://www.offcorss.com",
        "https://mic.com.co",
        "https://www.bebesvero.com",
        "https://rogalet.com",
        "https://wildy.com.co",
        "https://toffybaby.com",
        "https://sleepingbaby.com.co",
        "https://chocomielbaby.com"
    ]
    
    print("Iniciando análisis de nuevos prospectos...\n")
    findings = manager.analyze_candidates(prospects)
    manager.report_findings(findings)
    
    # Guardar en Base de Datos
    from src.database import DatabaseManager
    db = DatabaseManager()
    
    print("Guardando hallazgos en la base de datos...")
    for f in findings:
        if f.get('tech_stack') and f.get('tech_stack') != "Error":
            db.save_source(f)
    print("Sincronización con DB completada.")

    # Filtrar solo Shopify para ver qué podemos scrapear YA
    shopify_sites = [f for f in findings if f.get('tech_stack') == 'Shopify']
    if shopify_sites:
        print(f"SE HAN ENCONTRADO {len(shopify_sites)} SITIOS SHOPIFY LISTOS PARA SCRAPING:")
        for s in shopify_sites:
            print(f" -> {s['url']}")
    else:
        print("No se encontraron nuevos sitios Shopify en esta lista.")

if __name__ == "__main__":
    discover_new_competitors()
