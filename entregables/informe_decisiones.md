DeporteSevilla AI — Informe de decisiones técnicas (v2.2)

1. Introducción
   Este informe recoge las principales decisiones técnicas adoptadas
   durante el desarrollo de DeporteSevilla AI, su justificación,
   las alternativas consideradas, los problemas encontrados y
   los resultados obtenidos.

El proyecto tiene como objetivo desarrollar un sistema educativo
multiagente que combine RAG, herramientas externas, operaciones
deterministas, visión multimodal y supervisión humana. 2. Decisiones arquitectónicas
DT01 — Utilización de LangGraph
Decisión:

Utilizar LangGraph como framework de orquestación multiagente.

Justificación:

- Permite definir nodos y transiciones condicionales.
- Facilita la comunicación mediante un estado compartido.
- Permite controlar explícitamente el flujo de ejecución.
- Incorpora mecanismos de checkpoints.
- Facilita la implementación de Human-in-the-Loop.
  Alternativa considerada:

Implementar la coordinación mediante funciones Python
y estructuras condicionales sin un framework de grafos.

Resultado:

Se ha desarrollado un grafo funcional con un supervisor,
dos especialistas y un nodo de revisión humana.
DT02 — Separación de responsabilidades
Decisión:

Dividir el sistema en un supervisor y dos agentes especializados:

- Agente documental.
- Agente de servicios.
  Justificación:

La separación permite reducir el acoplamiento entre componentes,
facilitar las pruebas y asignar responsabilidades concretas
a cada especialista.

El agente documental recupera información normativa y económica.

El agente de servicios realiza consultas HTTP, cálculos
deterministas y análisis multimodal.

Resultado:

Arquitectura modular con herramientas independientes
y colaboración mediante el estado compartido.
DT03 — Supervisor determinista
Decisión:

Implementar el enrutamiento del supervisor mediante reglas Python.

Justificación:

- Mayor previsibilidad.
- Menor consumo de llamadas al modelo generativo.
- Facilidad para reproducir y probar las decisiones.
- Restricción explícita de las herramientas disponibles.
- Reducción del riesgo de ejecuciones no controladas.
  Alternativa considerada:

Utilizar un modelo de lenguaje para seleccionar dinámicamente
el agente y las herramientas.

Limitación:

Las reglas deterministas pueden presentar dificultades
ante preguntas ambiguas o formulaciones no contempladas.
DT04 — Colaboración directa entre especialistas
Decisión:

Permitir que el agente documental transfiera información
directamente al agente de servicios mediante el estado compartido.

Justificación:

El cálculo de presupuestos requiere recuperar previamente
una tarifa documental y realizar posteriormente una operación
económica determinista.

No resulta necesario retornar al supervisor después
de cada operación.

Resultado:

Se ha implementado un flujo colaborativo:
Supervisor
-> Agente documental
-> Agente de servicios
-> Revisión humana
Esta decisión simplifica el grafo y reduce las iteraciones.
DT05 — Simplificación del grafo inicial
Decisión:

Integrar la síntesis y el formateo de respuestas
en los agentes especializados.

Sustituir el nodo aplicar inicialmente previsto
por el nodo revision_humana.

Justificación:

El proyecto no realiza reservas, pagos ni modificaciones
de sistemas externos.

La operación final consiste en aprobar o rechazar
una respuesta propuesta.

Resultado:

El grafo definitivo contiene cuatro nodos principales:

- supervisor
- documental
- servicios
- revision_humana

3. Decisiones relacionadas con el sistema RAG
   DT06 — Utilización de PDF y Markdown
   Decisión:

Construir una base de conocimiento específica del proyecto
mediante documentos PDF y Markdown.

Documentos utilizados:

- ordenanza_precios.pdf.
- reglamento_imd.pdf.
- informacion_proyecto.md.
  Justificación:

Los documentos PDF contienen información normativa y económica.

El documento Markdown proporciona información contextual
sobre el proyecto.

La combinación permite trabajar con dos formatos documentales
y construir un sistema RAG específico para el dominio deportivo.

Resultado:

Tres documentos procesados y 350 fragmentos indexados
durante la validación.
DT07 — Fragmentación documental
Decisión:

Utilizar fragmentos de 1000 caracteres con un solapamiento
de 200 caracteres.

Justificación:

El solapamiento permite conservar parte del contexto
entre fragmentos consecutivos.

Esta configuración busca equilibrar el tamaño del contexto,
la recuperación de información y el coste de procesamiento.

Limitación:

Las tablas económicas pueden perder parte de su estructura
durante la extracción y fragmentación.

No se ha realizado una optimización sistemática
de los parámetros de fragmentación.
DT08 — Embeddings multilingües locales
Decisión:

Utilizar el modelo:

sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

Justificación:

- Compatibilidad con consultas en español.
- Generación local de embeddings.
- Independencia de una API externa de embeddings.
- Representaciones vectoriales de 384 dimensiones.
- Integración con Sentence Transformers y ChromaDB.
  Limitación:

La primera ejecución requiere descargar el modelo.

Su utilización implica consumo de memoria,
espacio de almacenamiento y tiempo de procesamiento.
DT09 — ChromaDB persistente
Decisión:

