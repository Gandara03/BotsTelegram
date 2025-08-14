"""
Proyecto de automatización estilo N8N con Python
Sistema de generación automática de videos desde Telegram
Flujo conversacional guiado para Veo 3 con prompts profesionales
"""

import os
import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from dotenv import load_dotenv
import google.generativeai as genai
import json

# Cargar variables de entorno
# load_dotenv()  # Comentado temporalmente - usando variables hardcodeadas

# Configuración de logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class ProfessionalPromptsDatabase:
    """Base de datos de prompts profesionales reales para Veo 3"""
    
    STYLES = {
        "videoblog": {
            "name": "🎬 Videoblog / Presentación",
            "description": "Videos educativos y presentaciones con personajes"
        },
        "comedia": {
            "name": "😂 Comedia / Parodia", 
            "description": "Videos divertidos y parodias"
        },
        "cinematico": {
            "name": "🎞️ Cinemático",
            "description": "Videos con estilo cinematográfico"
        },
        "entrevista": {
            "name": "🎙️ Entrevista Viral",
            "description": "Entrevistas y testimonios virales"
        },
        "vlog_selfie": {
            "name": "🤳 Vlog Selfie",
            "description": "Videos estilo vlog en primera persona"
        },
        "asmr": {
            "name": "🔉 ASMR",
            "description": "Videos relajantes y sensoriales"
        }
    }
    
    # Prompts profesionales reales para usar como referencia
    REFERENCE_PROMPTS = {
        "videoblog": {
            "mario_bros": {
                "name": "👨‍🦱 Mario Bros Realista (Vlog Intro)",
                "prompt_spanish": "Plano medio de un personaje hiperrealista inspirado en 'Mario Bros'. Es un hombre alegre y robusto de unos 40 años con un prominente bigote oscuro. Viste su icónica gorra roja con una 'M' y un overol de mezclilla azul sobre una camisa roja. Está en una silla de oficina en un moderno estudio de podcast y habla a la cámara con voz animada. Diálogo: Si estás buscando la guía definitiva para aprender a usar VEO 3 desde cero, has llegado al sitio ideal. ¿Verdad, Libertador?",
                "prompt_english": "A medium shot of a hyper-realistic character inspired by 'Mario Bros'. He is a cheerful, portly man in his 40s with a prominent, thick dark mustache. He is wearing his iconic red cap with an 'M' logo, and blue denim overalls over a red shirt. He is sitting in an ergonomic office chair with a professional microphone in front of him. The background is a modern, cozy podcast studio with dark grey soundproof panels and warm LED ambient lighting. He looks directly at the camera, speaking with an upbeat and enthusiastic voice. No subtitles. Dialogue: Si estás buscando la guía definitiva para aprender a usar VEO 3 desde cero, has llegado al sitio ideal. Verdad, Libertador?"
            },
            "simon_bolivar": {
                "name": "🏛️ Simón Bolívar (Vlog Intro)",
                "prompt_spanish": "Plano medio de un personaje hiperrealista parecido a Simón Bolívar. Un hombre de unos 40 años con un uniforme militar del siglo XIX muy detallado. Lleva unos auriculares modernos. Está en una silla de oficina en un moderno estudio de podcast y habla a la cámara con expresión seria y elocuente. Diálogo: Así es. Cómo usar VEO 3, cuál es la mejor estructura para escribir un prompt, y muchísima más información que nadie te ha contado.",
                "prompt_english": "A medium shot of a hyper-realistic character closely resembling the historical figure Simón Bolívar. He is a man in his 40s with a commanding presence and prominent dark sideburns. He is wearing a detailed 19th-century military uniform: a high-collared, dark blue jacket with a vibrant red chest panel and intricate gold leaf embroidery. He is wearing a modern professional headset. He is sitting in an ergonomic office chair in a modern, cozy podcast studio with dark grey soundproof panels and warm LED ambient lighting. He looks at the camera with a serious, eloquent expression. No subtitles. Dialogue: Así es. Cómo usar VEO 3, cuál es la mejor estructura para escribir un prompt, y muchisima más información que nadie te ha contado."
            },
            "alien_consultor": {
                "name": "👽 Alien Consultor (Vlog Intro)",
                "prompt_spanish": "Plano medio de un alien gris hiperrealista vestido con camisa y corbata. Está en una silla de oficina en un moderno estudio de podcast. Mira a la cámara y habla. Mientras habla, señala sutilmente hacia abajo con un dedo largo y fino. Diálogo: Y recuerda, tienes la línea de tiempo abajo para ir directamente al contenido que te interese. Sonidos: Voz masculina clara, profesional, con un tono neutral y calmado.",
                "prompt_english": "A medium shot of a hyper-realistic 'grey' alien with a slender neck, a large cranium, and big, black, almond-shaped eyes. The alien is wearing a crisp white business shirt and a dark, slim tie. He is sitting in an ergonomic office chair in a modern, cozy podcast studio with dark grey soundproof panels and warm LED ambient lighting. The character looks at the camera and speaks. While speaking, he subtly points down with a long, thin finger. No subtitles. Dialogue: Y recuerda, tienes la línea de tiempo abajo para ir directamente al contenido que te interese.. Sounds: Clear, professional male voice with a neutral and calm tone."
            }
        },
        "comedia": {
            "trex_standup": {
                "name": "🦕 T-Rex Comediante",
                "prompt_spanish": "Plano medio cercano de un Tyrannosaurus Rex hiperrealista en un escenario de comedia. Sostiene exitosamente un micrófono cerca de su boca; su pequeña mano derecha de dos dedos está firmemente envuelta alrededor del cuerpo del micrófono. Tiene una expresión confiada y presumida en su cara. El escenario tiene un fondo de pared de ladrillo clásico, iluminado por un solo foco brillante. El T-Rex tiene una entrega cómica perfecta y seria. Diálogo: ¿Saben dónde vive Iron Man?... Porque yo no sé. Sonidos: Después del remate, una fuerte explosión de risas y aplausos del público.",
                "prompt_english": "Medium close-up shot of a massive, hyper-realistic Tyrannosaurus Rex on a stand-up comedy stage. He is successfully holding a microphone up to his mouth; his small, two-fingered right hand is wrapped firmly around the microphone's body, just below the grille. He has a confident and smug comedic expression on his face. The stage has a classic brick wall background, illuminated by a single, bright spotlight. The T-Rex has a perfect, deadpan comedic delivery. No subtitles. Dialogue: Do you know where Iron Man lives?... Because I don't know.. Sounds: After the punchline, a loud burst of audience laughter and applause."
            },
            "darth_vader_talkshow": {
                "name": "🎭 Darth Vader Talk Show",
                "prompt_spanish": "Plano general de un plató de TV con podios. En ellos están personajes parecidos a Darth Vader y Luke Skywalker. Vader se desploma angustiado sobre su podio, gritando dramáticamente. Diálogo: ¡NOOOO! ¡Yo sí soy tu padreeee! ¡La Fuerza me lo dijo!. Sonidos: El grito angustiado desde el casco y los murmullos del público.",
                "prompt_english": "A cinematic wide shot of a television talk show set with a judicial theme and guest podiums. On the left, a character resembling Darth Vader stands at a podium. On the right, a young man resembling Luke Skywalker stands at another. The Darth Vader character suddenly slumps over his podium in anguish, shaking his helmet in denial, and shouts with a dramatic voice. No subtitles. Dialogue: ¡NOOOO! ¡Yo sí soy tu padreeee! ¡La Fuerza me lo dijo!. Sounds: A loud, anguished, and dramatic shout from inside the Vader helmet, mixed with the shocked murmurs of a live studio audience."
            }
        },
        "cinematico": {
            "mad_max_chase": {
                "name": "🏎️ Mad Max Persecución",
                "prompt_spanish": "Estilo cinematográfico hiperrealista de Mad Max. Un plano de seguimiento lateral, en ángulo bajo y muy amplio. Un 'muscle car' oxidado y modificado acelera por un desierto agrietado, levantando polvo. Al fondo, un camión de guerra monstruoso lo persigue. Sonidos: El grito agudo del motor del coche y el rugido grave del camión.",
                "prompt_english": "Hyper-realistic, gritty cinematic style of Mad Max. An extreme wide, low-angle tracking shot from the side. A small, heavily modified rusty muscle car with a supercharged engine kicks up a massive plume of orange dust as it speeds desperately across a sun-scorched, cracked desert floor. In the background, a monstrous, heavily armored war rig is relentlessly pursuing it. The sky is a harsh, washed-out yellow. Sounds: The high-pitched scream of the muscle car's engine, mixed with the deep, guttural roar of the war rig's diesel engine."
            }
        },
        "entrevista": {
            "senora_ovni": {
                "name": "👵 Señora del OVNI",
                "prompt_spanish": "Video estilo entrevista en la calle. Una reportera entrevista a una señora mayor en bata y con rulos. Al fondo, gente señala a un OVNI que flota sobre una iglesia. Diálogo de la Reportera: Señora, ¿Es verdad que ud vio el objeto en el cielo?. Diálogo de la abuela: Claro que lo vi. Bajaron anoche. Me tocaron la puerta, pero les dije que no podia ir porque mañana tengo Bingo donde Carmencita. Sonidos: Voces, murmullo del pueblo y un zumbido etéreo del objeto.",
                "prompt_english": "A street interview style video. Over-the-shoulder shot of a female reporter holding a microphone. A short elderly woman in a floral robe and curlers gives a serious interview. Background: a small town square, people pointing at the sky, while a glowing object floats above the church tower. No subtitles. Reporter's Dialogue: Señora, Es verdad que ud vio el objeto en el cielo?. The grandma replies: Claro que lo vi. Bajaron anoche. Me tocaron la puerta, pero les dije que no podía ir porque mañana tengo Bingo donde Carmencita. Sounds: The voices, the murmur of the town square, and the faint, ethereal hum of the floating object."
            }
        },
        "vlog_selfie": {
            "mona_lisa": {
                "name": "🖼️ Mona Lisa Vlog",
                "prompt_spanish": "Video selfie de una mujer parecida a la Mona Lisa. Sostiene un smartphone con el brazo extendido en un estudio de arte. Susurra a la cámara. Un hombre parecido a Leonardo da Vinci se asoma y le habla. Cuando él se va, ella pone los ojos en blanco y suspira. Diálogo de Mona Lisa: Uff, no se imaginan el dolor de cara. Llevo como tres horas con esta sonrisita.... Diálogo de Leonardo: Solo un poco más de misterio en los ojos, querida! Y mantén esa sonrisa!. Sonidos: El rasguño de un pincel, la voz de Leonardo y el suspiro de Mona Lisa.",
                "prompt_english": "A selfie video of a woman resembling the Mona Lisa, holding a modern smartphone at arm's length, her Renaissance-era sleeve is clearly visible. The style is YouTube VLog like. She is in a dimly lit art studio, whispering to her phone. From behind her, an old man resembling Leonardo da Vinci leans into the frame and speaks cheerfully. After he moves away, Mona Lisa rolls her eyes at the camera and sighs. No subtitles. Mona Lisa's Dialogue: Uff, no se imaginan el dolor de cara. Llevo como tres horas con esta sonrisita.... Leonardo's Dialogue: Solo un poco más de misterio en los ojos, querida! Y mantén esa sonrisal. Sounds: The soft scratching of a paintbrush, Leonardo's cheerful voice, and Mona Lisa's final, exasperated sigh."
            },
            "cristobal_colon": {
                "name": "🧭 Cristóbal Colón Motivacional",
                "prompt_spanish": "Video selfie de un personaje inspirado en Cristóbal Colón en la cubierta de una carabela. El océano está detrás. Habla a la cámara como un coach motivacional. Hace un vistazo nervioso al decir 'inva...'. Diálogo: Me dijeron que el mundo era plano, mírenme ahora! A punto de inva... que digo, descubrir La pequeña Venecia. La clave es la mentalidad. Mantén tu enfoque, lograrás todo lo que quieras.. Sonidos: Olas, crujido de la madera y la voz fuerte del personaje.",
                "prompt_english": "A selfie video of a character inspired by Christopher Columbus, on the wooden deck of a 15th-century caravel ship. The vast ocean is behind him. He speaks to the camera with the energy of a motivational coach. He makes a slight, nervous glance to the side when he says the word 'inva...'. No subtitles. Dialogue: Me dijeron que el mundo era plano, mirenme ahora! A punto de inva... que digo, descubrir La pequeña Venecia. La clave es la mentalidad. Mantén tu enfoque, lograrás todo lo que quieras.. Sounds: The sound of ocean waves, the creaking of the wooden ship, and the character's loud, projecting voice."
            },
            "yeti_motorizado": {
                "name": "🏔️ Yeti Motorizado",
                "prompt_spanish": "Video selfie de un Yeti de pelaje blanco conduciendo una mototaxi a alta velocidad por una ciudad latina. Sostiene la cámara con el brazo extendido. El viento le mueve el pelo. Tiene una expresión de confianza. Diálogo: ¿Qué pasó, el mío? Mientras voy a Petare quiero contarte el beta de la Yulexi, ¿o ya te lo sabes?. Sonidos: Rugido del motor, bocinas, ambiente de ciudad y la voz del personaje con acento venezolano urbano.",
                "prompt_english": "A realistic selfie video of a massive, white-furred Yeti driving a 'mototaxi' motorcycle at high speed through the bustling streets of a Latin American city. He holds the camera at arm's length, his shaggy arm clearly visible. The wind blows his white fur back. He has a confident, street-smart expression. No subtitles. Dialogue: Que pasó el mio, mientras voy a Petare quiero contarte el Beta de la Yulexi, o ya te lo sabes?. Sounds: The loud roar of the motorcycle engine, honking cars, city ambience, and the character's voice with a confident, urban Venezuelan accent."
            }
        },
        "asmr": {
            "zapatilla_torta": {
                "name": "🍰 Zapatilla de Torta",
                "prompt_spanish": "Video ASMR hiperrealista en plano macro. Un cuchillo afilado corta lentamente una zapatilla de baloncesto que en realidad es una torta realista. La suela es glaseado y los paneles son fondant. El sonido es suave y aéreo al cortar el bizcocho y la crema.",
                "prompt_english": "A hyper-realistic ASMR video shot in extreme macro perspective. A razor-sharp knife slowly slices through a classic basketball sneaker that is secretly made of hyper-realistic cake. The 'rubber' sole is white frosting and the 'leather' panels are colored fondant. Each cut delivers a soft, airy, and slightly moist sound as it cuts through the sponge cake and the gentle squish of the cream layers"
            },
            "cubo_rubik_gelatina": {
                "name": "🧊 Cubo de Rubik Gelatina",
                "prompt_spanish": "Video ASMR hiperrealista en plano macro. Un cuchillo fino corta lentamente un Cubo de Rubik hecho de gelatina translúcida y multicolor. El sonido es un corte suave, húmedo y tembloroso, seguido de un 'plop' satisfactorio.",
                "prompt_english": "A hyper-realistic ASMR video shot in extreme macro perspective. A thin, razor-sharp knife slowly slices through a perfectly formed Rubik's Cube that is made of wobbly, translucent, multi-colored gelatin. The object rests on a clean, white, reflective surface. Each cut delivers a soft, wet, and jiggly slicing sound, followed by a satisfying 'plop' as the cut piece separates and wobbles."
            }
        }
    }

    # Mapeo para facilitar la navegación
    STYLE_TO_REFERENCES = {
        "videoblog": ["mario_bros", "simon_bolivar", "alien_consultor"],
        "comedia": ["trex_standup", "darth_vader_talkshow"],
        "cinematico": ["mad_max_chase"],
        "entrevista": ["senora_ovni"],
        "vlog_selfie": ["mona_lisa", "cristobal_colon", "yeti_motorizado"],
        "asmr": ["zapatilla_torta", "cubo_rubik_gelatina"]
    }

