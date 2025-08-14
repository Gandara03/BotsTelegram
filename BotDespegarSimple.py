import requests
from datetime import datetime, timedelta
import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import re
import os

# Configuración - USAR VARIABLES DE ENTORNO PARA SEGURIDAD
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', 'TU_TOKEN_AQUI')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', 'TU_CHAT_ID_AQUI')

# Configuración específica para Despegar
MAX_PRICE_PESOS = 890000  # $890.000 pesos argentinos

# Configuración del logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")
    logging.info(msg)

def configurar_driver():
    """Configura el driver de Chrome para Despegar - MEJORADO"""
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # User agent argentino
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    # Configuraciones para Argentina
    chrome_options.add_argument('--lang=es-AR')
    chrome_options.add_argument('--accept-lang=es-AR,es;q=0.9')
    
    # COMENTAR LA LÍNEA HEADLESS PARA EVITAR DETECCIÓN DE BOT
    # chrome_options.add_argument('--headless')
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver

def buscar_despegar():
    """Busca vuelos en Despegar Argentina usando el método mejorado"""
    log("🚀 Iniciando búsqueda en Despegar...")
    driver = configurar_driver()
    vuelos_encontrados = []
    
    try:
        # Usar URL simple que funciona
        url_simple = "https://www.despegar.com.ar/vuelos/bue/mia/"
        log(f"🔍 Accediendo a Despegar: {url_simple}")
        driver.get(url_simple)
        
        time.sleep(8)
        log(f"📄 Título de página: {driver.title}")
        
        # 1. Manejar cookies de forma robusta (COPIADO DEL SCRIPT QUE FUNCIONA)
        log("🍪 Manejando cookies...")
        cookie_selectors = [
            "//*[contains(text(), 'Entendi')]",
            "//*[contains(text(), 'Aceptar')]", 
            "//*[contains(text(), 'Acepto')]",
            "//button[contains(@class, 'cookie')]",
            "//button[contains(@id, 'cookie')]"
        ]
        
        cookie_closed = False
        for selector in cookie_selectors:
            try:
                cookie_btn = driver.find_element(By.XPATH, selector)
                cookie_btn.click()
                log(f"✅ Cookies cerradas con: {selector}")
                cookie_closed = True
                time.sleep(2)
                break
            except:
                continue
        
        if not cookie_closed:
            log("⚠️ No se encontraron cookies para cerrar")
        
        # 2. Manejar otros popups
        log("❌ Cerrando popups...")
        popup_selectors = [
            "//*[contains(text(), 'No quiero')]",
            "//*[contains(text(), 'No, gracias')]",
            "//*[contains(text(), 'Cerrar')]",
            "//button[@aria-label='close']",
            "//button[contains(@class, 'close')]"
        ]
        
        for selector in popup_selectors:
            try:
                popup_btn = driver.find_element(By.XPATH, selector)
                popup_btn.click()
                log(f"✅ Popup cerrado: {selector}")
                time.sleep(1)
            except:
                continue
        
        # 3. Buscar el botón de búsqueda con múltiples estrategias (MEJORADO)
        log("🔍 Buscando botón de búsqueda...")
        
        search_selectors = [
            "//button[contains(text(), 'Buscar')]",
            "//button[contains(@class, 'search')]",
            "//button[contains(@class, 'btn-search')]", 
            "//input[@type='submit']",
            "//button[@type='submit']",
            "//*[@role='button' and contains(text(), 'Buscar')]"
        ]
        
        search_clicked = False
        for selector in search_selectors:
            try:
                search_elements = driver.find_elements(By.XPATH, selector)
                log(f"  Probando '{selector}': {len(search_elements)} elementos")
                
                for elem in search_elements:
                    try:
                        if elem.is_displayed() and elem.is_enabled():
                            log(f"  ✅ Elemento visible encontrado: '{elem.text}'")
                            driver.execute_script("arguments[0].scrollIntoView();", elem)
                            time.sleep(1)
                            driver.execute_script("arguments[0].click();", elem)
                            log("✅ Click ejecutado en botón de búsqueda")
                            search_clicked = True
                            break
                    except Exception as e:
                        log(f"  ⚠️ Error con elemento: {e}")
                        continue
                
                if search_clicked:
                    break
                    
            except Exception as e:
                log(f"  ⚠️ Error con selector '{selector}': {e}")
                continue
        
        if search_clicked:
            log("⏰ Esperando resultados...")
            time.sleep(20)
        else:
            log("⚠️ No se encontró botón de búsqueda, continuando...")
            time.sleep(10)
        
        # 4. Búsqueda exhaustiva de precios (MÉTODO QUE FUNCIONA)
        log("💰 === BÚSQUEDA DE PRECIOS ===")
        
        # Obtener todos los elementos con texto
        all_text_elements = driver.find_elements(By.XPATH, "//*[text()]")
        log(f"Total elementos con texto: {len(all_text_elements)}")
        
        precios_encontrados = []
        
        for elem in all_text_elements:
            try:
                texto = elem.text.strip()
                if texto and len(texto) < 30:
                    # Buscar patrones de precio argentino (EXACTAMENTE COMO EL SCRIPT QUE FUNCIONA)
                    patterns = [
                        r'\$\s*(\d{1,3}(?:\.\d{3})+)',  # $888.051
                        r'(\d{1,3}(?:\.\d{3})+)',       # 888.051
                        r'\$\s*(\d{6,})',               # $888051
                        r'(\d{6,})'                     # 888051
                    ]
                    
                    for pattern in patterns:
                        matches = re.findall(pattern, texto)
                        for match in matches:
                            # Convertir a número
                            precio_str = match.replace('.', '')
                            if precio_str.isdigit():
                                precio = int(precio_str)
                                if 50000 <= precio <= 5000000:  # Rango realista
                                    precios_encontrados.append({
                                        'precio': precio,
                                        'texto_original': texto,
                                        'patron': pattern,
                                        'aerolinea': 'Despegar',
                                        'url': url_simple
                                    })
                                    log(f"✈️ PRECIO: ${precio:,} (de: '{texto}')")
                                    break
            except:
                continue
        
        # 5. Filtrar y procesar resultados
        if precios_encontrados:
            # Eliminar duplicados por precio
            precios_unicos = {}
            for p in precios_encontrados:
                precio = p['precio']
                if precio not in precios_unicos and precio <= MAX_PRICE_PESOS:
                    precios_unicos[precio] = p
            
            # Convertir a lista final
            vuelos_encontrados = list(precios_unicos.values())
            vuelos_encontrados.sort(key=lambda x: x['precio'])
            
            log(f"✅ Total de vuelos únicos encontrados: {len(vuelos_encontrados)}")
            log(f"💰 Vuelos por debajo de ${MAX_PRICE_PESOS:,}: {len([v for v in vuelos_encontrados if v['precio'] <= MAX_PRICE_PESOS])}")
            
        else:
            log("❌ No se encontraron precios")
            # Debug adicional
            log("🔍 Debug: Algunos elementos encontrados:")
            sample_elements = driver.find_elements(By.XPATH, "//*[text()]")[:10]
            for i, elem in enumerate(sample_elements, 1):
                try:
                    text = elem.text.strip()
                    if text and len(text) < 50:
                        log(f"  {i}. '{text}'")
                except:
                    continue
        
    except Exception as e:
        log(f"💥 Error en Despegar: {e}")
    
    finally:
        # Preguntar antes de cerrar para debug
        try:
            input("\n⏸️ Presiona ENTER para cerrar el navegador...")
        except:
            time.sleep(5)  # Si no hay input disponible, esperar 5 segundos
        driver.quit()
    
    return vuelos_encontrados