Utilizar ChromaDB como base de datos vectorial persistente.

Justificación:

- Integración sencilla con Python.
- Almacenamiento de embeddings y documentos.
- Conservación de metadatos.
- Recuperación mediante similitud vectorial.
- Persistencia local entre ejecuciones.
  Resultado:

Colección deportesevilla almacenada en data/chroma/.

La base de datos generada no se incorpora al repositorio Git.

En la validación final se trasladó el índice anterior a una copia
de respaldo temporal y se ejecutó python main.py indexar.
Se regeneraron 350 fragmentos; las 16 pruebas de indexación y
recuperación posteriores fueron superadas en 16,45 segundos.
La regeneración se realizó en el proyecto local existente, no desde
un clon nuevo. La actualización por upsert no elimina necesariamente
fragmentos obsoletos; para una reconstrucción limpia debe apartarse
el índice anterior.
DT10 — Recuperación híbrida
Problema identificado:

La recuperación exclusivamente semántica no siempre
localizaba correctamente determinadas tarifas deportivas.

En particular, las consultas relacionadas con el código AS6
requerían recuperar información específica presente
en tablas de precios.

Decisión:

Combinar recuperación semántica y recuperación léxica.

Implementación:

- Embeddings para similitud semántica.
- BM25 para coincidencias léxicas.
- Reciprocal Rank Fusion para combinar resultados.
- Priorización de términos deportivos.
- Selección configurable mediante top-k.
  Justificación:

La recuperación léxica facilita la identificación
de términos específicos, códigos y expresiones documentales.

La recuperación semántica permite identificar fragmentos
relacionados con el significado de la consulta.

Resultado:

Se ha validado la recuperación de fragmentos
que contienen la tarifa AS6.

Limitaciones:

- No se garantiza una recuperación óptima para todas las consultas.
- BM25 se construye durante las consultas.
- La bonificación de términos deportivos puede alterar
  significativamente el orden de relevancia.
- No se dispone de una evaluación sistemática de precisión
  y exhaustividad de la recuperación.
  DT11 — Trazabilidad documental
  Decisión:

Conservar el documento y la página de cada fragmento.

Justificación:

El usuario debe poder consultar el origen de la información
recuperada y revisar los resultados generados.

Resultado:

Las respuestas documentales incorporan fuentes recuperadas.

Los metadatos utilizan los campos fuente y pagina.

Limitación:

Las fuentes recuperadas no garantizan que todas las afirmaciones
del modelo estén correctamente respaldadas. 4. Decisiones relacionadas con inteligencia artificial
DT12 — Utilización de Google Gemini
Decisión:

Utilizar Google Gemini para generación de texto
y análisis multimodal.

Justificación:

- Disponibilidad de generación de lenguaje natural.
- Capacidad de procesamiento de imágenes.
- Integración mediante Google Gen AI SDK.
- Posibilidad de utilizar un cliente común.
- Adecuación a las necesidades del proyecto educativo.
  Resultado:

Se han implementado consultas generativas documentales
y análisis multimodal.

Limitación:

El funcionamiento depende de la disponibilidad del servicio,
la conectividad y las condiciones de acceso de la cuenta.
DT13 — Cliente centralizado y reintentos
Decisión:

Centralizar la configuración del cliente Gemini
en src/gemini_client.py.

Configuración:

- Modelo principal: gemini-3.5-flash-lite.
- Modelo alternativo: gemini-3.1-flash-lite.
- Dos intentos por modelo.
- Espera de dos segundos entre reintentos.
- Tiempo de espera HTTP de 30000 milisegundos.
- Temperatura de generación de 0.2.
  Justificación:

Reducir la duplicación de código y gestionar
determinados errores temporales del servicio.

Resultado:

Cliente reutilizable y mecanismos de reintento implementados.

Limitación:

El funcionamiento completo del modelo alternativo
no ha sido validado mediante una prueba independiente.
DT14 — Generación contextualizada
Decisión:

Proporcionar al modelo generativo los fragmentos
recuperados mediante RAG.

Las instrucciones solicitan:

- Utilizar el contexto documental.
- Evitar afirmaciones sin respaldo.
- Identificar las fuentes.
- Reconocer información insuficiente.
- Diferenciar precios base y suplementos.
- Interpretar cuidadosamente las tablas económicas.
  Justificación:

Reducir el riesgo de respuestas inventadas
y mejorar la trazabilidad.

Limitación:

Las instrucciones no garantizan la ausencia
de errores de interpretación o alucinaciones. 5. Decisiones relacionadas con las herramientas
DT15 — Herramienta HTTP independiente del RAG
Decisión:

Consultar el Censo de Instalaciones Deportivas de Andalucía
mediante su API de datos abiertos.

Justificación:

La información de instalaciones deportivas puede obtenerse
directamente de una fuente externa estructurada.

Esto evita depender exclusivamente del corpus documental.

Implementación:

- Consultas mediante Requests.
- Filtrado por provincia y municipio.
- Búsqueda por términos deportivos.
- Agrupación de registros por instalación.
- Eliminación de espacios deportivos duplicados.
- Normalización de determinados términos.
  Resultado:

Consultas funcionales de instalaciones deportivas de Sevilla.

Limitación:

