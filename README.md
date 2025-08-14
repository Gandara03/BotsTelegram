# 🤖 Bots de Telegram - Automatización y Monitoreo

Este repositorio contiene una colección de bots de Telegram desarrollados en Python para diferentes propósitos de automatización y monitoreo.

## 📋 Descripción del Proyecto

Este proyecto incluye tres bots principales:

### 1. 🚀 BotDespegarSimple.py
Bot para monitorear precios de vuelos en Despegar Argentina. Utiliza Selenium para web scraping y envía alertas por Telegram cuando encuentra vuelos por debajo de un precio específico.

**Características:**
- Monitoreo automático de precios de vuelos
- Configuración de precio máximo ($890.000 pesos argentinos)
- Manejo robusto de cookies y popups
- Envío de alertas por Telegram

### 2. 🛩️ BotFlybondiMonitor.py
Bot para monitorear el estado de formularios en Flybondi. Detecta cuando un formulario se abre y envía alertas inmediatas.

**Características:**
- Monitoreo continuo del estado de formularios
- Detección automática de cambios de estado
- Alertas en tiempo real por Telegram
- Configuración personalizable de intervalos

### 3. 🎬 BotTelegramGenvideosIA.py
Bot avanzado para generación automática de videos usando IA. Integra con Google Generative AI (Veo 3) y proporciona una interfaz conversacional completa.

**Características:**
- Sistema de prompts profesionales para diferentes estilos de video
- Interfaz conversacional guiada
- Integración con Google Generative AI
- Base de datos de prompts optimizados
- Soporte para múltiples estilos: videoblog, comedia, cinematográfico, etc.

## 🚀 Instalación

### Prerrequisitos
- Python 3.8+
- Chrome/Chromium browser
- Cuenta de Telegram con bot configurado

### Dependencias
```bash
pip install -r requirements.txt
```

### Variables de Entorno
Crear un archivo `.env` con:
```env
TELEGRAM_TOKEN=tu_token_aqui
TELEGRAM_CHAT_ID=tu_chat_id_aqui
GOOGLE_API_KEY=tu_api_key_de_google_aqui
```

## 📁 Estructura del Proyecto
```
BotsTelegram/
├── BotDespegarSimple.py      # Bot de monitoreo de vuelos
├── BotFlybondiMonitor.py     # Bot de monitoreo de formularios
├── BotTelegramGenvideosIA.py # Bot de generación de videos con IA
├── .gitignore                # Archivos a ignorar en Git
├── README.md                 # Este archivo
└── requirements.txt          # Dependencias del proyecto
```

## 🔧 Configuración

### Bot de Telegram
1. Crear un bot con @BotFather en Telegram
2. Obtener el token del bot
3. Configurar el chat ID donde se enviarán las notificaciones

### Configuración de Selenium
- Los bots utilizan Chrome WebDriver
- Se instala automáticamente con `webdriver_manager`
- Configurado para evitar detección de bots

## 📱 Uso

### BotDespegarSimple
```bash
python BotDespegarSimple.py
```

### BotFlybondiMonitor
```bash
python BotFlybondiMonitor.py
```

### BotTelegramGenvideosIA
```bash
python BotTelegramGenvideosIA.py
```

## ⚠️ Notas Importantes

- **Seguridad**: Nunca compartas tokens o claves API en el código
- **Uso Responsable**: Respeta los términos de servicio de los sitios web
- **Límites de Rate**: Los bots incluyen delays para evitar sobrecarga
- **Legales**: Verifica que el uso cumpla con las políticas de cada plataforma

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 📞 Soporte

Para soporte técnico o preguntas, por favor abre un issue en este repositorio.

---

**Desarrollado con ❤️ para automatizar tareas y mejorar la productividad** 