class ConversationState:
    """Maneja los estados de la conversación"""
    WAITING_STYLE = "waiting_style"
    WAITING_REFERENCE = "waiting_reference" 
    WAITING_TOPIC = "waiting_topic"
    COMPLETED = "completed"

class VideoAutomationBot:
    def __init__(self):
        # Configuración desde código (fallback para las variables de entorno)
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN', 'Aqui tu token del bot')
        self.gemini_api_key = os.getenv('GEMINI_API_KEY', 'Aqui tu API de Gemini')
        self.model_name = "gemini-2.5-flash"
        self.application = None
        
        # Sistema de estados por usuario
        self.user_states = {}
        self.user_data = {}
        
        # Configurar Gemini
        if self.gemini_api_key and self.gemini_api_key != 'tu_api_key_de_gemini_aqui':
            genai.configure(api_key=self.gemini_api_key)
            self.gemini_model = genai.GenerativeModel(self.model_name)
            logger.info("✅ Gemini 2.0 Flash configurado correctamente")
        else:
            self.gemini_model = None
            logger.warning("⚠️ Gemini API key no configurada")
        
        if not self.bot_token:
            raise ValueError("❌ TELEGRAM_BOT_TOKEN no encontrado en variables de entorno")
    
    def get_user_state(self, user_id: int) -> str:
        """Obtiene el estado actual del usuario"""
        return self.user_states.get(user_id, ConversationState.WAITING_STYLE)
    
    def set_user_state(self, user_id: int, state: str):
        """Establece el estado del usuario"""
        self.user_states[user_id] = state
    
    def get_user_data(self, user_id: int) -> dict:
        """Obtiene los datos del usuario"""
        if user_id not in self.user_data:
            self.user_data[user_id] = {}
        return self.user_data[user_id]
    
    def clear_user_data(self, user_id: int):
        """Limpia los datos del usuario"""
        self.user_states.pop(user_id, None)
        self.user_data.pop(user_id, None)

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /start - Inicia el flujo conversacional"""
        user_id = update.effective_user.id
        self.clear_user_data(user_id)
        
        await self.show_style_selection(update)
    
    async def show_style_selection(self, update: Update):
        """Muestra la selección de estilos de video"""
        user_id = update.effective_user.id
        self.set_user_state(user_id, ConversationState.WAITING_STYLE)
        
        welcome_message = """🎬 **¡Hola! Soy tu asistente para crear videos virales con Veo 3.**