El censo puede incluir instalaciones públicas y privadas.

No garantiza disponibilidad, horarios ni acceso público.
DT16 — Fallback HTTP controlado
Decisión:

Devolver una respuesta local controlada cuando
el servicio externo no está disponible.

Justificación:

Es preferible informar de la imposibilidad de recuperar
información antes que inventar resultados.

Casos contemplados:

- Errores de conexión.
- Tiempos de espera agotados.
- Errores HTTP.
- Respuestas JSON inválidas.
  Resultado:

El grafo puede finalizar de forma controlada
ante determinados fallos del servicio externo.

Limitación:

No existe una fuente alternativa de datos
ni una copia local del censo.
DT17 — Sustitución de la herramienta hora_actual
Decisión:

Sustituir la herramienta determinista inicialmente prevista,
hora_actual, por una calculadora económica.

Justificación:

La calculadora proporciona una utilidad más directamente
relacionada con las necesidades del proyecto.

Además, permite demostrar colaboración real entre agentes.

Resultado:

Herramienta auxiliar determinista integrada
en el cálculo de presupuestos deportivos.
DT18 — Cálculo monetario mediante Decimal
Decisión:

Utilizar Decimal en lugar de operaciones monetarias
con números de coma flotante.

Justificación:

- Mayor control de la precisión monetaria.
- Redondeo explícito.
- Validación de importes.
- Resultados reproducibles.
- Independencia del razonamiento aritmético del LLM.
  Resultado:

Calculadora determinista con pruebas unitarias
de operaciones válidas y entradas incorrectas.
DT19 — Recuperación estructurada de tarifas
Problema identificado:

El modelo generativo podía interpretar incorrectamente
determinadas columnas de las tablas económicas.

Decisión:

Recuperar la tarifa AS6 mediante el sistema documental
y extraer sus valores mediante código Python.

Justificación:

Separar la recuperación de precios de su interpretación
generativa y del cálculo económico.

Resultado:

El agente documental proporciona una tarifa estructurada
al agente de servicios.

El cálculo se realiza mediante código determinista.

Limitaciones:

- Implementación específica para la tarifa AS6.
- Dependencia de la estructura del documento.
- La vigencia actual de la ordenanza no está verificada.
- No se comprueban automáticamente todas las cabeceras
  de las tablas.
- No se aplican descuentos ni bonificaciones.
  DT20 — Validación de presupuestos
  Decisión:

Validar los parámetros antes de calcular el presupuesto.

Parámetros:

- Duración.
- Modalidad.
- Iluminación.
- Duración mínima.
- Duración máxima.
- Bloques de facturación.
  Justificación:

Evitar cálculos con parámetros incompletos
o incompatibles con las condiciones documentadas.

Resultado:
Duración Sin iluminación Con iluminación
60 minutos 5,00 € 8,00 €
90 minutos 7,50 € 12,00 €
120 minutos 10,00 € 16,00 €

Estos importes corresponden a la documentación de 2021.

No constituyen una confirmación de los precios actuales.
DT21 — Análisis multimodal
Decisión:

Implementar una herramienta de imagen a texto mediante Gemini.

Validaciones:

- Existencia del archivo.
- Extensión admitida.
- Tamaño máximo de 10 MB.
- Pregunta no vacía.
  Formatos:
- JPG.
- JPEG.
- PNG.
- WEBP.
  Justificación:

Permitir consultas sobre elementos deportivos visibles
en imágenes y demostrar la integración multimodal.

Limitación:

La herramienta no certifica el estado de conservación,
seguridad o cumplimiento normativo de las instalaciones.

La validación de extensión no garantiza que el contenido
binario del archivo sea una imagen válida. 6. Control y supervisión humana
DT22 — Límites de ejecución mediante Python
Decisión:

Establecer un límite explícito de iteraciones:
MAX_ITERACIONES = 4
Complementarlo mediante la configuración:
recursion_limit = 10
Justificación:

El control de ejecución debe depender de código Python
y no únicamente de instrucciones al modelo generativo.

Resultado:

Se ha validado la finalización controlada
al alcanzar el límite de iteraciones. Las cuatro pruebas de
test_graph.py comprueban el límite en supervisor, documental,
servicios y colaboración entre especialistas: estado
limite_alcanzado, cuatro iteraciones, fuentes vacías y ausencia
de interrupción humana.

Limitación:

El contador no representa todas las llamadas internas
a herramientas o servicios externos.

El agotamiento del límite de recursión no dispone
de una prueba específica.
DT23 — Restricción de herramientas
Decisión:

Mantener las llamadas explícitas y añadir una allowlist centralizada
por agente en src/seguridad.py, con validación previa a la ejecución.

Justificación:

El enrutamiento determinista limita las operaciones disponibles,
pero no sustituye una comprobación explícita de permisos en Python.
La autorización no debe depender del modelo generativo.

Implementación:
Agente Herramientas autorizadas
Supervisor extraer_parametros_presupuesto
Documental consultar_documentos, consultar_tarifa_padel
Servicios consultar_instalaciones, calcular_presupuesto_padel, analizar_imagen