def extraer_precio_pesos(texto):
    """Extrae el precio en pesos argentinos de un texto"""
    try:
        # Buscar patrones de precio en pesos
        # Ejemplos: $888.051, $1.099.213, ARS 700000, 888051, etc.
        
        # Limpiar el texto - más flexible
        texto_limpio = texto.replace('$', '').replace('ARS', '').replace('AR$', '').replace(',', '').strip()
        
        # Buscar diferentes patrones de números
        patrones = [
            r'(\d{1,3}(?:\.\d{3})+)',  # 888.051, 1.099.213 (con puntos)
            r'(\d{6,7})',              # 888051, 1099213 (sin separadores)
            r'(\d{1,3}(?:,\d{3})+)',   # 888,051 (con comas)
            r'(\d+\.?\d*)'             # cualquier número
        ]
        
        for patron in patrones:
            matches = re.findall(patron, texto_limpio)
            for numero_str in matches:
                # Limpiar y convertir
                numero_limpio = numero_str.replace('.', '').replace(',', '')
                
                if numero_limpio.isdigit():
                    precio = float(numero_limpio)
                    
                    # Filtrar precios realistas para vuelos (entre $50.000 y $10.000.000)
                    if 50000 <= precio <= 10000000:
                        return precio
        
        return None
        
    except Exception as e:
        return None