Para comenzar, dime...

**¿Qué estilo de video crearás hoy?**

Elige una de las opciones abajo 👇"""
        
        # Crear botones para estilos
        keyboard = []
        for style_key, style_data in ProfessionalPromptsDatabase.STYLES.items():
            keyboard.append([InlineKeyboardButton(
                style_data["name"], 
                callback_data=f"style_{style_key}"
            )])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if update.message:
            await update.message.reply_text(welcome_message, parse_mode='Markdown', reply_markup=reply_markup)
        else:
            await update.callback_query.edit_message_text(welcome_message, parse_mode='Markdown', reply_markup=reply_markup)

    async def show_reference_selection(self, update: Update, style: str):
        """Muestra la selección de videos de referencia"""
        user_id = update.effective_user.id
        user_data = self.get_user_data(user_id)
        user_data['selected_style'] = style
        self.set_user_state(user_id, ConversationState.WAITING_REFERENCE)
        
        style_name = ProfessionalPromptsDatabase.STYLES[style]["name"]
        message = f"""✨ **¡Excelente elección!** Has elegido: {style_name}

Ahora, para definir mejor la estructura del prompt...

**¿A qué video quieres que se parezca?**

Elige el estilo de referencia que más te guste 👇"""
        
        # Crear botones para referencias del estilo seleccionado
        keyboard = []
        reference_keys = ProfessionalPromptsDatabase.STYLE_TO_REFERENCES.get(style, [])
        
        for ref_key in reference_keys:
            ref_data = ProfessionalPromptsDatabase.REFERENCE_PROMPTS[style][ref_key]
            keyboard.append([InlineKeyboardButton(
                ref_data["name"], 
                callback_data=f"ref_{style}_{ref_key}"
            )])
        
        # Botón para volver atrás
        keyboard.append([InlineKeyboardButton("⬅️ Volver a estilos", callback_data="back_to_styles")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.callback_query.edit_message_text(message, parse_mode='Markdown', reply_markup=reply_markup)

    async def ask_for_topic(self, update: Update, style: str, reference: str):
        """Pregunta por el tema del video"""
        user_id = update.effective_user.id
        user_data = self.get_user_data(user_id)
        user_data['selected_reference'] = reference
        self.set_user_state(user_id, ConversationState.WAITING_TOPIC)
        
        ref_name = ProfessionalPromptsDatabase.REFERENCE_PROMPTS[style][reference]["name"]
        
        message = f"""🎯 **Perfecto!** Usaremos esta estructura como base:
{ref_name}

