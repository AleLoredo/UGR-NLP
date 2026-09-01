El documento para entrega se encuentra en el siguiente enlace:

https://docs.google.com/document/d/1VxLmZ437WuySzZz2KaMnGx0Wadva5vFSxpwjqO1LFEM/edit?tab=t.0

===============
Primera parte del informe:

# Relevamiento de modelos de Reconocimiento Automático del Habla (ASR)

## 1. Introducción: paradigmas arquitectónicos actuales

El ecosistema de ASR de pesos abiertos se organiza hoy en tres grandes familias arquitectónicas, y el resto del informe compara modelos de cada una:

1. **Transformers end-to-end (encoder-decoder), entrenados con supervisión débil a gran escala.** Whisper es el representante de referencia: un único modelo aprende acústica, idioma y puntuación de forma conjunta a partir de cientos de miles de horas de audio-texto emparejado (sin necesidad de alineación fonética previa). Su costo es la latencia: la arquitectura seq2seq con atención cruzada es computacionalmente más pesada que las alternativas basadas en CTC/transducer.
2. **Modelos fundacionales auto-supervisados (SSL) + decodificación CTC.** wav2vec 2.0 pre-entrena un encoder acústico sobre audio sin transcribir y luego lo ajusta (fine-tuning) con relativamente poca data etiquetada mediante una cabeza CTC. Es liviano y accesible para adaptar a dominios de bajo recurso, pero al ser CTC "crudo" no modela puntuación ni mayúsculas de forma nativa, y su calidad como transcriptor de propósito general quedó por detrás de los enfoques seq2seq y transducer en los benchmarks recientes.
3. **FastConformer con decoder transducer o de atención (familia NeMo: Canary).** Reemplazan el encoder Transformer denso de Whisper por un FastConformer (convolución + atención, con submuestreo temporal agresivo) que reduce drásticamente el costo de inferencia. Canary usa un decoder Transformer con control explícito de tarea vía tokens de prompt (idioma origen/destino, ASR vs. traducción, puntuación).

A estos se suma un cuarto eje, ortogonal al anterior porque resuelve una tarea distinta (no "qué se dijo" sino "quién habló"):

4. **Diarización de hablantes**, que puede resolverse como *pipeline modular* (VAD → embeddings de hablante → clustering, como en pyannote) o como *end-to-end neural diarization (EEND)*, donde un único Transformer predice directamente la secuencia de hablantes activos sin pasos de clustering separados (como en Sortformer).

WhisperX no constituye una arquitectura nueva: es un **pipeline de orquestación** que combina un modelo de la familia (1) para transcribir, un modelo de la familia (2) para alinear a nivel de palabra, y un modelo de la familia (4) para diarizar — ver ficha corregida en la sección 3.2.

---

## 2. Tabla comparativa de modelos/pipelines evaluados

> **Corrección:** la fila de Canary fue actualizada. El dato de "4 idiomas (EN, ES, DE, FR)" corresponde a la generación anterior, **canary-1b / canary-1b-flash**, no a **canary-1b-v2** (el checkpoint que da nombre a la fila). Canary-1b-v2 amplió la cobertura a 25 idiomas europeos. 

