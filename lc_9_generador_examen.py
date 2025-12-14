import os
import json
from dotenv import load_dotenv

# Librerías de LangChain y Google (Las mismas que ya tienes)
from langchain_community.document_loaders import PyPDFLoader
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")

def motor_generar_examen(ruta_pdf):
    """
    Motor 9: Recibe un PDF y devuelve 5 preguntas en formato JSON.
    """
    print(f"--- Motor Iniciado: Leyendo {ruta_pdf} ---")
    
    if not os.path.exists(ruta_pdf):
        return {"error": "Archivo no encontrado"}

    try:
        # 1. Cargar PDF
        loader = PyPDFLoader(ruta_pdf)
        docs = loader.load()
        # Unimos el texto (limitado a 20,000 caracteres para no saturar)
        texto_completo = "".join([p.page_content for p in docs])[:20000]

        # 2. Configurar el Modelo (Gemini Flash es rápido)
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.3)

        # 3. Prompt estricto para JSON
        # Le pedimos que actúe como una API que solo devuelve datos estructurados
        template = """
        Eres un generador de exámenes técnicos.
        Basado en el siguiente texto, genera 5 preguntas de opción múltiple.

        REGLAS OBLIGATORIAS:
        1. La salida debe ser UNICAMENTE un JSON válido.
        2. No saludes, no expliques, solo entrega el JSON.
        3. El formato debe ser una lista de objetos:
        [
            {{
                "pregunta": "¿Pregunta 1?",
                "opciones": ["Opción A", "Opción B", "Opción C"],
                "correcta": "Opción A"
            }},
            ...
        ]

        TEXTO:
        {context}
        """
        
        prompt = ChatPromptTemplate.from_template(template)
        chain = prompt | llm | JsonOutputParser()

        print("--- Enviando a Gemini... ---")
        resultado = chain.invoke({"context": texto_completo})
        print("--- Examen Generado con Éxito ---")
        
        return resultado

    except Exception as e:
        print(f"Error en el motor: {e}")
        return []

# --- BLOQUE DE PRUEBA (Para ejecutar en terminal negra) ---
if __name__ == "__main__":
    # Prueba rápida sin interfaz
    # Asegúrate de tener un PDF en 'documentos/fuente.pdf'
    resp = motor_generar_examen("documentos/fuente.pdf")
    print(json.dumps(resp, indent=2, ensure_ascii=False))