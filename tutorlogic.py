# tutorlogic.py
from sentence_transformers import SentenceTransformer, util
import torch
import os
import re
import random
import unicodedata

class TutorVirtual:
    def __init__(self, materia='Historia', device=None):
        if device is None:
            self.device = 0 if torch.cuda.is_available() else -1
        else:
            self.device = device

        self.materia = materia
        self._cargar_conocimiento(materia)

    def _normalizar_nombre_archivo(self, nombre):
        """Normaliza el nombre removiendo tildes y convirtiendo a minúsculas"""
        nombre_sin_tildes = ''.join(
            c for c in unicodedata.normalize('NFD', nombre)
            if unicodedata.category(c) != 'Mn'
        )
        return nombre_sin_tildes.lower().replace(' ', '_')

    def _cargar_conocimiento(self, materia):
        """Cargar conocimiento para la materia específica"""
        nombre_normalizado = self._normalizar_nombre_archivo(materia)
        
        posibles_archivos = [
            f'{nombre_normalizado}.txt',
            f'{materia.lower()}.txt',
            f'data/{nombre_normalizado}.txt',
            f'data/{materia.lower()}.txt'
        ]
        
        knowledge_file = None
        for archivo in posibles_archivos:
            if os.path.exists(archivo):
                knowledge_file = archivo
                break
        
        print(f"Buscando archivo para {materia}. Encontrado: {knowledge_file}")
        
        if not knowledge_file:
            archivos_encontrados = []
            if os.path.exists('data'):
                archivos_encontrados = os.listdir('data')
            archivos_encontrados += [f for f in os.listdir('.') if f.endswith('.txt')]
            
            raise FileNotFoundError(
                f"No se encontró el archivo de conocimiento para '{materia}'. "
                f"Buscado en: {posibles_archivos}. "
                f"Archivos disponibles: {archivos_encontrados}"
            )
        
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')

        try:
            with open(knowledge_file, 'r', encoding='utf-8') as f:
                self.sentences = [line.strip() for line in f.readlines() if line.strip()]
            print(f"Cargadas {len(self.sentences)} oraciones de {knowledge_file}")
        except Exception as e:
            print(f"Error al leer archivo {knowledge_file}: {e}")
            raise Exception(f"No se pudo cargar el conocimiento para {materia}: {e}")

        if not self.sentences:
            raise Exception(f"El archivo de {materia} está vacío. Por favor, agrega contenido.")
            
        self.embeddings = self.embedder.encode(self.sentences, convert_to_tensor=True)
        self.has_embeddings = len(self.sentences) > 0
        print(f"Embeddings generados: {self.has_embeddings}")

    def _mejorar_interpretacion_pregunta(self, pregunta):
        """MEJORA CRÍTICA: Expansión avanzada de interpretación de preguntas"""
        
        pregunta_original = pregunta
        pregunta = pregunta.lower().strip()
        
        # 📝 DICCIONARIO MEJORADO DE SINÓNIMOS Y VARIACIONES
        patrones_preguntas = {
            # PATRONES TEMPORALES (MEJORA CRÍTICA)
            'que paso despues': [
                'qué pasó después', 'qué ocurrió después', 'qué sucedió después',
                'consecuencias', 'resultados', 'efectos posteriores', 'desenlace',
                'qué vino después', 'qué aconteció después', 'qué se dio después',
                'posteriormente', 'luego de', 'tras el', 'después del', 'más tarde'
            ],
            'que paso antes': [
                'qué pasó antes', 'qué ocurrió antes', 'antecedentes',
                'causas', 'orígenes', 'qué precedió', 'qué hubo antes'
            ],
            'que paso durante': [
                'qué pasó durante', 'qué ocurrió durante', 'eventos durante',
                'sucesos durante', 'qué aconteció en', 'desarrollo de'
            ],
            
            # PATRONES DE DEFINICIÓN
            'que es': [
                'qué es', 'definir', 'concepto de', 'significado de', 'definición de',
                'qué significa', 'en qué consiste', 'qué representa', 'qué quiere decir'
            ],
            'como funciona': [
                'cómo funciona', 'mecanismo de', 'proceso de', 'funcionamiento de',
                'cómo se realiza', 'cómo opera', 'cómo trabaja', 'modo de funcionar'
            ],
            
            # PATRONES DE CARACTERÍSTICAS
            'caracteristicas': [
                'características', 'atributos', 'propiedades', 'rasgos',
                'cualidades', 'elementos', 'aspectos', 'particularidades'
            ],
            
            # PATRONES DE EJEMPLOS
            'ejemplos': [
                'ejemplo', 'casos', 'instancias', 'muestras',
                'ilustraciones', 'modelos', 'tipos', 'variantes'
            ],
            
            # PATRONES DE CAUSALIDAD (MEJORA CRÍTICA)
            'causas': [
                'causa', 'motivos', 'razones', 'origen', 'por qué',
                'qué provocó', 'qué generó', 'qué originó', 'qué produjo',
                'qué desencadenó', 'por qué ocurrió', 'qué llevó a'
            ],
            
            # PATRONES DE CONSECUENCIAS (MEJORA CRÍTICA)
            'consecuencias': [
                'consecuencia', 'efectos', 'resultados', 'impacto',
                'qué resultó', 'qué se derivó', 'qué ocasionó',
                'repercusiones', 'implicaciones', 'secuelas'
            ],
            
            # PATRONES DE IMPORTANCIA
            'importancia': [
                'importante', 'relevancia', 'trascendencia', 'valor',
                'por qué es importante', 'qué importancia tiene',
                'por qué es relevante', 'significado histórico'
            ],
            
            # PATRONES DE FECHAS Y TIEMPO
            'cuando': [
                'cuándo', 'fecha', 'año', 'periodo', 'época',
                'en qué tiempo', 'en qué fecha', 'en qué año'
            ],
            
            # PATRONES DE LUGAR
            'donde': [
                'dónde', 'lugar', 'ubicación', 'sitio', 'localización',
                'en qué lugar', 'en qué sitio', 'en qué ubicación'
            ],
            
            # PATRONES DE PERSONAJES
            'quien': [
                'quién', 'personaje', 'persona', 'figura', 'protagonista',
                'qué persona', 'qué figura', 'qué individuo'
            ]
        }
        
        # 🔄 REEMPLAZO DE PATRONES MEJORADO
        for patron_principal, variantes in patrones_preguntas.items():
            for variante in variantes:
                if variante in pregunta:
                    # Reemplazar y también mantener el patrón principal como referencia
                    pregunta = pregunta.replace(variante, patron_principal)
                    print(f"🔄 Reemplazado '{variante}' por '{patron_principal}'")
        
        # 🎯 EXPANSIÓN PARA PREGUNTAS TEMPORALES (MEJORA CRÍTICA)
        expansion_temporal = ""
        if "despues" in pregunta or "posterior" in pregunta:
            expansion_temporal = " consecuencias resultados efectos posteriores"
        elif "antes" in pregunta or "antecedente" in pregunta:
            expansion_temporal = " causas orígenes motivos razones"
        elif "durante" in pregunta:
            expansion_temporal = " eventos sucesos desarrollo hechos"
            
        pregunta += expansion_temporal
        
        print(f"🎯 Pregunta mejorada: '{pregunta_original}' → '{pregunta}'")
        return pregunta

    def _expandir_terminos_busqueda(self, pregunta):
        """EXPANSIÓN MEJORADA de términos de búsqueda"""
        
        diccionario_expansion = {
            # TÉRMINOS HISTÓRICOS
            'revolucion': ['revolución', 'cambio', 'transformación', 'levantamiento', 'rebelión', 'insurrección'],
            'guerra': ['conflicto', 'batalla', 'combate', 'enfrentamiento', 'contienda', 'beligerancia'],
            'reforma': ['cambio', 'modificación', 'transformación', 'renovación', 'mejora'],
            'independencia': ['autonomía', 'soberanía', 'emancipación', 'liberación'],
            
            # TÉRMINOS TEMPORALES (MEJORA CRÍTICA)
            'despues': ['posterior', 'luego', 'tras', 'seguidamente', 'consecuentemente'],
            'antes': ['previo', 'anterior', 'precedente', 'antelación'],
            'durante': ['mientras', 'en el transcurso', 'en el periodo', 'al tiempo'],
            
            # TÉRMINOS MATEMÁTICOS
            'matematica': ['cálculo', 'operación', 'ecuación', 'número', 'álgebra', 'aritmética'],
            'ecuacion': ['igualdad', 'fórmula', 'expresión', 'operación'],
            
            # TÉRMINOS CIENTÍFICOS
            'ciencia': ['experimento', 'investigación', 'método científico', 'descubrimiento', 'estudio'],
            'experimento': ['prueba', 'ensayo', 'test', 'demostración'],
            
            # TÉRMINOS LITERARIOS
            'literatura': ['libro', 'autor', 'obra', 'escritura', 'novela', 'poesía', 'escritor'],
            'poesia': ['poema', 'verso', 'rima', 'lírica'],
            
            # TÉRMINOS GEOGRÁFICOS
            'geografia': ['mapa', 'territorio', 'país', 'continente', 'relieve', 'clima', 'paisaje'],
            'mapa': ['cartografía', 'plano', 'representación', 'cartograma'],
            
            # TÉRMINOS GENERALES
            'personaje': ['persona', 'figura', 'individuo', 'protagonista', 'actor'],
            'fecha': ['año', 'periodo', 'época', 'tiempo', 'cronología', 'momento'],
            'lugar': ['sitio', 'ubicación', 'localización', 'región', 'área', 'zona'],
            'importante': ['relevante', 'trascendental', 'significativo', 'crucial']
        }
        
        palabras = pregunta.split()
        palabras_expandidas = []
        
        for palabra in palabras:
            palabra_limpia = palabra.lower().strip('.,?!')
            if len(palabra_limpia) > 2:  # Más inclusivo
                if palabra_limpia in diccionario_expansion:
                    palabras_expandidas.extend(diccionario_expansion[palabra_limpia])
                    print(f"📚 Expandido '{palabra_limpia}' → {diccionario_expansion[palabra_limpia][:3]}")
                else:
                    palabras_expandidas.append(palabra_limpia)
        
        # Eliminar duplicados manteniendo orden
        palabras_unicas = []
        for palabra in palabras_expandidas:
            if palabra not in palabras_unicas:
                palabras_unicas.append(palabra)
        
        resultado = ' '.join(palabras_unicas)
        print(f"🔍 Términos expandidos: {resultado}")
        return resultado

    def _buscar_contexto_por_patrones(self, pregunta, contexto_semantico):
        """BÚSQUEDA HÍBRIDA: Semántica + Patrones específicos"""
        
        palabras_clave = pregunta.lower().split()
        contexto_combinado = contexto_semantico.copy()
        
        # 🎯 PATRONES ESPECÍFICOS PARA MEJORAR PRECISIÓN
        patrones_especiales = {
            'despues': ['después', 'posterior', 'luego', 'consecuencia', 'resultado', 'efecto'],
            'antes': ['antes', 'previo', 'anterior', 'causa', 'origen', 'motivo'],
            'consecuencia': ['consecuencia', 'resultado', 'efecto', 'impacto', 'repercusión'],
            'causa': ['causa', 'origen', 'motivo', 'razón', 'porque', 'debido a']
        }
        
        # Buscar en todas las oraciones por patrones específicos
        for oracion in self.sentences:
            oracion_lower = oracion.lower()
            
            # Verificar si la oración contiene patrones relevantes
            for patron, palabras_patron in patrones_especiales.items():
                if any(palabra in palabras_clave for palabra in [patron] + palabras_patron):
                    if any(palabra_patron in oracion_lower for palabra_patron in palabras_patron):
                        if oracion not in contexto_combinado:
                            contexto_combinado.append(oracion)
                            print(f"🎯 Agregado por patrón '{patron}': {oracion[:50]}...")
        
        return contexto_combinado[:8]  # Máximo 8 oraciones

    def buscar_contexto(self, pregunta, top_k=6):
        """BÚSQUEDA MEJORADA con múltiples estrategias"""
        
        # Paso 1: Mejorar interpretación de la pregunta
        pregunta_mejorada = self._mejorar_interpretacion_pregunta(pregunta)
        
        # Paso 2: Expandir términos de búsqueda
        pregunta_expandida = self._expandir_terminos_busqueda(pregunta_mejorada)
        
        print(f"🔍 Búsqueda mejorada:")
        print(f"   Original: {pregunta}")
        print(f"   Mejorada: {pregunta_mejorada}")
        print(f"   Expandida: {pregunta_expandida}")
        
        if not self.has_embeddings or self.embeddings is None:
            print("⚠️ No hay embeddings disponibles")
            return []
        
        # ESTRATEGIA 1: Búsqueda semántica con pregunta original
        pregunta_emb = self.embedder.encode(pregunta, convert_to_tensor=True)
        cos_scores_original = util.cos_sim(pregunta_emb, self.embeddings)[0]
        
        # ESTRATEGIA 2: Búsqueda semántica con pregunta expandida
        pregunta_exp_emb = self.embedder.encode(pregunta_expandida, convert_to_tensor=True)
        cos_scores_expandida = util.cos_sim(pregunta_exp_emb, self.embeddings)[0]
        
        # ESTRATEGIA 3: Búsqueda con pregunta mejorada
        pregunta_mej_emb = self.embedder.encode(pregunta_mejorada, convert_to_tensor=True)
        cos_scores_mejorada = util.cos_sim(pregunta_mej_emb, self.embeddings)[0]
        
        # COMBINACIÓN INTELIGENTE de las tres estrategias
        cos_scores = (cos_scores_original + cos_scores_expandida + cos_scores_mejorada) / 3
        
        # Obtener mejores resultados
        top_results = torch.topk(cos_scores, k=min(top_k * 2, len(self.sentences)))  # Más resultados para filtrar
        
        # Filtrar por umbral de similitud adaptativo
        umbral_similitud = 0.2  # Más bajo para capturar más contexto
        indices_semanticos = [i for i, score in zip(top_results.indices, top_results.values) 
                           if score > umbral_similitud]
        
        contexto_semantico = [self.sentences[i] for i in indices_semanticos]
        
        # ESTRATEGIA 4: Búsqueda por patrones específicos
        contexto_final = self._buscar_contexto_por_patrones(pregunta_mejorada, contexto_semantico)
        
        print(f"✅ Contexto encontrado: {len(contexto_final)} elementos")
        return contexto_final

    def generar_respuesta_mejorada(self, pregunta, contexto, nivel='Secundaria'):
        """Generación de respuesta MEJORADA con análisis contextual"""
        
        if not contexto:
            print("❌ No se encontró contexto para la pregunta")
            return self._respuesta_sin_contexto(pregunta, nivel)
        
        # 🎯 ANÁLISIS MEJORADO DEL CONTEXTO
        oraciones_procesadas = []
        for c in contexto:
            # Dividir en oraciones más pequeñas preservando significado
            oraciones = re.split(r'[.!?]', c)
            for oracion in oraciones:
                oracion_limpia = oracion.strip()
                if len(oracion_limpia) > 8:  # Más inclusivo
                    oraciones_procesadas.append(oracion_limpia)
        
        oraciones_unicas = list(set(oraciones_procesadas))
        
        print(f"📝 Oraciones únicas después de procesar: {len(oraciones_unicas)}")
        
        if not oraciones_unicas:
            return self._respuesta_sin_contexto(pregunta, nivel)

        # 🎯 FILTRADO MEJORADO por relevancia
        oraciones_relevantes = self._filtrar_oraciones_relevantes(pregunta, oraciones_unicas)
        
        print(f"🎯 Oraciones relevantes filtradas: {len(oraciones_relevantes)}")
        
        # 🎯 CONSTRUCCIÓN MEJORADA de respuesta
        return self._construir_respuesta_educativa(pregunta, oraciones_relevantes, nivel)

    def _filtrar_oraciones_relevantes(self, pregunta, oraciones):
        """FILTRADO MEJORADO por relevancia semántica"""
        palabras_clave = [p.lower() for p in pregunta.split() if len(p) > 2]  # Más inclusivo
        
        # Si no hay palabras clave suficientemente largas, usar todas
        if not palabras_clave:
            palabras_clave = [p.lower() for p in pregunta.split()]
        
        oraciones_puntaje = []
        for oracion in oraciones:
            puntaje = 0
            oracion_lower = oracion.lower()
            
            # PUNTUACIÓN POR COINCIDENCIAS EXACTAS
            for palabra in palabras_clave:
                if palabra in oracion_lower:
                    puntaje += 3  # Mayor peso por coincidencias exactas
            
            # PUNTUACIÓN POR COINCIDENCIAS PARCIALES
            for palabra in palabras_clave:
                for palabra_oracion in oracion_lower.split():
                    if palabra in palabra_oracion or palabra_oracion in palabra:
                        puntaje += 1
            
            # BONUS POR ORACIONES MÁS LARGAS (generalmente más informativas)
            if len(oracion) > 50:
                puntaje += 1
                
            # BONUS POR TÉRMINOS TEMPORALES (MEJORA CRÍTICA)
            terminos_temporales = ['después', 'posterior', 'luego', 'consecuencia', 'resultado', 
                                 'antes', 'previo', 'causa', 'origen', 'durante', 'mientras']
            if any(termino in oracion_lower for termino in terminos_temporales):
                puntaje += 2
            
            if puntaje > 0:
                oraciones_puntaje.append((puntaje, oracion))
        
        # Ordenar por relevancia y tomar las mejores
        oraciones_puntaje.sort(reverse=True)
        return [o[1] for o in oraciones_puntaje[:5]]  # Hasta 5 oraciones

    def _construir_respuesta_educativa(self, pregunta, oraciones_relevantes, nivel):
        """Construcción MEJORADA de respuesta educativa"""
        
        if not oraciones_relevantes:
            return self._respuesta_sin_contexto(pregunta, nivel)
        
        # 🎯 INTRODUCCIONES MEJORADAS por tipo de pregunta
        pregunta_lower = pregunta.lower()
        
        if any(termino in pregunta_lower for termino in ['despues', 'posterior', 'luego']):
            introducciones = {
                'Primaria': ["Después de eso, lo que pasó fue:", "Luego ocurrió que:", "Lo que vino después fue:"],
                'Secundaria': ["Los eventos posteriores fueron:", "Las consecuencias fueron:", "Después se desarrolló:"],
                'Bachillerato': ["El desenlace posterior incluyó:", "Los resultados consiguientes fueron:", "Posteriormente se dio:"],
                'Universidad': ["Los acontecimientos subsiguientes comprendieron:", "El desarrollo posterior incluyó:", "Las consecuencias históricas fueron:"]
            }
        elif any(termino in pregunta_lower for termino in ['antes', 'previo', 'origen']):
            introducciones = {
                'Primaria': ["Antes de eso, lo que pasó fue:", "Lo que ocurrió antes fue:", "Los antecedentes fueron:"],
                'Secundaria': ["Los eventos previos incluyeron:", "Las causas anteriores fueron:", "Previamente había:"],
                'Bachillerato': ["Los antecedentes históricos fueron:", "El contexto previo incluía:", "Con anterioridad se había:"],
                'Universidad': ["Los precedentes históricos comprendían:", "El marco antecedente incluía:", "Previamente se habían dado:"]
            }
        else:
            introducciones = {
                'Primaria': ["¡Claro que sí! Te explico:", "Mira, esto es lo que sé:", "Aquí tienes la información:"],
                'Secundaria': ["Según la información disponible:", "La respuesta a tu pregunta es:", "Encontré esto:"],
                'Bachillerato': ["El análisis indica que:", "La información señala:", "Los datos demuestran que:"],
                'Universidad': ["La evidencia consultada muestra:", "Las fuentes indican:", "La investigación revela que:"]
            }
        
        intro = random.choice(introducciones.get(nivel, introducciones['Secundaria']))
        
        # 🎯 CONSTRUCCIÓN MEJORADA del cuerpo
        if len(oraciones_relevantes) == 1:
            cuerpo = oraciones_relevantes[0]
        else:
            cuerpo = oraciones_relevantes[0]
            
            if len(oraciones_relevantes) > 1:
                conectores = ["Además,", "Por otro lado,", "También,", "Complementariamente,", "Asimismo,"]
                cuerpo += f" {random.choice(conectores)} {oraciones_relevantes[1].lower()}"
            
            if len(oraciones_relevantes) > 2:
                cuerpo += f" {oraciones_relevantes[2].lower()}"
        
        # 🎯 MEJORA DE LECTURA según nivel educativo
        if nivel == 'Primaria':
            cuerpo = cuerpo.replace('sin embargo', 'pero')
            cuerpo = cuerpo.replace('no obstante', 'aunque')
            cuerpo = cuerpo.replace('consecuentemente', 'por eso')
            cuerpo = cuerpo.replace('posteriormente', 'después')
            # Acortar oraciones muy largas
            if len(cuerpo) > 150:
                cuerpo = cuerpo[:147] + "..."
                
        # Asegurar formato correcto
        if not cuerpo.endswith('.'):
            cuerpo += '.'
            
        respuesta_final = f"{intro} {cuerpo}"
        
        # Asegurar que la respuesta no sea demasiado larga
        if len(respuesta_final) > 500:
            respuesta_final = respuesta_final[:497] + "..."
            
        return respuesta_final

    def _respuesta_sin_contexto(self, pregunta, nivel):
        """Respuestas MEJORADAS cuando no hay contexto"""
        respuestas_base = {
            'Primaria': f"¡Hola! Sobre {self.materia.lower()}, no tengo información específica sobre '{pregunta}'. ¿Podrías preguntarme de otra manera o sobre otro tema relacionado?",
            'Secundaria': f"No encontré información detallada sobre '{pregunta}' en mis recursos de {self.materia.lower()}. Te sugiero reformular la pregunta usando palabras como 'consecuencias', 'causas' o 'eventos'.",
            'Bachillerato': f"Mi base de conocimiento actual de {self.materia.lower()} no contiene información específica sobre '{pregunta}'. Considera reformular tu consulta o consultar fuentes académicas especializadas.",
            'Universidad': f"La consulta '{pregunta}' no encuentra correspondencia directa en mi base de datos de {self.materia.lower()}. Recomiendo revisar literatura especializada o reformular la pregunta usando terminología académica específica."
        }
        return respuestas_base.get(nivel, respuestas_base['Secundaria'])

    def responder(self, pregunta, nivel='Secundaria'):
        try:
            print(f"🤖 Procesando pregunta: '{pregunta}' para materia: {self.materia}")
            context_list = self.buscar_contexto(pregunta, top_k=6)
            
            respuesta = self.generar_respuesta_mejorada(pregunta, context_list, nivel)
            
            return {
                'pregunta': pregunta,
                'contexto': context_list,
                'respuesta': respuesta,
                'materia': self.materia,
                'nivel': nivel
            }
        except Exception as e:
            print(f"❌ Error en responder: {e}")
            return {
                'pregunta': pregunta,
                'contexto': [],
                'respuesta': f"Lo siento, hubo un error al procesar tu pregunta: {str(e)}. Por favor, intenta reformularla o pregunta de otra manera.",
                'materia': self.materia,
                'nivel': nivel
            }


if __name__ == '__main__':
    tutor = TutorVirtual()
    while True:
        q = input('Pregunta: ')
        if not q:
            break
        out = tutor.responder(q)
        print('\nContexto usado:')
        for c in out['contexto']:
            print('- ', c)
        print('\nRespuesta:')
        print(out['respuesta'])