def enviar_telegram(mensaje):
    """Envía mensaje por Telegram"""
    if TELEGRAM_TOKEN == 'TU_TOKEN_AQUI' or TELEGRAM_CHAT_ID == 'TU_CHAT_ID_AQUI':
        log("⚠️ Token o Chat ID de Telegram no configurados. Configurar variables de entorno TELEGRAM_TOKEN y TELEGRAM_CHAT_ID")
        return False
        
    url = f'https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage'
    payload = {
        'chat_id': TELEGRAM_CHAT_ID, 
        'text': mensaje,
        'parse_mode': 'Markdown'
    }
    
    try:
        response = requests.post(url, data=payload)
        if response.status_code == 200:
            log("✅ Mensaje enviado a Telegram")
            return True
        else:
            log(f'❌ Error enviando mensaje: {response.text}')
            # Retry sin markdown
            payload['parse_mode'] = None
            response = requests.post(url, data=payload)
            if response.status_code == 200:
                log("✅ Mensaje enviado a Telegram (sin formato)")
                return True
            else:
                log(f'❌ Error final enviando mensaje: {response.text}')
                return False
    except Exception as e:
        log(f'❌ Error enviando mensaje de Telegram: {e}')
        return False

def main():
    """Función principal - Bot de Despegar Argentina MEJORADO"""
    log("🚀 === BOT DE DESPEGAR ARGENTINA - VERSIÓN MEJORADA ===")
    log(f"💰 Buscando vuelos BUE->MIA por menos de ${MAX_PRICE_PESOS:,.0f} pesos")
    log(f"🌐 URL objetivo: https://www.despegar.com.ar/vuelos/bue/mia/")
    
    vuelos = buscar_despegar()
    
    if vuelos:
        log(f"\n🎉 === RESULTADOS ===")
        log(f"✅ {len(vuelos)} vuelos encontrados:")
        
        for i, vuelo in enumerate(vuelos[:8], 1):  # Mostrar top 8
            emoji = "✅" if vuelo['precio'] <= 800000 else "⚠️"
            log(f"  {i}. {emoji} ${vuelo['precio']:,} ARS - {vuelo['texto_original']}")
        
        # Solo enviar por Telegram si está configurado
        if TELEGRAM_TOKEN != 'TU_TOKEN_AQUI' and TELEGRAM_CHAT_ID != 'TU_CHAT_ID_AQUI':
            mensaje = f"✈️ *VUELOS BARATOS EN DESPEGAR* ✈️\n\n"
            mensaje += f"🎯 Ruta: Buenos Aires ➡️ Miami\n"
            mensaje += f"💰 Presupuesto máximo: ${MAX_PRICE_PESOS:,.0f} ARS\n"
            mensaje += f"🌐 Fuente: Despegar Argentina\n\n"
            
            for i, vuelo in enumerate(vuelos[:5], 1):  # Top 5 para Telegram
                mensaje += f"*{i}. ${vuelo['precio']:,.0f} ARS*\n"
                mensaje += f"📝 {vuelo['texto_original']}\n"
                mensaje += f"🔗 [Ver en Despegar]({vuelo['url']})\n\n"
            
            if len(vuelos) > 5:
                mensaje += f"📊 _(+{len(vuelos)-5} vuelos más encontrados)_\n\n"
            
            mensaje += f"⏰ Búsqueda: {datetime.now().strftime('%H:%M:%S')}"
            
            enviar_telegram(mensaje)
        else:
            log("📱 Telegram no configurado - solo mostrando resultados en consola")
            
    else:
        log("❌ === SIN RESULTADOS ===")
        log("💡 Sugerencias:")
        log("  • Verificar conexión a internet")
        log("  • Aumentar el presupuesto máximo")
        log("  • Verificar que el sitio esté funcionando")
        log("  • Revisar manualmente en Despegar")
        
        if TELEGRAM_TOKEN != 'TU_TOKEN_AQUI' and TELEGRAM_CHAT_ID != 'TU_CHAT_ID_AQUI':
            mensaje = f"❌ *NO SE ENCONTRARON VUELOS BARATOS*\n\n"
            mensaje += f"🎯 Ruta: Buenos Aires ➡️ Miami\n"
            mensaje += f"💰 Presupuesto: ${MAX_PRICE_PESOS:,.0f} ARS\n"
            mensaje += f"🌐 Sitio: Despegar Argentina\n\n"
            mensaje += f"💡 Verificar manualmente o ajustar presupuesto\n"
            mensaje += f"⏰ Búsqueda: {datetime.now().strftime('%H:%M:%S')}"
            
            enviar_telegram(mensaje)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        log("🛑 Bot interrumpido por el usuario")
    except Exception as e:
        log(f"💥 Error general: {e}")
        if TELEGRAM_TOKEN != 'TU_TOKEN_AQUI' and TELEGRAM_CHAT_ID != 'TU_CHAT_ID_AQUI':
            enviar_telegram(f"💥 Error en bot Despegar: {e}") 