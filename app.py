# app.py
import streamlit as st
from tutorlogic import TutorVirtual
import time
import os
from config import MATERIAS_DISPONIBLES, NIVELES_EDUCATIVOS, INTERFACE_CONFIG

# Configuración de página
st.set_page_config(
    page_title=INTERFACE_CONFIG['page_title'],
    page_icon=INTERFACE_CONFIG['page_icon'], 
    layout=INTERFACE_CONFIG['layout']
)

# Estilos CSS MEJORADOS - COLORES MÁS OSCUROS Y VISIBLES
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #e2e8f0 0%, #f1f5f9 100%);
    }
    .title-style {
        font-size:32px; font-weight:700; color:#0f172a;
        text-align: center;
        margin-bottom: 10px;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
    }
    .subtitle-style {
        font-size:18px; color:#334155;
        text-align: center;
        margin-bottom: 30px;
        font-weight: 600;
    }
    .card {
        box-shadow: 0 6px 18px rgba(0,0,0,0.15);
        padding: 25px;
        border-radius: 16px;
        background-color: #ffffff;
        border: 2px solid #cbd5e1;
        margin-bottom: 20px;
    }
    .historial-card {
        background-color: #ffffff;
        border: 2px solid #cbd5e1;
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
    }
    
    /* CONTEXTO - COLORES MÁS OSCUROS */
    .contexto-container {
        background: linear-gradient(135deg, #e2e8f0 0%, #cbd5e1 100%);
        border: 3px solid #475569;
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
    }
    .contexto-title {
        font-size: 20px;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 15px;
        border-bottom: 3px solid #1e40af;
        padding-bottom: 8px;
        background: #f8fafc;
        padding: 12px;
        border-radius: 8px;
    }
    .contexto-item {
        background-color: #f8fafc;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
        border-left: 5px solid #1e40af;
        box-shadow: 0 3px 8px rgba(0,0,0,0.12);
        font-size: 15px;
        color: #1e293b;
        line-height: 1.5;
        font-weight: 500;
    }
    
    /* RESPUESTA - COLORES MÁS OSCUROS Y VISIBLES */
    .respuesta-container {
        background: linear-gradient(135deg, #1e40af 0%, #3730a3 100%);
        border: 3px solid #1e3a8a;
        border-radius: 16px;
        padding: 25px;
        margin: 20px 0;
        box-shadow: 0 8px 25px rgba(30, 64, 175, 0.25);
    }
    .respuesta-title {
        font-size: 22px;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 15px;
        display: flex;
        align-items: center;
        gap: 10px;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.2);
    }
    .respuesta-content {
        font-size: 17px;
        color: #f8fafc;
        line-height: 1.7;
        font-weight: 500;
        background: rgba(255, 255, 255, 0.1);
        padding: 20px;
        border-radius: 10px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        backdrop-filter: blur(10px);
    }
    
    .respuesta-error {
        background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
        border: 3px solid #7f1d1d;
        border-radius: 16px;
        padding: 25px;
        margin: 20px 0;
    }
    .respuesta-error .respuesta-content {
        color: #fef2f2;
        background: rgba(254, 242, 242, 0.1);
        border: 1px solid rgba(254, 202, 202, 0.3);
    }
    
    .icon-container {
        text-align: center;
        font-size: 80px;
        margin: 20px 0;
        filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.2));
    }
    
    /* BOTONES MEJORADOS */
    .stButton button {
        background: linear-gradient(135deg, #1e40af 0%, #1e3a8a 100%);
        color: white;
        border: none;
        padding: 12px 24px;
        border-radius: 10px;
        font-weight: 600;
        font-size: 16px;
        box-shadow: 0 4px 12px rgba(30, 64, 175, 0.3);
    }
    .stButton button:hover {
        background: linear-gradient(135deg, #1e3a8a 0%, #1e1b4b 100%);
        box-shadow: 0 6px 15px rgba(30, 64, 175, 0.4);
    }
    
    /* Select boxes y text areas mejorados */
    .stSelectbox, .stTextArea {
        border-radius: 10px !important;
    }
    .stTextArea textarea {
        border: 2px solid #cbd5e1 !important;
        border-radius: 10px !important;
    }
    
    /* COLORES NEGROS PARA TEXTOS ESPECÍFICOS */
    .stSuccess {
        color: #000000 !important;
        font-weight: 600 !important;
    }
    
    /* Labels de selectbox y checkbox en negro */
    .stSelectbox label, .stTextArea label, .stCheckbox label {
        color: #000000 !important;
        font-weight: 600 !important;
        font-size: 16px !important;
    }
    
    /* Placeholder en gris más visible */
    .stTextArea textarea::placeholder {
        color: #64748b !important;
        font-weight: 500 !important;
    }
    
    /* CHECKBOX ESPECÍFICOS EN NEGRO */
    .stCheckbox [data-testid="stMarkdownContainer"] p {
        color: #000000 !important;
        font-weight: 600 !important;
        font-size: 16px !important;
    }
    
    /* TEXTO DE PREGUNTA EN NEGRO EN EL HISTORIAL */
    .historial-pregunta {
        color: #000000 !important;
        font-weight: 600 !important;
        font-size: 16px !important;
    }
    
    /* EXPANDER DEL HISTORIAL SIN FONDO OSCURO */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%) !important;
        border: 2px solid #cbd5e1 !important;
        border-radius: 12px !important;
        color: #000000 !important;
        font-weight: 700 !important;
        font-size: 18px !important;
    }
    .streamlit-expanderHeader:hover {
        background: linear-gradient(135deg, #e2e8f0 0%, #cbd5e1 100%) !important;
    }
    
    /* CONTENIDO DEL EXPANDER CON FONDO CLARO */
    .streamlit-expanderContent {
        background: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 0 0 12px 12px !important;
        padding: 15px !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Header mejorado
col1, col2, col3 = st.columns([2, 1, 2])
with col2:
    st.markdown('<div class="icon-container">🎓</div>', unsafe_allow_html=True)

st.markdown('<div class="title-style">🎓 Tutor Virtual Educativo</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle-style">Asistente educativo con IA • Respuestas claras y precisas</div>', unsafe_allow_html=True)

st.write('---')

# Inicialización del estado de la sesión
if 'tutor' not in st.session_state:
    try:
        with st.spinner(' Cargando modelos de IA... esto puede tardar unos segundos.'):
            st.session_state['tutor'] = TutorVirtual()
            st.success('Modelos cargados correctamente!')
    except Exception as e:
        st.error(f' Error al cargar el modelo: {str(e)}')
        st.info(" Creando archivos de ejemplo... Intenta recargar la página.")
        os.makedirs('data', exist_ok=True)
        st.stop()

if 'historial' not in st.session_state:
    st.session_state['historial'] = []

tutor = st.session_state['tutor']

# Contenedor principal de interacción
with st.container():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    
    colA, colB = st.columns(2)
    with colA:
        materia = st.selectbox(
            'Materia:', 
            options=MATERIAS_DISPONIBLES, 
            index=0,
            help="Selecciona la materia sobre la que quieres consultar"
        )
    with colB:
        nivel = st.selectbox(
            'Nivel educativo:', 
            options=NIVELES_EDUCATIVOS,
            index=1,
            help="Selecciona tu nivel educativo para una respuesta adaptada"
        )
    
    pregunta = st.text_area(
        ' Escribe tu pregunta:', 
        height=120, 
        placeholder='Ejemplo: ¿Qué fue la Revolución Francesa?\nO: ¿Cómo se resuelve una ecuación cuadrática?',
        help="Escribe tu pregunta de manera clara y específica para obtener mejor respuesta"
    )
    
    colC, colD = st.columns(2)
    with colC:
        modo_voz = st.checkbox('Leer respuesta en voz alta', value=False)
    with colD:
        mostrar_contexto = st.checkbox('Mostrar contexto usado', value=True)

    if st.button(' Obtener respuesta', type='primary', use_container_width=True):
        if not pregunta.strip():
            st.warning(' Por favor escribe una pregunta.')
        else:
            with st.spinner(' Buscando en la base de conocimiento...'):
                try:
                    # Actualizar tutor si cambió la materia
                    if tutor.materia != materia:
                        try:
                            tutor = TutorVirtual(materia=materia)
                            st.session_state['tutor'] = tutor
                            st.success(f' Cambiado a materia: {materia}')
                        except Exception as e:
                            st.error(f" Error al cambiar a {materia}: {str(e)}")
                            st.stop()
                    
                    salida = tutor.responder(pregunta, nivel)
                    time.sleep(0.5)

                    # Guardar en historial
                    st.session_state['historial'].append({
                        'pregunta': pregunta,
                        'respuesta': salida['respuesta'],
                        'materia': salida['materia'],
                        'nivel': salida['nivel'],
                        'timestamp': time.time(),
                        'contexto': salida['contexto']
                    })

                    # Mostrar respuesta
                    st.markdown('''
                    <div class="respuesta-container">
                        <div class="respuesta-title"> Respuesta del Tutor</div>
                        <div class="respuesta-content">{}</div>
                    </div>
                    '''.format(salida["respuesta"]), unsafe_allow_html=True)

                    # Mostrar contexto si está activado (SIN NUMERACIÓN)
                    if mostrar_contexto and salida['contexto']:
                        st.markdown('<div class="contexto-container">', unsafe_allow_html=True)
                        st.markdown('<div class="contexto-title"> Contexto Usado para la Respuesta</div>', unsafe_allow_html=True)
                        for c in salida['contexto']:
                            st.markdown(f'<div class="contexto-item">{c}</div>', unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                    elif mostrar_contexto and not salida['contexto']:
                        st.info(' No se encontró contexto específico para esta pregunta.')

                    # Texto a voz
                    if modo_voz:
                        try:
                            from gtts import gTTS
                            import io
                            
                            tts = gTTS(text=salida['respuesta'], lang='es', slow=False)
                            audio_bytes = io.BytesIO()
                            tts.write_to_fp(audio_bytes)
                            audio_bytes.seek(0)
                            
                            st.audio(audio_bytes, format='audio/mp3')
                            st.info("Audio generado. Haz clic en play para escuchar.")
                            
                        except Exception as e:
                            st.error(' No fue posible reproducir audio')

                except Exception as e:
                    st.error(f' Error al procesar la pregunta: {str(e)}')

    st.markdown('</div>', unsafe_allow_html=True)

# Historial de conversación - SIN CONTENEDOR NEGRO
if st.session_state['historial']:
    with st.expander(" Historial de conversación ", expanded=False):
        historial_reciente = st.session_state['historial'][-5:]
        
        for i, chat in enumerate(reversed(historial_reciente)):
            st.markdown(f'<div class="historial-card">', unsafe_allow_html=True)
            
            col1, col2 = st.columns([3, 1])
            with col1:
                # Texto de pregunta en negro
                st.markdown(f'<div class="historial-pregunta"> Pregunta: {chat["pregunta"]}</div>', unsafe_allow_html=True)
            with col2:
                st.caption(f" {chat['materia']} •  {chat['nivel']}")
            
            # Aplicar estilo al historial
            st.markdown(f'''
            <div class="respuesta-container">
                <div class="respuesta-content">{chat["respuesta"]}</div>
            </div>
            ''', unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)

# Información del sistema
with st.sidebar:
    st.markdown("Información del Sistema")
    st.write(f"Materia actual: {tutor.materia}")
    st.write(f"Modelo de embeddings: all-MiniLM-L6-v2")
    st.write(f"Generación: Modo simple (sin GPT)")
    st.write(f"Dispositivo: {'GPU ' if tutor.device != -1 else 'CPU ⚡'}")
    
    st.markdown("---")
    st.markdown("Estadísticas")
    st.write(f"Preguntas en sesión:{len(st.session_state['historial'])}")
    if st.session_state['historial']:
        ultima_pregunta = st.session_state['historial'][-1]
        st.write(f"Última materia:{ultima_pregunta['materia']}")
    
    st.markdown("---")
    if st.button(" Limpiar historial"):
        st.session_state['historial'] = []
        st.rerun()

    # Información de archivos
    st.markdown("---")
    st.markdown(" Archivos de Conocimiento")
    for materia in MATERIAS_DISPONIBLES:
        archivo = f'data/{materia.lower()}.txt'
        if os.path.exists(archivo):
            with open(archivo, 'r', encoding='utf-8') as f:
                lineas = len(f.readlines())
            st.write(f"{materia}: {lineas} líneas")
        else:
            st.write(f" {materia}:  No existe")

# Footer
st.write('---')
st.markdown(
    """
    <div style='text-align: center; color: #334155; font-weight: 500;'>
        <p>Desarrollado por Kiyoshi Antonio Rodríguez Martínez • 🎓 Proyecto Educativo</p>
        <p>💡 <em>Usando modelos de Transformer y Sentence-BERT para educación asistida por IA</em></p>
    </div>
    """,
    unsafe_allow_html=True
)