Finalmente...

**¿De qué deberá tratarse el video?**

Ejemplos:
• "Un robot explicando la historia de la pizza"
• "Albert Einstein en la playa descubriendo la relatividad"
• "Un chef medieval enseñando recetas modernas"

💬 Escribe tu idea abajo:"""
        
        # Crear teclado solo con opción de reiniciar
        keyboard = [[InlineKeyboardButton("🔄 Empezar de nuevo", callback_data="restart")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.callback_query.edit_message_text(message, parse_mode='Markdown', reply_markup=reply_markup)

    async def generate_final_prompt_with_gemini(self, update: Update, topic: str):
        """Genera el prompt final usando Gemini con el prompt de referencia profesional"""
        user_id = update.effective_user.id
        user_data = self.get_user_data(user_id)
        
        style = user_data.get('selected_style')
        reference = user_data.get('selected_reference')
        
        if not style or not reference:
            await update.message.reply_text("❌ Error: Datos de sesión perdidos. Por favor usa /start para comenzar de nuevo.")
            return
        
        # Obtener el prompt de referencia profesional
        reference_data = ProfessionalPromptsDatabase.REFERENCE_PROMPTS[style][reference]
        reference_prompt = reference_data["prompt_english"]  # Usamos la versión en inglés como referencia
        
        if not self.gemini_model:
            await update.message.reply_text("❌ Gemini no está configurado. Mostrando prompt de referencia base...")
            await self.show_basic_prompt(update, style, reference, topic)
            return
        
        try:
            await update.message.reply_text("🤖 Generando prompt personalizado con Gemini...")
            
            # Prompt del sistema para Gemini
            system_prompt = f"""
