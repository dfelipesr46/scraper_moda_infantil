import sys
import os

# Asegurar que el directorio src sea visible
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
sys.path.append(os.path.dirname(__file__))

from src.discovery_service import DiscoveryService

def test_quick():
    """Prueba rápida con solo 3 URLs para verificar que funciona."""
    service = DiscoveryService()
    
    # Solo 3 URLs para prueba rápida
    test_urls = [
        "https://cielito.co/",
        "https://bigboys.com.co/",
        "https://polito.com.co"
    ]
    
    print("="*60)
    print("[TEST] PRUEBA RAPIDA - 3 URLs")
    print("="*60)
    print("\nSi alguna URL tarda mas de 5 segundos, se saltara automaticamente.")
    print("Presiona Ctrl+C en cualquier momento para cancelar.\n")
    
    try:
        service.discover_by_keywords(test_urls)
        print("\n[OK] Prueba completada exitosamente!")
        print("\nSi la prueba funciono bien, puedes ejecutar:")
        print("  python consolidate_providers.py")
        print("\nPara procesar todas las URLs.")
        
    except KeyboardInterrupt:
        print("\n\n[WARN] Prueba cancelada por el usuario.")
    except Exception as e:
        print(f"\n[ERROR] Error durante la prueba: {e}")

if __name__ == "__main__":
    test_quick()
