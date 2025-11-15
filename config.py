# config.py
MODEL_CONFIG = {
    'embedding_model': 'all-MiniLM-L6-v2',
    'generation_model': 'distilgpt2',
    'max_length': 150,
    'temperature': 0.7,
    'top_k_context': 3
}

MATERIAS_DISPONIBLES = [
    'Historia',
    'Matemáticas', 
    'Ciencias',
    'Literatura',
    'Geografía'
]

NIVELES_EDUCATIVOS = [
    'Primaria',
    'Secundaria', 
    'Bachillerato',
    'Universidad'
]

INTERFACE_CONFIG = {
    'page_title': 'Tutor Virtual Educativo',
    'page_icon': '🎓',
    'layout': 'wide'
}