Eres un experto en creación de prompts para Veo 3 (generación de videos con IA).

Tu tarea es tomar un PROMPT DE REFERENCIA profesional y adaptarlo para una nueva historia/tema manteniendo la misma estructura, estilo y calidad cinematográfica.

PROMPT DE REFERENCIA:
{reference_prompt}

NUEVA HISTORIA/TEMA:
{topic}

INSTRUCCIONES IMPORTANTES:
1. Mantén la misma estructura técnica (tipo de plano, ángulos, iluminación, etc.)
2. Reemplaza el contenido/personajes/historia con la nueva información
3. Conserva el mismo nivel de detalle y especificidad técnica
4. Mantén el mismo estilo visual y atmosférico
5. Incluye diálogos y sonidos apropiados para la nueva historia
6. El resultado debe ser un prompt listo para usar en Veo 3

FORMATO DE IDIOMA ESPECÍFICO:
- Toda la descripción técnica debe estar en INGLÉS (planos, cámara, iluminación, etc.)
- Los DIÁLOGOS deben estar en ESPAÑOL con TONO ARGENTINO
- Los SONIDOS pueden estar en inglés
- Mantén "No subtitles" en inglés

TONO Y EXPRESIONES ARGENTINAS:
- El diálogo debe sonar natural y argentino
- Si es apropiado para el contexto, puedes usar estas expresiones argentinas:
  "Estoy hasta las manos", "Acá el que no corre, vuela", "Siempre buscando la quinta pata al gato", 
  "Me cortaron las piernas", "Pegame un tubazo", "Más perdido que turco en la neblina", 
  "Pero vos querés la chancha y los veinte!", "Agarraste para el lado de los tomates",
  "No hay tu tía", "Estar en el horno", "¡Qué quilombo!", "Vamos a tomar unas birras",
  "Tomar el bondi", "¡Qué zarpado!", "Cheto", "Pibe", "No seas ortiva", "Gauchada", 
  "Ponerse la gorra", "Boludo", "Chamuyar"
- USA SOLO las expresiones que encajen naturalmente con el contexto y tono del video
- Evita expresiones vulgares si el contexto no lo requiere
- El tono debe ser auténticamente argentino pero apropiado para el tema

FORMATO DE RESPUESTA:
Responde SOLO con el nuevo prompt en el formato especificado, sin explicaciones adicionales.
"""
            
            # Generar con Gemini usando contexto separado
            def generate_with_gemini():
                return self.gemini_model.generate_content(system_prompt)
            
            # Ejecutar en thread separado para evitar conflictos de event loop
            response = await asyncio.get_event_loop().run_in_executor(None, generate_with_gemini)
            
            generated_prompt = response.text.strip()
            
            # Guardar el prompt generado para hashtags
            user_data = self.get_user_data(update.effective_user.id)
            user_data['last_generated_prompt'] = generated_prompt
            
            # Mostrar resultado al usuario
            await self.show_generated_prompt(update, style, reference, topic, reference_prompt, generated_prompt)
            
        except Exception as e:
            logger.error(f"Error con Gemini: {e}")
            await update.message.reply_text(
                f"❌ Error al generar con Gemini: {str(e)}\n\nMostrando prompt de referencia base..."
            )
            await self.show_basic_prompt(update, style, reference, topic)

    async def show_generated_prompt(self, update: Update, style: str, reference: str, topic: str, reference_prompt: str, generated_prompt: str):
        """Muestra el prompt generado por Gemini"""
        user_id = update.effective_user.id
        
        style_name = ProfessionalPromptsDatabase.STYLES[style]["name"]
        ref_name = ProfessionalPromptsDatabase.REFERENCE_PROMPTS[style][reference]["name"]
        
        response_message = f"""🎬 **¡Prompt personalizado generado con Gemini!**