| Modelo / Pipeline | Tarea Primaria | Paradigma / Arquitectura Dominante | Arquitectura Base / Componentes Clave | Características Destacadas |
|---|---|---|---|---|
| **Whisper large-v3** | ASR Multilingüe + Traducción (S2TT) | Transformers E2E (Encoder-Decoder) | Transformer Encoder-Decoder (128 canales de mel-spectrogram, ~1.55B parámetros) | Alto soporte de idiomas (99), robustez frente al ruido y puntuación integrada; genera marcas de tiempo a nivel de segmento (30 s), no de palabra. |
| **WhisperX** (faster-whisper + pyannote VAD + wav2vec2) | ASR + Alineación Forzada + Diarización | Pipeline Modular / Híbrido (E2E ASR + SSL Acústico + Diarización Neuronal) | Pipeline integrado: reimplementación CTranslate2 de Whisper ("faster-whisper") + VAD (pyannote/Silero) para segmentación previa + alineación fonética CTC (wav2vec2) + diarización (pyannote) | Marcas de tiempo precisas a nivel de palabra, reducción de alucinaciones en silencios (por el pre-segmentado VAD) e inferencia por lotes (batching) mucho más rápida que Whisper nativo. |
| **Canary (NeMo) nvidia/canary-1b-v2** | ASR Multilingüe (25 idiomas) + Traducción de voz bidireccional inglés↔24 idiomas | Transformers E2E / Conformers | FastConformer Encoder + Transformer Decoder (~978M parámetros) | Supera a Whisper-large-v3 en WER promedio del Open ASR Leaderboard con inferencia notablemente más rápida; control explícito de idioma, tarea, puntuación y capitalización mediante tokens de prompt. |
| **pyannote speaker-diarization-community-1** | Diarización de Hablantes | Diarización Modular Basada en Embeddings / Clustering | Detección de actividad vocal (VAD) + Modelado de solapamiento + Embeddings neuronales de voz + Clustering | Pipeline especializado exclusivamente en responder "¿quién habló cuándo?"; gestiona solapamiento de voces (overlapped speech). |
| **Sortformer (NeMo) diar_sortformer_4spk-v1** | Diarización de Hablantes End-to-End (EEND) | Diarización Neuronal End-to-End (EEND / Transformers) | Transformer multi-escala EEND con ordenamiento de hablantes (hasta 4 hablantes) | Diarización directa sin pasos separados de clustering o embeddings; optimizado para inferencia en tiempo real y streaming. |
| **wav2vec2** jonatasgrosman/wav2vec2-large-xlsr-53-spanish | ASR Monolingüe (Español) | Modelos Fundacionales Auto-supervisados (SSL) + Decodificación CTC | Encoder acústico auto-supervisado (XLSR-53, ~315M parámetros) + Cabezal de decodificación CTC | Modelo acústico especializado en español (fine-tuned en Common Voice); muy eficiente para alineación temporal a nivel de fonema/carácter e inferencia acústica directa. |

*Nota sobre las cifras de RTFx (velocidad relativa de inferencia): varían fuertemente según el subconjunto de audio, el tamaño de lote (batch size) y el hardware, por lo que no se citan valores puntuales en la tabla. El reporte técnico de NVIDIA (Canary-1B-v2) reporta que Canary-1B-v2 corre aproximadamente 7–10× más rápido que los demás modelos evaluados en su comparación (RTFx ≈ 749 en su configuración). 

---

## 3. Ficha de cada modelo

### 3.1 OpenAI Whisper (pesos abiertos)

| Ítem | Detalle |
|---|---|
| Tipo | Modelo encoder-decoder Transformer, entrenamiento débilmente supervisado |
| Licencia | MIT (pesos y código) |
| Idiomas | 99 |
| Tamaños | tiny, base, small, medium, large-v3, large-v3-turbo |
| Ejecución | Local (Python/PyTorch) o vía API de OpenAI |
| Costo | Local: gratis. API: US$ 0,006/min (whisper-1) |

**Características.** Es la referencia de facto desde 2022. large-v3 sigue siendo el checkpoint abierto multilingüe más usado; large-v3-turbo es una destilación (decoder podado a 4 capas, ~809M parámetros) que reduce fuertemente el tiempo de inferencia con una pérdida de calidad acotada. Al momento de este relevamiento no hay un sucesor abierto anunciado por OpenAI.

**Ventajas.** Robustez notable a ruido y acentos; puntuación y mayúsculas automáticas de buena calidad; ecosistema enorme (tutoriales, wrappers, integraciones); gratuito y auditable; funciona sin conexión.