- MappingProxyType y frozenset protegen la configuración frente a modificaciones directas.
- herramienta_permitida() comprueba los permisos y deniega agentes o herramientas desconocidos.
- validar_herramienta() registra la autorización o lanza HerramientaNoAutorizada.
- ejecutar_herramienta() valida antes de invocar la función.
- Las seis llamadas explícitas de src/graph.py utilizan este mecanismo.
- Ante una denegación, el grafo devuelve estado_herramienta = "herramienta_no_autorizada", vacía fuentes y presupuesto del resultado y finaliza sin revisión humana.
  Resultado:

17 pruebas del módulo de seguridad y 7 pruebas de ejecución e integración superadas.
La regresión completa alcanza 168 pruebas superadas. CA05 validado para los casos evaluados.

Limitaciones:

La prueba integrada simula una denegación en la ruta documental;
no verifica individualmente las seis rutas de bloqueo del grafo.
El mecanismo confía en la asociación explícita entre nombre y función
establecida por el código del grafo. No constituye un sandbox de Python
ni una autorización general de usuarios o de llamadas internas.
DT24 — Interrupciones dinámicas de LangGraph
Decisión:

Utilizar interrupt() en el nodo revision_humana.

Reanudar la ejecución mediante:
Command(resume=decision)
Justificación:

Permitir que el usuario revise una respuesta propuesta
antes de finalizar la ejecución.

Resultado:

La aprobación y el rechazo funcionan tanto
en CLI como en Streamlit.

La decisión humana no depende del modelo generativo.
DT25 — Tratamiento del rechazo
Decisión:

Cuando se rechaza una propuesta:

- Establecer aprobado en False.
- Establecer estado_revision en rechazada.
- Sustituir la respuesta final.
- Eliminar las fuentes del resultado final.
- Vaciar el presupuesto del resultado final.
  Justificación:

Evitar que una respuesta rechazada se presente
como resultado aprobado.

Limitación:

El rechazo no elimina todos los checkpoints históricos.

No existe un ciclo de corrección de la misma propuesta
dentro de la misma ejecución.
DT26 — MemorySaver
Decisión:

Utilizar MemorySaver para conservar el estado
durante las interrupciones.

Asignar un thread_id independiente a cada ejecución.

Justificación:

- Facilitar la reanudación del grafo.
- Conservar los resultados obtenidos.
- Evitar repetir herramientas al reanudar.
- Separar ejecuciones independientes.
  Resultado:

Se ha validado la conservación del estado
durante la revisión humana.

Limitación:

La memoria no persiste después de reiniciar la aplicación. 7. Evidencias Human-in-the-Loop
Caso 1 — Presupuesto aprobado
Consulta:

Calcula el presupuesto para alquilar una pista de pádel
durante dos horas con iluminación.

Flujo:

1. El supervisor identifica la solicitud.
2. El agente documental recupera la tarifa AS6.
3. El agente de servicios calcula el presupuesto.
4. El grafo se interrumpe.
5. El usuario aprueba la respuesta.
6. El grafo finaliza.
   Resultado económico:

- Duración: 120 minutos.
- Bloques: 4.
- Precio base por bloque: 2,50 euros.
- Suplemento por bloque: 1,50 euros.
- Presupuesto total: 16,00 euros.
  Estado final esperado y validado:
  aprobado = True
  estado_revision = "aprobada"
  iteraciones = 3
  La respuesta y las fuentes se conservan.
  Caso 2 — Presupuesto rechazado
  Consulta:

Calcula el presupuesto para alquilar una pista de pádel
durante una hora con iluminación.

Flujo:

1. El supervisor identifica la solicitud.
2. El agente documental recupera la tarifa.
3. El agente de servicios calcula un presupuesto de 8 euros.
4. El grafo se interrumpe.
5. El usuario rechaza la propuesta.
6. El grafo finaliza sin aprobar el resultado.
   Estado final esperado y validado:
   aprobado = False
   estado_revision = "rechazada"
   fuentes = []
   presupuesto = {}
   Respuesta final:

La respuesta ha sido rechazada por el revisor humano.
Evidencias automatizadas
Los mecanismos de revisión humana se comprueban mediante:

- test_hitl.py.
- test_graph_hitl.py.
- test_graph_vision.py.
- test_graph_calculadora.py.
  Se han validado interrupciones, aprobaciones, rechazos,
  aislamiento de ejecuciones y conservación del estado.

También se ha comprobado que la reanudación no repite
la consulta RAG en el caso simulado evaluado.

Los casos anteriores resumen ejecuciones realizadas
durante el desarrollo y no constituyen transcripciones
literales completas de las salidas de terminal.
Validación final de trazabilidad (CA08)
En una ejecución real de CLI del presupuesto de pádel de 120 minutos
con iluminación se observaron las trazas del supervisor, autorización
de extracción de parámetros, agente documental, recuperación de AS6,
transferencia al agente de servicios, autorización de la calculadora,
validación de respuesta, espera de revisión y aprobación humana.
El resultado fue 16,00 euros, con fuentes de la ordenanza (página 10)
y del reglamento (página 19), advertencia de vigencia no verificada
y tres iteraciones. El mensaje de espera reapareció al reanudar el nodo.
Esta descripción resume la ejecución, no es una transcripción literal.
CA08 queda validado mediante trazas de consola, sin auditoría persistente. 8. Problemas encontrados y soluciones aplicadas
INC01 — Recuperación insuficiente de tarifas
Problema:

