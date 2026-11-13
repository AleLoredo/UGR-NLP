Mi nombre es Alejandro Loredo y junto a Ezequiel Frega y Javier mariosa integramos el Equipo Verbateam que hoy presenta el trabajo de investigación titulado " El Lunfardo, el Tango y el Paso del Tiempo". 

El tango se constituyó históricamente como un género poético-musical profundamente entrelazado con el lunfardo. Un dialecto y jerga nacida a fines del siglo XIX en el contexto marginal, carcelario e inmigratorio de Buenos Aires y Montevideo. 
Con el transcurso de las décadas y la progresiva modernización urbana, si bien el tango sigue siendo un valuarte cultural muy presente en la actualidad surge la interrogante sobre la realidad del lunfardo en el tango de hoy.

Nuestra hipotesis de investigación es que el vocabulario lunfardo en las letras del tango argentino ha experimentado modificaciones sustanciales entre su período de esplendor historico entre los años 1920 a 1940 y el período moderno de 1990 a la actualidad.

En cuanto al alcance epistemologico de este trabajo es importante destacar quese plantea como un **contraste  entre dos momentos históricos independientes** separados por medio siglo y no como un seguimiento continuo de causalidad evolutiva.

Para llevar a cabo este estudio fue necesario consolidar dos corpus principales de datos.
- El primero es un diccionario de referencia de expresiones lunfardas.
Para ello recurrimos a la obra máxima en el tema titulada "Lexicon de 12.500 voces y locuciones lunfardas" autoreada por el Comisario General (R) Adolfo Enrique Rodríguez editada originalmente por la Editorial Policial en 1989. La obra esta disponible para su consulta en un portal de la facultad de filosofia de la Universidad de Buenos Aires que descargamos gracias a la API que ofrecen a tal fin.

- El segundo corpus es el de letras de tango. 
Este a su vez lo dividmos en dos partes. Una parte que corresponde al período historico de esplendor y otra con letras pertenecen al período moderno. 

Para la construcción del corpus de canciones acudimos a la información disponible en todotango.com que es un portal de referencia para la comunidad tanguera. En este punto nos encontramos con la gran dificultad de que la abundancia de canciones correspondientes al período contemporaneo es de órdenes de magnitud inferior a la del período 1920-1940, lo que hizo que obtener un corpus de igual tamaño resulte una tarea de por si muy compleja. Sin embargo nos fue posible consolidar un corpus con 40 canciones de cada periodo.

## Pre-procesamiento y PLN
El tratamiento de las letras fue más allá del preprocesamiento habitual de un texto. La normalización básica consistió en la conversion a caracteres unicode, minúsculas y eliminación de signos de puntuación. Pero a esto se sumaron decisiones específicas que exige el abordaje del complejo dialecto lunfardo.
El lunfardo conserva rasgos de la lengua oral (elisiones, apócopes, formas verbales con voseo) que un tokenizador convencional fragmentaría o descartaría. Por eso la tokenización preserva el apóstrofo en las formas con elisión de la -d- intervocálica que vemos en palabras como amarga’o, estafa’os y en apócopes como pa’.
Se eliminaron las estrofas idénticas repetidas dentro de cada canción, para que su repetición no infle artificialmente la frecuencia de aparición de esos términos. Si se conservaron en cambio los versos aislados que pertenecen a estrofas distintas, para no perder contenido poético necesario para evaluación de los términos en su contexto y esto se tuvo en cuenta luego en el análisis de frecuencia.

Al momento de abordar el texto con técnicas de PLN observamos que los lematizadores preentrenados (spaCy, Stanza) al estar entrenados sobre español estándar y no cubrir el argot no catalogado ni las formas flexivas rioplatenses resultaban deficientes. En su lugar se construyó un detector basado en el léxico, con dos componentes:

Un detector multipalabra con la regla de coincidencia más larga primero (longest match first), sin solapamientos; .
un generador morfológico que, a partir de cada entrada del diccionario, produce plurales y formas verbales regulares (incluido el voseo, como batís o relojeás) y con enclíticos (junale, relojealo).