**Desventajas.**
- **Alucinaciones.** En silencios, música o audio de baja calidad puede inventar texto plausible pero inexistente (típicamente frases de subtítulos, del estilo de créditos de video). Es su falla más característica y conviene documentarla explícitamente en el informe.
- Sin diarización nativa (requiere pyannote o WhisperX).
- Sin streaming real: procesa en ventanas de 30 s.
- large-v3 necesita ~10 GB de VRAM en fp16; en CPU es lento.

**Compatibilidad.** Python 3.8+, PyTorch, ffmpeg. Cualquier formato que lea ffmpeg. Linux/macOS/Windows. Vía API: límite de 25 MB por archivo.

**Precisión (español, Open ASR Leaderboard):** las cifras varían según el subconjunto evaluado; usar como referencia relativa frente a Canary, no como valor absoluto único.

Whisper está disponible en su repositorio oficial en seis versiones. Cuatro de ellas son versiones solo para idioma inglés, que ofrecen diferentes niveles de velocidad y precisión. A continuación se muestran los nombres de los modelos disponibles, sus requisitos de memoria aproximados y su velocidad de inferencia en relación con el modelo de mayor tamaño:

| Tamaño | Parámetros | Modelo solo Inglés | Modelo Multilingual | VRAM Requerida | Velocidad relativa |
|---|---|---|---|---|---|
| tiny | 39 M | tiny.en | tiny | ~1 GB | ~10x |
| base | 74 M | base.en | base | ~1 GB | ~7x |
| small | 244 M | small.en | small | ~2 GB | ~4x |
| medium | 769 M | medium.en | medium | ~5 GB | ~2x |
| large | 1550 M | N/A | large | ~10 GB | 1x |
| turbo | 809 M | N/A | turbo | ~6 GB | ~8x |

Los modelos `.en` para aplicaciones sólo en inglés tienden a tener un mejor rendimiento, especialmente para tiny.en y base.en.

---

### 3.2 WhisperX *(sección completada)*

**Qué es.** A diferencia de lo que sugiere una lectura superficial, WhisperX **no es "el mismo modelo que Whisper con otro motor de inferencia"** — esa idea es la que se corrige en esta versión del informe. WhisperX es un **pipeline de tres etapas** construido alrededor de Whisper, y cada etapa aporta algo que Whisper por sí solo no tiene:

1. **VAD (Voice Activity Detection)** pre-segmenta el audio en regiones con voz antes de transcribir, en vez de dejar que Whisper procese ventanas fijas de 30 s. Esto es lo que reduce alucinaciones en silencios, no un simple cambio de motor.
2. **Transcripción** vía *faster-whisper* (reimplementación de Whisper sobre CTranslate2), lo que habilita inferencia por lotes (batching) y cuantización, entregando velocidades varias veces mayores que la implementación original de OpenAI con los mismos pesos.
3. **Alineación forzada a nivel de palabra** con un modelo wav2vec2/CTC específico del idioma, que corrige el hecho de que los timestamps nativos de Whisper son a nivel de segmento y pueden desviarse varios segundos. Opcionalmente, **diarización** vía pyannote asigna un hablante a cada palabra.

Es decir: WhisperX cambia tanto la **velocidad** (batching + VAD) como la **calidad de los timestamps** (alineación fonética) — no solo el motor de inferencia.

**Ventajas:**
- Timestamps a nivel de palabra con precisión de fracciones de segundo, útil para subtitulado y para atribuir turnos de habla.
- Reducción medible de alucinaciones y repeticiones gracias al pre-filtrado VAD.
- Mucho más rápido que Whisper nativo en GPU gracias al batching (el paper reporta transcripción muy por encima de tiempo real con large-v2).
- Diarización integrada en el mismo flujo, sin tener que orquestar pyannote por separado.

**Desventajas:**
- Cadena de dependencias más frágil: requiere faster-whisper/CTranslate2, pyannote.audio y modelos de alineación por idioma sincronizados en versión; incompatibilidades entre estas piezas son un problema reportado con frecuencia.
- Los modelos de alineación fonética (wav2vec2 CTC) no existen para todos los idiomas; en idiomas sin modelo de alineación se pierde la ganancia de precisión a nivel de palabra.
- La diarización depende de pyannote y hereda sus límites (habla solapada, estimación del número de hablantes) y requiere aceptar los términos de uso y generar un token de Hugging Face para descargar esos modelos.
- Mayor huella de memoria/complejidad de instalación que usar Whisper solo.