La búsqueda semántica no recuperaba siempre
los fragmentos específicos de la tarifa AS6.

Solución:

Incorporación de BM25, fusión RRF y priorización
de términos deportivos.

Resultado:

Recuperación validada de los fragmentos necesarios
para el cálculo de presupuestos de pádel.
INC02 — Interpretación de tablas económicas
Problema:

El modelo generativo podía confundir precios base,
suplementos y unidades de facturación.

Solución:

Mejora de las instrucciones de generación
y extracción estructurada de la tarifa AS6.

Resultado:

Separación entre recuperación documental
y cálculo económico determinista.
INC03 — Errores temporales del servicio generativo
Problema:

Posibles errores temporales durante las llamadas
a Gemini.

Solución:

Reintentos limitados, tiempos de espera
y configuración de un modelo alternativo.

Resultado:

Mecanismos de gestión de errores implementados.

La activación completa del modelo alternativo
queda pendiente de validación específica.
INC04 — Reconocimiento del formato WEBP
Problema:

La detección automática del tipo MIME mediante
mimetypes no reconocía correctamente WEBP
en el entorno Windows utilizado.

Solución:

Definir explícitamente la correspondencia
entre extensiones y tipos MIME.

Resultado:

Validación satisfactoria de las pruebas
de formatos de imagen.
INC05 — Vigilancia de archivos en Streamlit
Problema:

Se observaron incompatibilidades relacionadas
con la vigilancia automática de archivos
y las librerías de aprendizaje automático.

Solución:

Ejecutar Streamlit mediante:
python -m streamlit run app.py --server.fileWatcherType none
Resultado:

Ejecución funcional de la interfaz gráfica
con esta configuración.
INC06 — Recopilación incompleta de pruebas
Problema:

Dos archivos de pruebas contenían comprobaciones
ejecutadas directamente, en lugar de funciones
reconocidas individualmente por pytest.

Inicialmente se recopilaban 121 pruebas.

Solución:

Adaptar las comprobaciones a funciones de prueba
independientes y conservar los casos originales.

Archivos afectados:

- test_parametros_presupuesto.py.
- test_presupuesto.py.
  Resultado:

144 pruebas recopiladas y superadas.
INC07 — Instalación incompleta de dependencias
Problema:

La primera ejecución de pruebas en el entorno
virtual independiente produjo errores de importación.

Solución:

Completar correctamente la instalación
desde requirements.txt.

Resultado:

144 pruebas superadas en el entorno independiente.
INC08 — Visualización de caracteres
Problema:

PowerShell mostraba incorrectamente algunos caracteres
acentuados de los documentos Markdown.

Solución:

Leer los archivos especificando UTF8:
Get-Content README.md -Encoding UTF8
Resultado:

Visualización correcta de los documentos
durante las revisiones posteriores.
INC09 — Error de importación del módulo de seguridad
Problema:

La compilación sintáctica era correcta, pero pytest no podía importar
ejecutar_herramienta desde src/seguridad.py porque la función no
estaba presente en el archivo guardado.

Solución:

Comprobar el contenido real mediante Get-Content y añadir la función
al módulo correcto mediante PowerShell (Add-Content).

Resultado:

La importación dejó de fallar y las cuatro pruebas de test_graph.py
se superaron.
INC10 — Sustitución accidental del archivo de pruebas
Problema:

test_seguridad.py contenía el código del módulo de seguridad en lugar
de las funciones de prueba. Pytest recopiló únicamente cuatro pruebas
del grafo, en vez de las 21 esperadas.

Solución:

Restaurar las 17 pruebas de seguridad en el archivo de la raíz del proyecto,
conservando separado el código de producción en src/seguridad.py.

Resultado:

21 pruebas conjuntas superadas, seguidas de 7 nuevas pruebas de integración
y una regresión completa de 168 pruebas superadas. 9. Estrategia de pruebas
Se ha utilizado pytest como framework
de pruebas automatizadas.

La estrategia combina:

- Pruebas unitarias.
- Pruebas de integración.
- Pruebas con servicios reales.
- Pruebas con servicios simulados.
- Validación de entradas incorrectas.
- Simulación de errores externos.
- Validación manual de interfaces.
  Las simulaciones permiten comprobar escenarios
  de error sin depender de que el servicio externo
  falle realmente durante la ejecución.

Las pruebas reales permiten comprobar la integración
con documentos, ChromaDB y Gemini.
Resultados
Indicador Resultado
Archivos de pruebas 21
Pruebas automatizadas 168
Pruebas superadas 168
Pruebas fallidas 0
Porcentaje de pruebas superadas 100 %

Desglose: 144 pruebas originales, 17 de seguridad (test_seguridad.py)
y 7 de ejecución e integración (test_seguridad_integracion.py).

Las pruebas nuevas comprueban permisos, inmutabilidad, denegación por defecto,
ejecución autorizada, ausencia de invocación cuando se deniega el permiso
y finalización controlada del grafo ante una denegación simulada.
Validación en dos entornos
Entorno Resultado Tiempo
Entorno original 144 passed 34,69 s
Entorno independiente 144 passed 64,99 s
Entorno original tras CA05 168 passed No comunicado