Incorporamos tambien un filtro por frecuencia en español general. Para reducir los falsos positivos por palabras comunes con alguna acepción lunfarda (luz, vida, tiempo, puerta) se aplicó un filtro basado en la frecuencia Zipf. Este filtro descarta los términos de una sola palabra cuya frecuencia en español general supere un determinado umbral que calibramos empíricamente sobre las detecciones. Esto lo acompañamos de la construcción de una lista de términos a conservar (KEEP_TERMS) que protege los lunfardismos de interés que el filtro descartaría indebidamente.

Las ocurrencias candidatas de lunfarda detectadas pasaron luego por Word Sense Disambiguation (WSD) mediante un proceso human in the loop en el que tres anotadores evaluaron independientemente las ocurrencias y solamente en los casos en los que no hubo coincidencias entre al menos dos de los anotadores se procedió a una evaluación en conjunto para tomar la decisión. Sobre estas ocurrencias validadas se realizó el análisis.


## 1. Problema e Hipótesis

### Problema de investigación
El tango rioplatense se constituyó históricamente como un género poético-musical profundamente entrelazado con el lunfardo, dialecto y jerga nacida a fines del siglo XIX en el contexto marginal, carcelario e inmigratorio de Buenos Aires y Montevideo. Con el transcurso de las décadas y la progresiva modernización urbana, surge la interrogante lingüística: ¿en qué medida y bajo qué modalidades persiste, muta o se desgasta el vocabulario lunfardo en la lírica del tango al contrastar su época de esplendor con las composiciones contemporáneas?

### Hipótesis de trabajo
El vocabulario lunfardo presente en las letras del tango argentino ha experimentado modificaciones sustanciales entre el período histórico (1920–1940) y el período reciente (1990–2026) separados por un lapso de 50 años entre sí o medio siglo.

### Alcance epistemológico
En cuanto al alcance es importante notar que la investigación se plantea rigurosamente como un **contraste sincrónico entre dos momentos históricos independientes** y no como un seguimiento continuo de causalidad evolutiva. 

### Corpus
Para llevar a cabo este estudio fue necesario consolidar difrentes dos corpus principales de datos.
- El primero es un diccionario de referencia de expresiones lunfardas.
Para ello recurrimos a la obra máxima en el tema titulada "Lexicon de 12.500 voces y locuciones lunfardas" autoreada por el Comisario General (R) Adolfo Enrique Rodríguez editada originalmente por la Editorial Policial en 1989. La obra esta disponible para su consulta en un portal de la facultad de filosofia de la Universidad de Buenos Aires e hicimos uso de la perisividad de la API para construir una base de datos propia que usamos para este trabajo.

- El segundo corpus es el de letras de tango. 
Este a su vez lo dividmos en dos partes. Una parte que corresponde al período de esplendor del tango entre (1920-1940) y otra parte con letras pertenecen al período de 1990 a la actualidad (2026). 

Para la construcción del corpus de canciones hicimos uso de la información disponible en el portal todotango.com que es un sitio de referencia para la comunidad del tango. En este punto nos encontramos con la gran dificultad de que la abundancia de canciones correspondientes al período 1990-2026 es de órdenes de magnitud inferior a la del período 1920-1940, lo que hizo que obtener un corpus de igual tamaño resulte una tarea muy compleja. En este punto decidimos limitar el alcance de nuetsro trabajo y seleccionar 40 canciones de cada periodo.


## Pre-procesamiento y PLN
El tratamiento de las letras fue más allá del preprocesamiento habitual de un texto. La normalización básica consistió en Unicode NFC, conversión a minúsculas y eliminación de signos de puntuación. A eso se sumaron decisiones específicas que exige el abordaje del lunfardo.
El lunfardo conserva rasgos de la lengua oral (elisiones, apócopes, formas verbales con voseo) que un tokenizador convencional fragmentaría o descartaría. Por eso la tokenización preserva el apóstrofo en las formas con elisión de la -d- intervocálica (amarga’o, estafa’os, cuida’ao) y en la apócope pa’.
Se eliminaron las estrofas idénticas repetidas dentro de cada canción (estribillos), para que su repetición no infle artificialmente la frecuencia de aparición de esos términos. Si se conservaron en cambio los versos aislados que pertenecen a estrofas distintas, para no perder contenido poético necesario para evaluación de los términos en su contexto y esto se tuvo en cuenta luego en el análisis de frecuencia.