**Compatibilidad:** Python, PyTorch, CTranslate2/faster-whisper, pyannote.audio (requiere token de Hugging Face y aceptar las licencias de los modelos de diarización/VAD), modelos wav2vec2 de alineación por idioma. Igual que Whisper, cualquier formato leído por ffmpeg. GPU recomendada para aprovechar el batching; en CPU pierde gran parte de su ventaja de velocidad.

---

### 3.3 wav2vec 2.0 (Meta)

**Características.** Enfoque self-supervised: preentrenamiento sobre audio sin etiquetar y luego fine-tuning con poca data etiquetada. Existen checkpoints fine-tuneados en español por la comunidad (por ejemplo, sobre Common Voice).

**Ventajas.** Valor pedagógico alto: representa un paradigma arquitectónico distinto (SSL + CTC) frente a los seq2seq como Whisper. Fine-tuning accesible con datasets chicos, lo que lo hace la mejor opción si el grupo quisiera adaptarlo a español rioplatense. Modelos livianos.

**Desventajas.** Salida sin puntuación ni mayúsculas por defecto (CTC crudo) — esto castiga el WER si no se normaliza, y es un ejemplo perfecto para justificar la normalización del punto 2.1. Sensible al desajuste de dominio. En los benchmarks recientes, los sistemas basados puramente en SSL+CTC quedan por detrás de los enfoques seq2seq y transducer como transcriptores de propósito general, aunque siguen siendo la base de muchos sistemas para lenguas de bajos recursos.

**Compatibilidad.** `transformers` de HuggingFace, PyTorch. Requiere audio a 16 kHz mono.

---

### 3.4 NVIDIA NeMo — Canary-1B-v2 

| Ítem | Detalle |
|---|---|
| Tipo | FastConformer Encoder. Canary usa decoder tipo atención (Transformer)|
| Licencia | CC-BY-4.0 (uso comercial permitido) |
| Idiomas | **25 idiomas europeos en ambos modelos** (Canary-1B-v2), entrenados sobre el mismo dataset Granary. *Corrección: la generación anterior, canary-1b/canary-1b-flash, soportaba solo 4 idiomas (EN, ES, DE, FR); ese dato no aplica a canary-1b-v2, que es el checkpoint efectivamente evaluado en este informe.* |
| Ejecución | Local, framework NeMo, GPU NVIDIA |

**Características.** Canary-1B-v2 supera a Whisper-large-v3 en el promedio del Open ASR Leaderboard con una eficiencia de inferencia muy superior, y además traduce voz de forma bidireccional entre inglés y los otros 24 idiomas soportados.

**Ventajas.** Velocidad muy superior a Whisper: el reporte técnico de NVIDIA mide a Canary-1B-v2 corriendo aproximadamente entre 7× y 10× más rápido que los demás modelos de la comparación. Licencia permisiva (CC-BY-4.0). Canary soporta traducción de voz además de transcripción.

**Desventajas.** Instalación de NeMo notoriamente más pesada que `pip install openai-whisper` (dependencias de CUDA, versiones de PyTorch acopladas). Prácticamente requiere GPU NVIDIA. Comunidad y documentación menores que Whisper. Al ampliar la cobertura multilingüe de 4 a 25 idiomas, ambos modelos de la nueva generación muestran algo menos de precisión en inglés frente a sus versiones anteriores especializadas.

**Precisión (español):** en los benchmarks públicos del reporte técnico de NVIDIA, Canary-1B-v2 supern a Whisper-large-v3 en el promedio multilingüe general.
---

===========



Open ASR Leaderboard: Towards Reproducible and ...
https://huggingface.co/spaces/hf-audio/open_asr_leaderboard