Las dos primeras ejecuciones corresponden a la versión anterior al CA05.
La nueva batería de 168 pruebas aún no se ha repetido en un entorno independiente.
Validación posterior a la regeneración del índice
python -m pytest test_indice_tarifas.py tests/test_retrieve.py -v
Resultado: 16 pruebas superadas en 16,45 segundos, sin fallos.
Se verificaron los tres documentos, ambos formatos, metadatos,
fragmentos no vacíos, tarifa AS6, límite de reserva y recuperación.
Estas 16 pruebas son parte de las 168 existentes, no pruebas adicionales.

Versión de Python utilizada:

Python 3.10.11.

El porcentaje de pruebas superadas no representa
el porcentaje de cobertura del código. 10. Reproducibilidad y MLOps
10.1. Gestión de dependencias
Se utiliza requirements.txt con versiones fijadas
para las dependencias directas.

La compatibilidad se ha comprobado mediante:
python -m pip check
También se ha realizado una instalación
en un entorno virtual independiente.

Limitación:

Las dependencias transitivas no están completamente fijadas.
10.2. Gestión de modelos
El proyecto utiliza:

- Un modelo local de embeddings.
- Un modelo generativo principal.
- Un modelo generativo alternativo configurado.
  La configuración generativa se centraliza
  en src/gemini_client.py.

No existe un registro de modelos independiente
ni un sistema automatizado de versionado de modelos.
10.3. Gestión de datos
Los documentos originales se almacenan en data/raw/.

El índice vectorial se genera localmente.

La base de datos vectorial no se incorpora a Git.

Los dos PDF proceden de fuentes oficiales según la confirmación del
autor del proyecto. Se ha decidido conservarlos como textos normativos;
no se han verificado las condiciones particulares de redistribución
de los archivos PDF.

La vigencia de los documentos normativos y económicos
debe verificarse antes de utilizar el sistema
en un contexto distinto del educativo.
10.4. Control de versiones
Se utiliza Git como sistema de control de versiones.

La estrategia inicialmente definida contempla:

- main como rama estable.
- develop como rama de integración.
- feature/\* para funcionalidades independientes.
  La documentación SDD conserva la relación
  entre requisitos, arquitectura y criterios de aceptación.
  10.5. Seguridad de credenciales
  Las credenciales se configuran mediante variables
  de entorno.

Se ha actualizado .gitignore para excluir:

- Archivos de configuración con secretos.
- Entornos virtuales.
- Cachés de Python.
- Cachés de pruebas.
- Índice vectorial.
- Datos procesados.
- Imágenes subidas por usuarios.
  Se conserva localmente data/images/pista.jpeg para las validaciones
  multimodales. Su procedencia es Internet y no se conoce su licencia;
  se eliminó la excepción de .gitignore y se confirmó su exclusión
  mediante git check-ignore -v data/images/pista.jpeg. No se publicará.
  Quien clone el proyecto deberá aportar una imagen autorizada con esa
  ruta para las pruebas que la requieran.

El archivo .env.example no contiene claves privadas.

Se ha realizado una revisión básica de archivos ignorados
y del historial de rutas sensibles.

La revisión final no encontró archivos ignorados bajo seguimiento ni
coincidencias del patrón de clave Google mediante
git grep --untracked -l -E "AIza[0-9A-Za-z_-]{35}".
El historial de las rutas sensibles revisadas solo mostró el commit
inicial con .env.example sin credenciales. CA13 conserva una
validación limitada: no se realizó un escaneo exhaustivo de todos
los tipos de secretos ni de todos los objetos del historial.
10.6. Observabilidad
El sistema proporciona información sobre:

- Agente seleccionado.
- Tipo de consulta.
- Estado de las herramientas.
- Número de iteraciones.
- Fuentes recuperadas.
- Errores externos.
- Mensajes de autorización y bloqueo de herramientas.
- Decisión humana.
  Limitación:

No existe un sistema centralizado de monitorización,
métricas operativas o auditoría persistente.
10.7. Integración y despliegue
La aplicación dispone de instrucciones documentadas
de instalación y ejecución local.

No se ha implementado todavía:

- Integración continua automatizada.
- Despliegue continuo.
- Contenedores Docker.
- Monitorización en producción.
- Evaluación continua de calidad del RAG.
  Estos elementos se consideran posibles mejoras futuras
  y no funcionalidades desarrolladas.

11. Riesgos y limitaciones
    Riesgo Medida aplicada Limitación residual
    Alucinaciones del LLM RAG y revisión humana Posibles errores generativos
    Tarifas desactualizadas Advertencia documental Vigencia no verificada
    Errores aritméticos Decimal y cálculo Python Alcance limitado a AS6
    Fallos HTTP Timeout y fallback Sin fuente alternativa
    Fallos de Gemini Reintentos y modelo alternativo Dependencia externa
    Ejecuciones descontroladas Límites en Python Recursión no probada específicamente
    Herramientas no autorizadas Llamadas explícitas y allowlist Python Sin aislamiento general; bloqueo integrado probado en ruta documental
    Consultas ambiguas Validación de parámetros Interpretación limitada
    Pérdida de estado MemorySaver Sin persistencia entre reinicios
    Exposición de credenciales Variables de entorno y Git ignore Auditoría no exhaustiva
    Imágenes incorrectas Validación de extensión y tamaño Sin validación binaria completa

