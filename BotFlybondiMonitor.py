import os
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import requests

# Configuración de Telegram
TELEGRAM_TOKEN = 'TOKEN_DE_TU_BOT_AQUI'
# Puedes poner la cantidad de chats que quieras, solo separados por comas.
TELEGRAM_CHAT_IDS = ["ID_DEL_CHATs con usuarios aqui", "ID_DEL_CHATs con usuarios aqui"]

# URL de Flybondi
FLYBONDI_URL = 'https://flybondi.com/ar/dia-de-la-amistad-2025#'

# Selector del estado del formulario
FORM_STATUS_XPATH = "//*[contains(text(), 'El formulario está cerrado')]"

# Mensaje de alerta
ALERTA_MENSAJE = f"🚨 ¡El formulario de Flybondi está ABIERTO! Entra urgente: {FLYBONDI_URL}"

# Función para enviar mensaje por Telegram
def enviar_telegram(mensaje):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    for chat_id in TELEGRAM_CHAT_IDS:
        data = {"chat_id": chat_id, "text": mensaje}
        try:
            requests.post(url, data=data, timeout=10)
        except Exception as e:
            print(f"[ERROR] No se pudo enviar mensaje Telegram a {chat_id}: {e}")

# Configuración del driver
def configurar_driver():
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_argument('--lang=es-AR')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

# Función principal de monitoreo
def monitorear_flybondi():
    driver = configurar_driver()
    estado_anterior = None
    recarga_count = 0
    driver.get(FLYBONDI_URL)
    time.sleep(5)  # Esperar que cargue la página la primera vez
    try:
        while True:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Refrescando página...")
            driver.refresh()  # Esto sí refresca visualmente
            time.sleep(5)  # Esperar que cargue la página
            try:
                cerrado = driver.find_element(By.XPATH, FORM_STATUS_XPATH)
                estado_actual = 'cerrado'
            except:
                estado_actual = 'abierto'
            recarga_count += 1
            if recarga_count <= 5:
                mensaje = f"[Flybondi] Recarga #{recarga_count}: Estado del formulario: {estado_actual.upper()}"
                enviar_telegram(mensaje)
            if estado_anterior == 'cerrado' and estado_actual == 'abierto':
                print(f"[{datetime.now().strftime('%H:%M:%S')}] ¡El formulario se abrió!")
                enviar_telegram(ALERTA_MENSAJE)
            estado_anterior = estado_actual
            time.sleep(30)
    except KeyboardInterrupt:
        print("Monitoreo detenido por el usuario.")
    finally:
        driver.quit()

if __name__ == "__main__":
    monitorear_flybondi() 