**📋 Resumen:**
• **Estilo:** {style_name}
• **Referencia:** {ref_name}
• **Tu historia:** {topic}

**🎯 PROMPT FINAL PARA VEO 3:**
```
{generated_prompt}
```

**📖 Prompt de referencia usado:**
```
{reference_prompt[:200]}...
```

**💡 Consejos:**
• Copia el prompt final y úsalo en Veo 3
• Ajusta duración según necesites (5s, 10s, etc.)
• Experimenta con small variations

**🔄 ¿Quieres crear otro video?** Usa /start"""
        
        # Teclado con opciones finales - agregando hashtags
        keyboard = [
            [InlineKeyboardButton("🚀 Crear otro video", callback_data="restart")],
            [InlineKeyboardButton("📱 Pedir Hashtags relevantes", callback_data=f"hashtags_{style}_{reference}")],
            [InlineKeyboardButton("🔄 Regenerar prompt", callback_data=f"regenerate_{style}_{reference}")],
            [InlineKeyboardButton("📋 Ver prompt de referencia completo", callback_data=f"show_ref_{style}_{reference}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(response_message, parse_mode='Markdown', reply_markup=reply_markup)
        
        # Limpiar estado
        self.set_user_state(user_id, ConversationState.COMPLETED)

    async def generate_hashtags_with_gemini(self, update: Update, style: str, reference: str):
        """Genera hashtags relevantes usando Gemini"""
        try:
            user_id = update.callback_query.from_user.id
            
            # Obtener el tema y prompt generado anteriormente
            last_topic = self.user_data.get(user_id, {}).get('last_topic', '')
            last_generated_prompt = self.user_data.get(user_id, {}).get('last_generated_prompt', '')
            
            if not last_topic or not last_generated_prompt:
                await update.callback_query.edit_message_text(
                    "❌ Error: No se encontró el prompt anterior. Usa /start para comenzar de nuevo."
                )
                return
                
            await update.callback_query.edit_message_text("🎯 Generando hashtags relevantes...")
            
            if not self.gemini_model:
                # Hashtags básicos si no hay Gemini
                basic_hashtags = f"""
🏷️ **HASHTAGS GENERADOS**

**Español (8):**
#VideoViral #ContenidoArgentino #Veo3 #IACreativa #TendenciasTikTok #YouTubeShorts #ReelsInstagram #ContenidoOriginal

**English (7):**
#ViralVideo #AIGenerated #Veo3 #ContentCreator #TikTokTrend #YouTubeShorts #InstagramReels

📋 **PASOS A SEGUIR:**

**1️⃣ CREAR VIDEO EN VEO 3:**
• Ir a: https://labs.google/fx/es-419/tools/flow
• Pegar el prompt generado
• Hacer el video
• Descargar con máxima calidad (1080p)

**2️⃣ ADAPTAR EN RUNWAYML:**
• Ir a: https://app.runwayml.com/video-tools/teams/alexis20143/ai-tools/generate
• Seleccionar modelo **Gen-3 Turbo**
• Describir cómo completar la parte de arriba y abajo del video para adaptarlo a videos virales de TikTok, YouTube y Reels

🎯 **¡Tu contenido está listo para ser viral!**
                """
                
                keyboard = [
                    [InlineKeyboardButton("🚀 Crear otro video", callback_data="start_new")],
                    [InlineKeyboardButton("📋 Ver prompt original", callback_data=f"show_ref_{style}_{reference}")]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.callback_query.edit_message_text(
                    basic_hashtags,
                    reply_markup=reply_markup,
                    parse_mode='Markdown'
                )
                return
            
            # Generar hashtags con Gemini
            def generate_hashtags():
                hashtag_prompt = f"""
                Basándote en este prompt de video: "{last_generated_prompt}"
                Y el tema: "{last_topic}"
                
                Genera exactamente:
                - 8 hashtags en ESPAÑOL (relacionados con el contenido, estilo argentino, redes sociales)
                - 7 hashtags en INGLÉS (virales, trending, internacionales)
                
                Formato de respuesta:
                **Español (8):**
                #hashtag1 #hashtag2 #hashtag3 #hashtag4 #hashtag5 #hashtag6 #hashtag7 #hashtag8
                
                **English (7):**
                #hashtag1 #hashtag2 #hashtag3 #hashtag4 #hashtag5 #hashtag6 #hashtag7
                
                Los hashtags deben ser:
                - Relevantes al contenido del video
                - Optimizados para TikTok, YouTube Shorts, Instagram Reels
                - Incluir algunos trending del momento
                - Mezclar hashtags específicos y generales
                """
                
                try:
                    response = self.gemini_model.generate_content(hashtag_prompt)
                    return response.text
                except Exception as e:
                    return f"Error generando hashtags: {str(e)}"
            
            # Ejecutar la generación en un hilo separado
            hashtags_result = await asyncio.get_event_loop().run_in_executor(None, generate_hashtags)
            
            # Mensaje final con pasos detallados
            final_message = f"""
🏷️ **HASHTAGS GENERADOS**

{hashtags_result}

📋 **PASOS A SEGUIR:**

**1️⃣ CREAR VIDEO EN VEO 3:**
• Ir a: https://labs.google/fx/es-419/tools/flow
• Pegar el prompt generado
• Hacer el video
• Descargar con máxima calidad (1080p)