12. Evaluación de criterios de aceptación
    La evaluación detallada se encuentra en:

[SDD 04 — Criterios de aceptación](../specs/04_criterios_aceptacion.md)

Se han validado las funcionalidades principales
del sistema mediante pruebas automatizadas
y comprobaciones manuales.

Existen diferencias entre el diseño inicial
y la implementación definitiva.

Algunas constituyen equivalencias funcionales
y otras representan aspectos parcialmente satisfechos
o pendientes de validación.

Estas diferencias se mantienen documentadas
para garantizar la transparencia del proyecto.

CA03: tres consultas fuera del corpus ejecutadas directamente con
consultar_documentos, recuperación real y Gemini (capital de Japón,
abono de transporte de Madrid y tarifa de pádel en 2050) produjeron
abstención explícita. Son pruebas manuales, no incluidas en las 168 pruebas.
El estado técnico ok no distingue la abstención de una respuesta fundamentada.
La abstención universal no está garantizada.

CA05: validado mediante la allowlist Python, las 24 pruebas nuevas y la
regresión completa. Se mantiene la limitación del bloqueo integrado simulado.

CA01: equivalencia funcional por el uso de fuente y pagina en
lugar de source; regeneración local limpia y 16 pruebas superadas.

CA07: equivalencia funcional para el límite de cuatro iteraciones;
no se ha probado el agotamiento de recursion_limit.

CA08: validado mediante la ejecución colaborativa real de CLI descrita
en la sección 7. No existe auditoría estructurada persistente.

CA10: parcial. Las ocho pruebas de test_hitl.py verifican interrupción,
payload, checkpoint, aprobación, rechazo, decisión inválida, aislamiento
y reanudación sin repetir RAG. No existe revisión iterativa de la misma
propuesta rechazada; se puede iniciar una nueva consulta.

CA13: validación limitada mediante revisión de rutas sensibles y patrón
de clave Google, sin garantía exhaustiva.

Balance final: 8 criterios validados (CA02, CA03, CA04, CA05, CA06, CA08,
CA11 y CA12), 3 equivalencias funcionales (CA01, CA07 y CA09),
1 parcial (CA10) y 1 con validación limitada (CA13). 13. Trabajo pendiente y mejoras futuras
Tareas de cierre de la entrega:

- Actualizar la documentación final y completar los commits.
- Completar la publicación del repositorio.
- Mantener explícita la falta de verificación de las condiciones particulares
  de redistribución de los PDF oficiales. La imagen de Internet queda excluida.
  Validaciones no realizadas, que se documentan como limitaciones:
- Instalación integral desde una copia nueva del repositorio.
- Escaneo exhaustivo de secretos.
  La regeneración local del índice y la revisión básica de credenciales
  ya se han realizado. Se ha decidido cerrar la fase técnica en el alcance
  probado, sin ampliar la batería de pruebas para esta entrega.

Posibles mejoras técnicas:

- Ampliación de las pruebas de bloqueo integrado a las seis rutas del grafo.
- Repetición de las 168 pruebas en un entorno independiente.
- Validación específica del límite de recursión.
- Evaluación sistemática de abstención fuera del corpus.
- Trazas estructuradas de ejecución.
- Revisión iterativa de propuestas rechazadas.
- Persistencia de conversaciones.
- Mejora del enrutamiento.
- Ampliación de modalidades deportivas.
- Actualización de documentación y tarifas.
- Medición de cobertura del código.
- Evaluación cuantitativa del RAG.
- Automatización mediante integración continua.

14. Conclusiones
    DeporteSevilla AI demuestra la integración
    de una arquitectura multiagente con recuperación documental,
    servicios HTTP, operaciones deterministas, visión multimodal
    y supervisión humana.

Las decisiones adoptadas buscan equilibrar:

- Funcionalidad.
- Modularidad.
- Control de ejecución.
- Trazabilidad.
- Reproducibilidad.
- Robustez.
- Facilidad de mantenimiento.
  La colaboración entre agentes permite recuperar información
  documental y utilizarla en operaciones económicas
  deterministas sin delegar los cálculos al modelo generativo.

Las 144 pruebas originales superadas en dos entornos y las 168 pruebas
superadas posteriormente en el entorno original constituyen evidencia
del funcionamiento de los casos evaluados.

Se añaden tres pruebas manuales de abstención fuera del corpus (CA03)
y la validación del control de permisos mediante Python (CA05).
También se ha validado la trazabilidad de consola (CA08) y la regeneración
local de 350 fragmentos, con 16 pruebas existentes superadas nuevamente
en 16,45 segundos. El balance final es de 8 criterios validados,
3 equivalencias funcionales, 1 parcial y 1 con validación limitada.
Estos resultados no garantizan cobertura completa ni cumplimiento
íntegro de todos los criterios originales.

El proyecto mantiene una finalidad educativa
y no sustituye los servicios oficiales de información
del Ayuntamiento de Sevilla. 15. Documentación relacionada