Al momento de abordar el texto con técnicas de PLN observamos que los lematizadores preentrenados (spaCy, Stanza) al estar entrenados sobre español estándar y no cubrir el argot no catalogado ni las formas flexivas rioplatenses resultaban deficientes. En su lugar se construyó un detector basado en el léxico, con dos componentes:

Un detector multipalabra con la regla de coincidencia más larga primero (longest match first), sin solapamientos;
un generador morfológico que, a partir de cada entrada del diccionario, produce plurales y formas verbales regulares (incluido el voseo, como batís o relojeás) y con enclíticos (junale, relojealo).

Filtro por frecuencia en español general. Para reducir los falsos positivos por palabras comunes con alguna acepción lunfarda (luz, vida, tiempo, puerta) se aplicó un Filtrado estadístico de polisemia basado en la frecuencia Zipf. Descarta los términos de una sola palabra cuya frecuencia en español general supera un umbral, calibrado empíricamente sobre las detecciones. Una lista de términos a conservar (KEEP_TERMS) protege los lunfardismos de interés que el filtro descartaría indebidamente. 
Se realizo tambien una identificación de tematicas y una análiis con idice de Jackar para medir el solapamemiento de vocabularios entre periodos.

El corpus de datcanciones de cada periodo se subdividio dividio en un conjunto de analisis con 30 canciones y otro de validación de 10 canciones. El objetivo de esto fue observar la estabilidad de los hallazgos observados en el conjunto de analisis. La detección automático identificó inicialmente más de 1.000 menciones candidatas en el conjunto total de 80 canciones. Cada una de estas fue sometida a un proceso de Word Sense Disambiguation (WSD) mediante un proceso human in the loop en el que tres anotadores las evaluaron independientemente una por una en su contexto lirico y solamente en los casos en los que no hubieron coincidencias entre al menos dos anotadores se procedió a una evaluación en conjunto para tomar la decisión. Sobre estas ocurrencias validadas se realizó el análisis.

## Resulados y hallazgos
Al normalizar a un tamaño fijo de tokens mediante remuestreo bootstrap de 200 iteraciones, si bien el tango contemporáneo exhibió una apertura léxica general ligeramente mayor, posiblmeente debido al aumento de cobertura a nuevas tematicas relativas al ánimo y carácter, la música el baile y fuesta y la bebida y comida. En contraste, el corpus histórico muestra prácticamente el doble de densidad de expresiones lunfardas que el moderno.
El estudio del índice de solapamiento léxico entre épocas confirman un reemplazo en el repertorio activo de lunfardo.
La réplica independiente sobre el conjunto de validación confirmó la estabilidad direccional de las densidades observadas resultantes del conjunto de analisis.
El análisis de etiquetas etimológicas evidenció que las voces de origen itálico representan el grupo dominante entre los préstamos en el período clásico, mientras que los anglicismos se mantienen cuantitativamente marginales en ambos cortes históricos. Pero cabe destacar que Los diccionario empleado cubren fundamentalmente el canon hasta fines del siglo XX, lo que impone un techo a la detección lexicográfica de jergas sumamente recientes no registradas formalmente.


## Conclusiones
Como conclusión, la hipótesis general se valida ampliamente. El vocabulario lunfardo en el tango argentino se ha transformado sustancialmente en parte por su reducción de densidad sino también mediante una reconfiguración semántica.

Si bien el lunfardo no ha entrado en desuso en el tango del siglo XXI, su funcionalidad poética mutó radicalmente.
Pasó de ser un código estético deliberado de marginalidad, delito, arrabal y prostíbulo a ser integrado como dialecto urbano naturalizado, empleando términos consolidados en el habla cotidiana  generalizada actual de Buenos Aires junto con neologismos urbanos.

# Discusión
A modo de discusión, los hallazgos obtenidos invitan a considerar la modificación de las temáticas como un posible reflejo de la transformación cultural de la sociedad.