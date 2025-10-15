# app.py - AGENTE COMPLETO Y SERVIDOR
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import requests
import os

app = Flask(__name__)

# Configuración
try:
    from config import DEEPSEEK_API_KEY, TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, NOMBRE_TIENDA
except:
    # Valores por defecto si no hay config
    DEEPSEEK_API_KEY = "sk-default"
    TWILIO_ACCOUNT_SID = "AC-default"
    TWILIO_AUTH_TOKEN = "default"
    NOMBRE_TIENDA = "Mi Tienda"

# Base de datos simple de productos
PRODUCTOS = {
    "iphone": {"nombre": "iPhone 15", "precio": 999, "stock": 5},
    "samsung": {"nombre": "Samsung Galaxy", "precio": 799, "stock": 3},
    "macbook": {"nombre": "MacBook Air", "precio": 1299, "stock": 2},
    "airpods": {"nombre": "AirPods Pro", "precio": 199, "stock": 10},
    "ipad": {"nombre": "iPad 10ma", "precio": 599, "stock": 4}
}

class AgenteSimple:
    def consultar_producto(self, mensaje):
        """Busca productos en el mensaje"""
        mensaje = mensaje.lower()
        for producto_id, info in PRODUCTOS.items():
            if producto_id in mensaje:
                return info
        return None
    
    def generar_respuesta(self, mensaje):
        """Genera respuesta inteligente"""
        # Detectar tipo de consulta
        mensaje_lower = mensaje.lower()
        
        if any(palabra in mensaje_lower for palabra in ['hola', 'buenas', 'buenos']):
            return f"¡Hola! 👋 Bienvenido a {NOMBRE_TIENDA}. ¿En qué puedo ayudarte?"
        
        elif any(palabra in mensaje_lower for palabra in ['precio', 'precios', 'cuanto', 'valor']):
            lista = "\n".join([f"• {info['nombre']}: ${info['precio']}" for info in PRODUCTOS.values()])
            return f"📋 **PRECIOS:**\n\n{lista}\n\n¿De cuál quieres saber más?"
        
        elif any(palabra in mensaje_lower for palabra in ['producto', 'qué tienen', 'catalogo']):
            productos_str = ", ".join([info['nombre'] for info in PRODUCTOS.values()])
            return f"🛍️ **PRODUCTOS:**\n\n{productos_str}\n\n¿Cuál te interesa?"
        
        # Buscar producto específico
        producto = self.consultar_producto(mensaje)
        if producto:
            return f"✅ **{producto['nombre']}**\n💰 Precio: ${producto['precio']}\n📦 Stock: {producto['stock']} unidades\n\n¿Te interesa?"
        
        # Respuesta por defecto
        return f"¿En qué producto te interesa? Tenemos: iPhone, Samsung, MacBook, iPad, AirPods. ¿Cuál quieres conocer?"

# Crear agente
agente = AgenteSimple()

# Ruta principal de WhatsApp
@app.route("/whatsapp", methods=['POST'])
def whatsapp_webhook():
    try:
        # Obtener mensaje
        mensaje = request.form.get('Body', '').strip()
        numero = request.form.get('From', '')
        
        print(f"📩 MENSAJE: {numero} -> {mensaje}")
        
        # Generar respuesta
        respuesta = agente.generar_respuesta(mensaje)
        
        print(f"🤖 RESPUESTA: {respuesta}")
        
        # Responder con Twilio
        twiml = MessagingResponse()
        twiml.message(respuesta)
        return str(twiml)
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        twiml = MessagingResponse()
        twiml.message("⚠️ Lo siento, hubo un error. Intenta nuevamente.")
        return str(twiml)

# Rutas básicas
@app.route("/")
def home():
    return f"🤖 {NOMBRE_TIENDA} - Agente WhatsApp ACTIVO"

@app.route("/health")
def health():
    return "✅ Servidor funcionando correctamente"

@app.route("/productos")
def productos():
    return {"productos": PRODUCTOS}

# Iniciar servidor
if __name__ == "__main__":
    print("🚀 AGENTE WHATSAPP INICIADO")
    print("📍 http://localhost:5000")
    print("📱 Webhook: /whatsapp")
    print("🔧 Modo: Producción")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=False)