- [README del proyecto](../README.md)
- [SDD 01 — Producto](../specs/01_producto.md)
- [SDD 02 — Requisitos](../specs/02_requisitos.md)
- [SDD 03 — Arquitectura](../specs/03_arquitectura.md)
- [SDD 04 — Criterios de aceptación](../specs/04_criterios_aceptacion.md)


## Ampliacion MLOps - 16/12/2026

### Migracion de embeddings

Se sustituye PyTorch por Gemini remoto.
Modelo configurado: gemini-embedding-001.
Dimension: 384.
Normalizacion: L2.
Indice: 350 fragmentos.

La imagen Gemini inicial ocupa aproximadamente 1,50 GB
frente a los 3,82 GB de la version PyTorch.

### Persistencia HITL

PostgresSaver y human_reviews permiten recuperar
revisiones pendientes tras reinicios.

La finalizacion guarda historial y estado de revision
en una transaccion.

### Benchmark

| Indicador | Gemini v1 | Gemini v2 |
|---|---:|---:|
| Consultas correctas | 6/6 | 6/6 |
| Latencia media | 5,50 s | 7,98 s |
| Mediana | 4,04 s | 5,90 s |
| Memoria observada | 153,3 MiB | 151,4 MiB |

La prueba concurrente produjo un HTTP 200 y dos HTTP 503
esperados por el mecanismo de exclusion.

Los errores temporales de Gemini fueron gestionados
mediante reintentos.

Regresion completa: 200 pruebas superadas.

### Distribucion del indice

Se versiona el indice preconstruido por su reducido
tamano y para evitar llamadas a Gemini durante el build.

El manifiesto registra dimensiones, normalizacion,
modelo configurado y hashes SHA-256.

La comprobacion dimensional no demuestra por si sola
la procedencia historica del modelo de embeddings.

### Limitaciones

- Una ejecucion activa por proceso.
- Dependencia de servicios externos.
- Sin medicion exhaustiva de picos de memoria.
- Sin cobertura exhaustiva de fallos inesperados.
- Sin garantia de vigencia de tarifas historicas.
- Pendiente confirmar permisos de redistribucion.
- Pendiente validacion remota en Render.


## Validacion final en Render - 16/12/2026

### Despliegue

- API publica: https://deportesevilla-api.onrender.com
- Swagger: https://deportesevilla-api.onrender.com/docs
- Commit desplegado: 3d3c266.
- Tiempo de despliegue: 2 minutos y 2 segundos.
- Runtime: Docker.
- PostgreSQL: plan gratuito.
- Caducidad de PostgreSQL: 15/01/2027.
- Frontend: Streamlit local conectado mediante HTTPS.

### Resultados de validacion

| Prueba | Resultado |
|---|---|
| Construccion Docker remota | Superada |
| Indice RAG de 350 fragmentos | Superada |
| Arranque de FastAPI | Superada |
| GET /health | Correcto |
| Documentacion Swagger | Accesible |
| POST /ask | HTTP 200 |
| Presupuesto de padel | 16 euros |
| Interrupcion HITL | Correcta |
| POST /approve | HTTP 200 |
| Historial PostgreSQL | 2 mensajes sin duplicados |
| Conexion Streamlit con Render | Correcta |
| Consulta desde Streamlit | Correcta |
| Aprobacion desde Streamlit | Correcta |
| Pruebas automatizadas locales | 200 superadas |

### Incidencias resueltas

El primer despliegue fallo por ausencia de DATABASE_URL.
Se corrigio mediante las variables de entorno de Render,
sin modificar el codigo de la aplicacion.

### Limitaciones y comprobaciones pendientes

- PostgreSQL gratuito tiene una duracion limitada.
- El alojamiento gratuito puede presentar arranques en frio.
- Se admite una ejecucion simultanea del agente.
- Los presupuestos utilizan la ordenanza de 2021,
  cuya vigencia actual no se ha verificado.
- La persistencia HITL tras reinicio se valido en Docker local.
- Falta confirmar documentalmente la recuperacion HITL
  tras un redespliegue en Render.
- Las credenciales expuestas durante la configuracion
  deben renovarse antes del cierre definitivo.
- Streamlit permanece en local para evitar costes adicionales.


## Cierre de validacion del despliegue remoto

Fecha: 16/12/2026.

- Redespliegue manual en Render: superado.
- Commit desplegado: 574d3b4.
- Duracion: 1 minuto y 4 segundos.
- Estado del servicio: Live.
- Plan del servicio web: Free, confirmado.
- Arranque de FastAPI: correcto.
- Puerto asignado: 10000.
- Procesos del servidor: 1.
- Conversacion: render-persistencia-final-001.
- Recuperacion del historial: HTTP 200.
- Mensajes recuperados: 2, sin duplicados.
- Presupuesto obtenido: 16 euros.

### Estado de cierre

El desarrollo, la optimizacion MLOps y el despliegue
funcional se consideran finalizados.

La persistencia HITL tras reinicio esta validada en
Docker local. La recuperacion de una revision pendiente
tras redespliegue remoto no queda plenamente verificada.

Pendientes:
- Renovacion de credenciales expuestas.
- Verificacion de permisos de redistribucion del corpus.
- Caducidad de PostgreSQL gratuito: 15/01/2027.