**2️⃣ ADAPTAR EN RUNWAYML:**
• Ir a: https://app.runwayml.com/video-tools/teams/alexis20143/ai-tools/generate
• Seleccionar modelo **Gen-3 Turbo**
• Describir cómo completar la parte de arriba y abajo del video para adaptarlo a videos virales de TikTok, YouTube y Reels

🎯 **¡Tu contenido está listo para ser viral!**
            """
            
            keyboard = [
                [InlineKeyboardButton("🚀 Crear otro video", callback_data="start_new")],
                [InlineKeyboardButton("🔄 Regenerar hashtags", callback_data=f"hashtags_{style}_{reference}")],
                [InlineKeyboardButton("📋 Ver prompt original", callback_data=f"show_ref_{style}_{reference}")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.callback_query.edit_message_text(
                final_message,
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
            
        except Exception as e:
            await update.callback_query.edit_message_text(
                f"❌ Error generando hashtags: {str(e)}\n\nUsa /start para comenzar de nuevo."
            )

    async def show_basic_prompt(self, update: Update, style: str, reference: str, topic: str):
        """Muestra el prompt de referencia básico cuando Gemini no está disponible"""
        style_name = ProfessionalPromptsDatabase.STYLES[style]["name"]
        ref_name = ProfessionalPromptsDatabase.REFERENCE_PROMPTS[style][reference]["name"]
        reference_prompt = ProfessionalPromptsDatabase.REFERENCE_PROMPTS[style][reference]["prompt_english"]
        
        response_message = f"""🎬 **Prompt de referencia**

**📋 Resumen:**
• **Estilo:** {style_name}
• **Referencia:** {ref_name}
• **Tu historia:** {topic}

**🎯 PROMPT DE REFERENCIA:**
```
{reference_prompt}
```

**💡 Para personalizarlo:**
• Reemplaza personajes/lugares con tu historia
• Mantén la estructura técnica
• Adapta diálogos y sonidos

**🔄 ¿Quieres crear otro video?** Usa /start"""
        
        keyboard = [[InlineKeyboardButton("🚀 Crear otro video", callback_data="restart")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(response_message, parse_mode='Markdown', reply_markup=reply_markup)

    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Maneja todos los callbacks de botones"""
        query = update.callback_query
        await query.answer()
        
        user_id = update.effective_user.id
        data = query.data
        
        if data == "restart" or data == "back_to_styles":
            self.clear_user_data(user_id)
            await self.show_style_selection(update)
            
        elif data.startswith("style_"):
            style = data.replace("style_", "")
            await self.show_reference_selection(update, style)
            
        elif data.startswith("ref_"):
            parts = data.replace("ref_", "").split("_", 1)
            style = parts[0]
            reference = parts[1]
            await self.ask_for_topic(update, style, reference)
            
        elif data.startswith("regenerate_"):
            user_data = self.get_user_data(user_id)
            last_topic = user_data.get('last_topic', '')
            if last_topic:
                await self.generate_final_prompt_with_gemini(update, last_topic)
            else:
                await query.edit_message_text("❌ No se puede regenerar. Usa /start para crear un nuevo video.")
                
        elif data.startswith("hashtags_"):
            parts = data.replace("hashtags_", "").split("_", 1)
            style = parts[0]
            reference = parts[1]
            await self.generate_hashtags_with_gemini(update, style, reference)

        elif data.startswith("show_original_prompt_"):
            parts = data.replace("show_original_prompt_", "").split("_", 1)
            style = parts[0]
            reference = parts[1]
            ref_data = ProfessionalPromptsDatabase.REFERENCE_PROMPTS[style][reference]
            reference_prompt = ref_data["prompt_english"]

            message = f"""📖 **Prompt de referencia original**

**{ref_data['name']}**

**🇪🇸 Versión en Español:**
```
{ref_data['prompt_spanish']}
```

**🇺🇸 Versión en Inglés:**
```
{ref_data['prompt_english']}
```

**🎯 PROMPT DE REFERENCIA:**
```
{reference_prompt}
```

**💡 Para personalizarlo:**
• Reemplaza personajes/lugares con tu historia
• Mantén la estructura técnica
• Adapta diálogos y sonidos

**🔄 ¿Quieres crear otro video?** Usa /start"""
            keyboard = [[InlineKeyboardButton("🚀 Crear otro video", callback_data="restart")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(message, parse_mode='Markdown', reply_markup=reply_markup)

        elif data.startswith("show_ref_"):
            parts = data.replace("show_ref_", "").split("_", 1)
            style = parts[0]
            reference = parts[1]
            ref_data = ProfessionalPromptsDatabase.REFERENCE_PROMPTS[style][reference]
            
            message = f"""📖 **Prompt de referencia completo**

**{ref_data['name']}**

**🇪🇸 Versión en Español:**
```
{ref_data['prompt_spanish']}
```

**🇺🇸 Versión en Inglés:**
```
{ref_data['prompt_english']}
```"""
            
            await query.edit_message_text(message, parse_mode='Markdown')

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Maneja mensajes de texto según el estado del usuario"""
        user_id = update.effective_user.id
        state = self.get_user_state(user_id)
        message_text = update.message.text
        
        if state == ConversationState.WAITING_TOPIC:
            # Guardar el tema para posible regeneración
            user_data = self.get_user_data(user_id)
            user_data['last_topic'] = message_text
            
            await self.generate_final_prompt_with_gemini(update, message_text)
        else:
            # Si el usuario envía un mensaje fuera del flujo, reiniciar
            await update.message.reply_text(
                "🤔 Parece que estás fuera del flujo. ¡Empecemos de nuevo!\n\nUsa /start para crear tu video."
            )

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /help - Información de ayuda"""
        help_text = """📋 **Ayuda - Bot de Videos con Veo 3**

**🎯 ¿Cómo funciona?**
1. **Usa /start** para comenzar
2. **Elige un estilo** de video (Videoblog, Comedia, etc.)
3. **Selecciona una referencia** específica 
4. **Describe tu tema** (ej: "Einstein explicando TikTok")
5. **Recibe tu prompt** optimizado por Gemini

**🎬 Estilos disponibles:**
• 🎬 Videoblog / Presentación (3 referencias)
• 😂 Comedia / Parodia (2 referencias)
• 🎞️ Cinemático (1 referencia)
• 🎙️ Entrevista Viral (1 referencia)
• 🤳 Vlog Selfie (3 referencias)
• 🔉 ASMR (2 referencias)

**🤖 Con Gemini 2.0 Flash:**
• Prompts profesionales como referencia
• Adaptación inteligente a tu historia
• Estructura cinematográfica optimizada

**🚀 ¡Usa /start para comenzar!**"""
        
        await update.message.reply_text(help_text, parse_mode='Markdown')

    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /status - Estado del sistema"""
        user_id = update.effective_user.id
        user_state = self.get_user_state(user_id)
        
        gemini_status = "✅ ACTIVO" if self.gemini_model else "❌ NO CONFIGURADO"
        
        total_prompts = sum(len(refs) for refs in ProfessionalPromptsDatabase.STYLE_TO_REFERENCES.values())
        
        status_message = f"""📊 **Estado del Sistema**

**🤖 Bot Status:** ✅ FUNCIONANDO
**🧠 Gemini 2.0 Flash:** {gemini_status}  
**🎬 Prompts profesionales:** ✅ {total_prompts} referencias cargadas
**📝 Estilos disponibles:** 6 categorías
**🎯 Sistema de generación:** IA + Referencias profesionales

**👤 Tu estado actual:** 
{self._format_user_state(user_state)}

**📈 Funcionalidades:**
• ✅ Flujo conversacional guiado
• ✅ Base de datos de prompts profesionales
• ✅ Generación inteligente con Gemini
• ✅ Referencias reales de videos virales
• ✅ Prompts optimizados para Veo 3

**🚀 Usa /start para crear un video**"""
        
        await update.message.reply_text(status_message, parse_mode='Markdown')
    
    def _format_user_state(self, state: str) -> str:
        """Formatea el estado del usuario para mostrarlo"""
        state_messages = {
            ConversationState.WAITING_STYLE: "🎯 Esperando selección de estilo",
            ConversationState.WAITING_REFERENCE: "🎬 Esperando selección de referencia", 
            ConversationState.WAITING_TOPIC: "💭 Esperando descripción del tema",
            ConversationState.COMPLETED: "✅ Sesión completada"
        }
        return state_messages.get(state, "🏠 Listo para empezar (/start)")

    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Maneja errores del bot"""
        logger.error(f"Error en el bot: {context.error}")
        
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ Ocurrió un error. Por favor usa /start para comenzar de nuevo."
            )
    
    def setup_application(self):
        """Configura la aplicación del bot"""
        self.application = Application.builder().token(self.bot_token).build()
        
        # Añadir manejadores
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("status", self.status_command))
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        # Manejador de errores
        self.application.add_error_handler(self.error_handler)
    
    def run(self):
        """Ejecuta el bot de forma síncrona"""
        logger.info("🚀 Iniciando Bot de Videos con Veo 3...")
        logger.info("🎬 Sistema de prompts profesionales activado")
        logger.info(f"📊 {sum(len(refs) for refs in ProfessionalPromptsDatabase.STYLE_TO_REFERENCES.values())} prompts de referencia cargados")
        
        self.setup_application()
        
        logger.info("✅ Bot funcionando correctamente!")
        logger.info("💬 Esperando usuarios para crear videos...")
        
        # Ejecutar el bot usando la forma simple
        self.application.run_polling()

def main():
    """Función principal"""
    print("🎬 Bot de Videos con Veo 3 - Prompts Profesionales")
    print("=" * 50)
    print("🎯 Flujo conversacional guiado")
    print("🤖 Gemini 2.0 Flash + Referencias profesionales")
    print("📊 15 prompts de referencia profesionales")
    print("")
    
    try:
        bot = VideoAutomationBot()
        
        # Ejecutar el bot de manera simple
        bot.run()
        
    except ValueError as e:
        print(f"❌ Error de configuración: {e}")
        print("\n📝 Para configurar el bot:")
        print("1. Asegúrate de tener un token válido de Telegram")
        print("2. Configura GEMINI_API_KEY si quieres IA personalizada")
        
    except KeyboardInterrupt:
        print("\n🛑 Bot detenido por el usuario")
        
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        print("💡 El bot puede estar funcionando en segundo plano")

if __name__ == "__main__":
    main()