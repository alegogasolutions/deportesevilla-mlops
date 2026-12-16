# DeporteSevilla AI — Informe de decisiones técnicas

**Versión:** 3.0  
**Proyecto:** Project Break 2 y Project Break 3 — MLOps  
**Fecha de cierre técnico:** 16 de diciembre de 2026  
**Estado:** Desarrollo y despliegue funcional finalizados.

---

## 1. Introducción

Este informe recoge las principales decisiones técnicas adoptadas durante el desarrollo de DeporteSevilla AI, sus justificaciones, las alternativas consideradas, los problemas encontrados, las soluciones aplicadas y los resultados obtenidos.

DeporteSevilla AI es un sistema educativo de inteligencia artificial aplicada que facilita la consulta de información deportiva de Sevilla mediante lenguaje natural.

El proyecto combina:

- Arquitectura multiagente.
- Recuperación aumentada mediante generación (RAG).
- Herramientas HTTP.
- Operaciones económicas deterministas.
- Visión multimodal.
- Supervisión humana (Human-in-the-Loop).
- Persistencia de conversaciones y checkpoints.
- Exposición de servicios mediante una API REST.
- Optimización de recursos y despliegue mediante prácticas MLOps.

Durante el Project Break 2 (PB2) se desarrolló el núcleo funcional del sistema.

Durante el Project Break 3 (PB3) se amplió la arquitectura mediante FastAPI, PostgreSQL, Docker, embeddings remotos y despliegue en Render.

El informe conserva las decisiones históricas y documenta su evolución hasta la implementación definitiva.

### 1.1. Resumen ejecutivo

| Indicador | Resultado final |
|---|---|
| Pruebas automatizadas superadas | 200 |
| Pruebas fallidas | 0 |
| Advertencias | 1 |
| Fragmentos documentales | 350 |
| Dimensiones de embeddings | 384 |
| Tamaño de imagen Docker original | 3,82 GB |
| Tamaño de imagen Docker definitiva | 1,51 GB |
| Reducción del tamaño de imagen | 60,5 % |
| Memoria observada en Docker local | 151,4 MiB |
| Persistencia PostgreSQL | Validada |
| Recuperación HITL tras reinicio local | Validada |
| Despliegue remoto | Validado |
| Frontend Streamlit mediante HTTPS | Validado |

Los resultados corresponden a los escenarios evaluados y no constituyen una certificación de disponibilidad, seguridad o rendimiento en producción.

---

## 2. Decisiones arquitectónicas

### DT01 — Utilización de LangGraph

**Decisión:**

Utilizar LangGraph como framework de orquestación multiagente.

**Justificación:**

- Permite definir nodos y transiciones condicionales.
- Facilita la comunicación mediante un estado compartido.
- Permite controlar explícitamente el flujo de ejecución.
- Incorpora mecanismos de checkpoints.
- Facilita la implementación de Human-in-the-Loop.

**Alternativa considerada:**

Implementar la coordinación mediante funciones Python y estructuras condicionales sin utilizar un framework de grafos.

**Resultado:**

Se ha desarrollado un grafo funcional con un supervisor, dos especialistas y un nodo de revisión humana.

### DT02 — Separación de responsabilidades

**Decisión:**

Dividir el sistema en un supervisor y dos agentes especializados:

- Agente documental.
- Agente de servicios.

**Justificación:**

La separación permite reducir el acoplamiento entre componentes, facilitar las pruebas y asignar responsabilidades concretas a cada especialista.

El agente documental recupera información normativa y económica.

El agente de servicios realiza consultas HTTP, cálculos deterministas y análisis multimodal.

**Resultado:**

Arquitectura modular con herramientas independientes y colaboración mediante el estado compartido.

### DT03 — Supervisor determinista

**Decisión:**

Implementar el enrutamiento del supervisor mediante reglas Python.

**Justificación:**

- Mayor previsibilidad.
- Menor consumo de llamadas al modelo generativo.
- Facilidad para reproducir y probar las decisiones.
- Restricción explícita de las operaciones disponibles.
- Reducción del riesgo de ejecuciones no controladas.

**Alternativa considerada:**

Utilizar un modelo de lenguaje para seleccionar dinámicamente el agente y las herramientas.

**Resultado:**

Supervisor capaz de identificar diferentes tipos de consultas y seleccionar el especialista correspondiente.

Durante el PB3 se mejoró la detección de solicitudes económicas y se incorporaron pruebas de regresión.

**Limitación:**

Las reglas deterministas pueden presentar dificultades ante preguntas ambiguas o formulaciones no contempladas.

### DT04 — Colaboración directa entre especialistas

**Decisión:**

Permitir que el agente documental transfiera información directamente al agente de servicios mediante el estado compartido.

**Justificación:**

El cálculo de presupuestos requiere recuperar previamente una tarifa documental y realizar posteriormente una operación económica determinista.

No resulta necesario retornar al supervisor después de cada operación.

**Resultado:**

Se ha implementado el siguiente flujo colaborativo:

```text
Supervisor
    ↓
Agente documental
    ↓
Agente de servicios
    ↓
Revisión humana
```

Esta decisión simplifica el grafo y reduce las iteraciones necesarias.

### DT05 — Simplificación del grafo inicial

**Decisión:**

Integrar la síntesis y el formateo de respuestas en los agentes especializados.

Sustituir el nodo `aplicar`, inicialmente previsto, por el nodo `revision_humana`.

**Justificación:**

El proyecto no realiza reservas, pagos ni modificaciones de sistemas externos.

La operación final consiste en aprobar o rechazar una respuesta propuesta.

**Resultado:**

El grafo definitivo contiene cuatro nodos principales:

- `supervisor`.
- `documental`.
- `servicios`.
- `revision_humana`.

---

## 3. Decisiones relacionadas con el sistema RAG

### DT06 — Utilización de PDF y Markdown

**Decisión:**

Construir una base de conocimiento específica mediante documentos PDF y Markdown.

**Documentos utilizados:**

| Documento | Contenido |
|---|---|
| `ordenanza_precios.pdf` | Información económica y tarifas |
| `reglamento_imd.pdf` | Normativa de instalaciones deportivas |
| `informacion_proyecto.md` | Información contextual del proyecto |

**Justificación:**

Los documentos PDF contienen información normativa y económica.

El documento Markdown proporciona información contextual sobre el sistema.

La combinación permite trabajar con dos formatos documentales y construir una base de conocimiento específica del dominio deportivo.

**Resultado:**

Tres documentos procesados y 350 fragmentos indexados.

**Limitación:**

La vigencia de la documentación normativa y económica no se ha verificado.

### DT07 — Fragmentación documental

**Decisión:**

Utilizar fragmentos de 1000 caracteres con un solapamiento de 200 caracteres.

**Justificación:**

El solapamiento permite conservar parte del contexto entre fragmentos consecutivos.

Esta configuración busca equilibrar el tamaño del contexto, la recuperación de información y el coste de procesamiento.

**Limitaciones:**

- Las tablas económicas pueden perder parte de su estructura durante la extracción y fragmentación.
- No se ha realizado una optimización sistemática de los parámetros de fragmentación.

### DT08 — Embeddings multilingües

**Decisión inicial (PB2):**

Utilizar el modelo local:

`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

**Justificación inicial:**

- Compatibilidad con consultas en español.
- Generación local de embeddings.
- Independencia de una API externa de embeddings.
- Representaciones vectoriales de 384 dimensiones.
- Integración con Sentence Transformers y ChromaDB.

**Problema identificado:**

La utilización de Sentence Transformers y PyTorch incrementaba el consumo de recursos y el tamaño de la imagen Docker.

**Evolución durante el PB3:**

Se sustituyó el modelo local por embeddings remotos de Google Gemini.

La configuración definitiva se desarrolla en DT29.

**Contrapartida:**

La reducción de dependencias locales implica una mayor dependencia de la conectividad y disponibilidad de servicios externos.

### DT09 — ChromaDB persistente

**Decisión:**

Utilizar ChromaDB como base de datos vectorial persistente.

**Justificación:**

- Integración con Python.
- Almacenamiento de embeddings y documentos.
- Conservación de metadatos.
- Recuperación mediante similitud vectorial.
- Persistencia local entre ejecuciones.

**Resultado:**

Colección `deportesevilla`, almacenada en `data/chroma/`.

Durante el PB2 se realizó una regeneración limpia del índice, obteniendo 350 fragmentos.

Las 16 pruebas posteriores de indexación y recuperación fueron superadas en 16,45 segundos.

**Evolución durante el PB3:**

El índice preconstruido pasó a formar parte del repositorio y de la imagen Docker.

Esta decisión se desarrolla en DT32.

**Limitación:**

La actualización mediante operaciones de upsert no elimina necesariamente fragmentos obsoletos. Para realizar una reconstrucción limpia debe apartarse previamente el índice anterior.

### DT10 — Recuperación híbrida

**Problema identificado:**

La recuperación exclusivamente semántica no siempre localizaba correctamente determinadas tarifas deportivas.

En particular, las consultas relacionadas con el código AS6 requerían recuperar información específica presente en tablas de precios.

**Decisión:**

Combinar recuperación semántica y recuperación léxica.

**Implementación:**

- Embeddings para similitud semántica.
- BM25 para coincidencias léxicas.
- Reciprocal Rank Fusion (RRF) para combinar resultados.
- Priorización de términos deportivos.
- Selección configurable mediante top-k.

**Justificación:**

La recuperación léxica facilita la identificación de términos específicos, códigos y expresiones documentales.

La recuperación semántica permite identificar fragmentos relacionados con el significado de la consulta.

**Resultado:**

Se ha validado la recuperación de fragmentos que contienen la tarifa AS6.

**Limitaciones:**

- No se garantiza una recuperación óptima para todas las consultas.
- BM25 se construye durante las consultas.
- La bonificación de términos deportivos puede alterar el orden de relevancia.
- No se dispone de una evaluación sistemática de precisión y exhaustividad.

### DT11 — Trazabilidad documental

**Decisión:**

Conservar el documento y la página de cada fragmento.

**Justificación:**

El usuario debe poder consultar el origen de la información recuperada y revisar los resultados generados.

**Resultado:**

Las respuestas documentales incorporan fuentes recuperadas.

Los metadatos utilizan los campos `fuente` y `pagina`.

**Limitación:**

La presencia de fuentes recuperadas no garantiza que todas las afirmaciones del modelo estén correctamente respaldadas.

---

## 4. Decisiones relacionadas con inteligencia artificial

### DT12 — Utilización de Google Gemini

**Decisión:**

Utilizar Google Gemini para generación de texto y análisis multimodal.

Durante el PB3 se amplió su utilización a la generación remota de embeddings.

**Justificación:**

- Disponibilidad de generación de lenguaje natural.
- Capacidad de procesamiento de imágenes.
- Integración mediante Google Gen AI SDK.
- Posibilidad de utilizar un cliente común.
- Adecuación a las necesidades del proyecto educativo.

**Resultado:**

Consultas generativas documentales, análisis multimodal y embeddings remotos integrados en el sistema.

**Limitación:**

El funcionamiento depende de la disponibilidad del servicio, la conectividad, las cuotas y las condiciones de acceso de la cuenta.

### DT13 — Cliente centralizado y reintentos

**Decisión:**

Centralizar la configuración generativa de Gemini en `src/gemini_client.py`.

**Configuración documentada durante el desarrollo:**

| Parámetro | Valor |
|---|---|
| Modelo principal | `gemini-3.5-flash-lite` |
| Modelo alternativo | `gemini-3.1-flash-lite` |
| Intentos por modelo | 2 |
| Espera entre reintentos | 2 segundos |
| Tiempo de espera HTTP | 30000 milisegundos |
| Temperatura | 0,2 |

**Justificación:**

Reducir la duplicación de código y gestionar determinados errores temporales del servicio.

**Resultado:**

Cliente reutilizable y mecanismos de reintento implementados.

Durante las pruebas MLOps se observaron errores temporales de Gemini que pudieron gestionarse mediante reintentos.

**Limitación:**

El funcionamiento completo del modelo alternativo no ha sido validado mediante una prueba independiente.

### DT14 — Generación contextualizada

**Decisión:**

Proporcionar al modelo generativo los fragmentos recuperados mediante RAG.

Las instrucciones solicitan:

- Utilizar el contexto documental.
- Evitar afirmaciones sin respaldo.
- Identificar las fuentes.
- Reconocer información insuficiente.
- Diferenciar precios base y suplementos.
- Interpretar cuidadosamente las tablas económicas.

**Justificación:**

Reducir el riesgo de respuestas inventadas y mejorar la trazabilidad.

**Resultado:**

Generación de respuestas contextualizadas mediante documentación recuperada.

**Limitación:**

Las instrucciones no garantizan la ausencia de errores de interpretación o alucinaciones.

---

## 5. Decisiones relacionadas con las herramientas

### DT15 — Herramienta HTTP independiente del RAG

**Decisión:**

Consultar el Censo de Instalaciones Deportivas de Andalucía mediante su servicio de datos abiertos.

**Justificación:**

La información de instalaciones deportivas puede obtenerse directamente de una fuente externa estructurada.

Esto evita depender exclusivamente del corpus documental.

**Implementación:**

- Consultas mediante Requests.
- Filtrado por provincia y municipio.
- Búsqueda por términos deportivos.
- Agrupación de registros por instalación.
- Eliminación de espacios deportivos duplicados.
- Normalización de determinados términos.

**Resultado:**

Consultas funcionales de instalaciones deportivas de Sevilla.

**Limitación:**

El censo puede incluir instalaciones públicas y privadas.

No garantiza disponibilidad, horarios, titularidad ni acceso público.

### DT16 — Fallback HTTP controlado

**Decisión:**

Devolver una respuesta local controlada cuando el servicio externo no está disponible.

**Justificación:**

Es preferible informar de la imposibilidad de recuperar información antes que inventar resultados.

**Casos contemplados:**

- Errores de conexión.
- Tiempos de espera agotados.
- Errores HTTP.
- Respuestas JSON inválidas.

**Resultado:**

El grafo puede finalizar de forma controlada ante determinados fallos del servicio externo.

**Limitación:**

No existe una fuente alternativa de datos ni una copia local del censo.

### DT17 — Sustitución de la herramienta `hora_actual`

**Decisión:**

Sustituir la herramienta determinista inicialmente prevista, `hora_actual`, por una calculadora económica.

**Justificación:**

La calculadora proporciona una utilidad más directamente relacionada con las necesidades del proyecto.

Además, permite demostrar colaboración real entre agentes.

**Resultado:**

Herramienta auxiliar determinista integrada en el cálculo de presupuestos deportivos.

### DT18 — Cálculo monetario mediante Decimal

**Decisión:**

Utilizar `Decimal` en lugar de operaciones monetarias con números de coma flotante.

**Justificación:**

- Mayor control de la precisión monetaria.
- Redondeo explícito.
- Validación de importes.
- Resultados reproducibles.
- Independencia del razonamiento aritmético del LLM.

**Resultado:**

Calculadora determinista con pruebas unitarias de operaciones válidas y entradas incorrectas.

### DT19 — Recuperación estructurada de tarifas

**Problema identificado:**

El modelo generativo podía interpretar incorrectamente determinadas columnas de las tablas económicas.

**Decisión:**

Recuperar la tarifa AS6 mediante el sistema documental y extraer sus valores mediante código Python.

**Justificación:**

Separar la recuperación de precios de su interpretación generativa y del cálculo económico.

**Resultado:**

El agente documental proporciona una tarifa estructurada al agente de servicios.

El cálculo se realiza mediante código determinista.

**Limitaciones:**

- Implementación específica para la tarifa AS6.
- Dependencia de la estructura del documento.
- Vigencia actual de la ordenanza no verificada.
- No se comprueban automáticamente todas las cabeceras de las tablas.
- No se aplican descuentos ni bonificaciones.

### DT20 — Validación de presupuestos

**Decisión:**

Validar los parámetros antes de calcular el presupuesto.

**Parámetros y restricciones:**

- Duración.
- Modalidad.
- Iluminación.
- Duración mínima.
- Duración máxima.
- Bloques de facturación.

**Justificación:**

Evitar cálculos con parámetros incompletos o incompatibles con las condiciones documentadas.

**Resultados:**

| Duración | Sin iluminación | Con iluminación |
|---|---:|---:|
| 60 minutos | 5,00 € | 8,00 € |
| 90 minutos | 7,50 € | 12,00 € |
| 120 minutos | 10,00 € | 16,00 € |

Estos importes corresponden a la documentación de 2021.

No constituyen una confirmación de los precios actuales.

### DT21 — Análisis multimodal

**Decisión:**

Implementar una herramienta de imagen a texto mediante Gemini.

**Validaciones:**

- Existencia del archivo.
- Extensión admitida.
- Tamaño máximo de 10 MB.
- Pregunta no vacía.

**Formatos admitidos:**

- JPG.
- JPEG.
- PNG.
- WEBP.

**Justificación:**

Permitir consultas sobre elementos deportivos visibles en imágenes y demostrar la integración multimodal.

**Resultado:**

Herramienta multimodal integrada en el núcleo del sistema.

**Limitaciones:**

- No certifica el estado de conservación, seguridad o cumplimiento normativo de las instalaciones.
- La validación de extensión no garantiza que el contenido binario sea una imagen válida.
- El contrato HTTP definitivo está orientado a consultas textuales.
- No se ha validado una funcionalidad de subida de imágenes mediante el frontend HTTP definitivo.

---

## 6. Control de ejecución y supervisión humana

### DT22 — Límites de ejecución mediante Python

**Decisión:**

Establecer un límite explícito de iteraciones:

```python
MAX_ITERACIONES = 4
```

Complementarlo mediante la configuración:

```python
recursion_limit = 10
```

**Justificación:**

El control de ejecución debe depender de código Python y no únicamente de instrucciones al modelo generativo.

**Resultado:**

Se ha validado la finalización controlada al alcanzar el límite de iteraciones.

Las cuatro pruebas correspondientes de `test_graph.py` comprueban el límite en supervisor, documental, servicios y colaboración entre especialistas.

Se verifica el estado `limite_alcanzado`, cuatro iteraciones, fuentes vacías y ausencia de interrupción humana.

**Limitaciones:**

- El contador no representa todas las llamadas internas a herramientas o servicios externos.
- El agotamiento del límite de recursión no dispone de una prueba específica.

### DT23 — Restricción de herramientas

**Decisión:**

Mantener las llamadas explícitas e incorporar una allowlist centralizada por agente en `src/seguridad.py`, con validación previa a la ejecución.

**Justificación:**

El enrutamiento determinista limita las operaciones disponibles, pero no sustituye una comprobación explícita de permisos en Python.

La autorización no debe depender del modelo generativo.

**Implementación:**

| Agente | Herramientas autorizadas |
|---|---|
| Supervisor | `extraer_parametros_presupuesto` |
| Documental | `consultar_documentos`, `consultar_tarifa_padel` |
| Servicios | `consultar_instalaciones`, `calcular_presupuesto_padel`, `analizar_imagen` |

Se utilizan los siguientes mecanismos:

- `MappingProxyType` y `frozenset` para proteger la configuración frente a modificaciones directas.
- `herramienta_permitida()` para comprobar permisos.
- `validar_herramienta()` para registrar autorizaciones o lanzar `HerramientaNoAutorizada`.
- `ejecutar_herramienta()` para validar antes de invocar la función.

Las seis llamadas explícitas de `src/graph.py` utilizan este mecanismo.

Ante una denegación, el grafo devuelve el estado `herramienta_no_autorizada`, vacía las fuentes y el presupuesto del resultado y finaliza sin revisión humana.

**Resultado histórico:**

- 17 pruebas del módulo de seguridad superadas.
- 7 pruebas de ejecución e integración superadas.
- Regresión completa de 168 pruebas superadas durante el PB2.

El criterio CA05 queda validado para los casos evaluados.

**Limitaciones:**

La prueba integrada simula una denegación en la ruta documental y no verifica individualmente las seis rutas de bloqueo.

El mecanismo confía en la asociación explícita entre nombre y función establecida por el código del grafo.

No constituye un sandbox general de Python ni un sistema completo de autorización de usuarios.

### DT24 — Interrupciones dinámicas de LangGraph

**Decisión:**

Utilizar `interrupt()` en el nodo `revision_humana`.

Reanudar la ejecución mediante:

```python
Command(resume=decision)
```

**Justificación:**

Permitir que el usuario revise una respuesta propuesta antes de finalizar la ejecución.

**Resultado:**

La aprobación y el rechazo se han implementado en las modalidades de ejecución compatibles.

Durante el PB3 se incorporó la gestión de revisiones mediante FastAPI y Streamlit como cliente HTTP.

La decisión humana no depende del modelo generativo.

### DT25 — Tratamiento del rechazo

**Decisión:**

Cuando se rechaza una propuesta:

- Establecer `aprobado` en `False`.
- Establecer `estado_revision` en `rechazada`.
- Sustituir la respuesta final.
- Eliminar las fuentes del resultado final.
- Vaciar el presupuesto del resultado final.

**Justificación:**

Evitar que una respuesta rechazada se presente como resultado aprobado.

**Limitaciones:**

- El rechazo no elimina todos los checkpoints históricos.
- No existe un ciclo de corrección de la misma propuesta dentro de la misma ejecución.
- La propuesta provisional puede ser visible antes de su aprobación.

### DT26 — Gestión del estado y persistencia de checkpoints

**Decisión inicial (PB2):**

Utilizar MemorySaver para conservar el estado durante las interrupciones.

Asignar un identificador `thread_id` independiente a cada ejecución.

**Justificación:**

- Facilitar la reanudación del grafo.
- Conservar los resultados obtenidos.
- Evitar repetir herramientas al reanudar.
- Separar ejecuciones independientes.

**Evolución durante el PB3:**

Mantener MemorySaver en las modalidades de ejecución local compatibles e incorporar PostgresSaver en la API REST.

Los checkpoints de LangGraph se almacenan en PostgreSQL.

La tabla `human_reviews` permite gestionar las revisiones humanas pendientes.

**Resultado:**

Se ha validado la conservación del estado durante la revisión humana y la recuperación de una revisión pendiente después de reiniciar Docker local.

**Limitaciones:**

- MemorySaver continúa siendo temporal en las modalidades que lo utilizan.
- El historial persistente no implica memoria contextual acumulativa automática.
- No se garantiza la recuperación ante cualquier fallo inesperado.
- La recuperación de una revisión pendiente tras un redespliegue remoto no ha quedado plenamente verificada.

---

## 7. Decisiones técnicas del Project Break 3

### DT27 — Exposición del sistema mediante FastAPI

**Decisión:**

Incorporar una API REST como punto de acceso al sistema multiagente.

**Justificación:**

- Separar la lógica de negocio de las interfaces de usuario.
- Facilitar la integración con clientes externos.
- Definir un contrato HTTP común.
- Centralizar la validación y los mecanismos de seguridad.
- Facilitar el despliegue remoto.

**Resultado:**

| Método | Endpoint | Funcionalidad |
|---|---|---|
| GET | `/health` | Comprobación del servicio y PostgreSQL |
| GET | `/docs` | Documentación interactiva Swagger |
| POST | `/ask` | Ejecución de consultas |
| POST | `/approve` | Aprobación o rechazo humano |
| GET | `/threads/{thread_id}/messages` | Recuperación del historial |

La API utiliza modelos Pydantic para validar las entradas y estructurar las respuestas.

El contrato detallado se encuentra en `specs/05_contrato_api_mlops.md`.

### DT28 — Separación del frontend y backend

**Decisión:**

Convertir Streamlit en un cliente HTTP independiente.

**Justificación:**

Evitar la ejecución directa del grafo desde la interfaz gráfica y centralizar la lógica de negocio en el backend.

**Implementación:**

El frontend se encuentra en:

`front/streamlit_app.py`

La dirección del backend se configura mediante la variable de entorno `API_BASE_URL`.

**Resultado:**

Streamlit permite realizar consultas, mostrar respuestas, gestionar revisiones humanas y consultar el historial mediante la API.

Se ha validado su ejecución local conectada mediante HTTPS al backend desplegado en Render.

### DT29 — Migración a embeddings remotos

**Problema identificado:**

Las dependencias de Sentence Transformers y PyTorch incrementaban considerablemente el tamaño de la imagen Docker.

**Decisión:**

Sustituir los embeddings locales por embeddings remotos de Google Gemini.

**Configuración definitiva:**

| Parámetro | Valor |
|---|---|
| Modelo de embeddings configurado | `gemini-embedding-001` |
| Dimensiones | 384 |
| Normalización | L2 |
| Distancia vectorial | Coseno |
| Base de datos vectorial | ChromaDB |
| Colección | `deportesevilla` |
| Fragmentos | 350 |

**Justificación:**

Reducir las dependencias de aprendizaje automático local y facilitar el despliegue en entornos con recursos limitados.

**Resultado:**

| Versión | Tamaño aproximado de imagen Docker |
|---|---:|
| PyTorch original | 3,82 GB |
| Gemini v1 | 1,50 GB |
| Gemini v2 | 1,51 GB |

La versión definitiva incorpora persistencia de checkpoints y revisiones humanas.

La reducción aproximada del tamaño de la imagen respecto a la versión original es del 60,5 %.

**Contrapartidas:**

- Dependencia de la conectividad.
- Dependencia de las cuotas de Gemini.
- Posible variabilidad de la latencia.
- Dependencia de la disponibilidad del proveedor externo.

### DT30 — Persistencia PostgreSQL

**Decisión:**

Incorporar PostgreSQL para almacenar el historial de conversaciones y el estado de las revisiones humanas.

**Justificación:**

Evitar que la información gestionada mediante la API dependa exclusivamente de la memoria del proceso.

**Resultado:**

- Historial persistente identificado mediante `thread_id`.
- Recuperación de mensajes mediante la API.
- Gestión persistente de revisiones humanas.
- Conservación de los turnos finalizados entre ejecuciones del servicio.

**Limitación:**

El almacenamiento del historial no implica que el modelo utilice automáticamente todos los mensajes anteriores como contexto conversacional.

### DT31 — Persistencia de checkpoints mediante PostgresSaver

**Decisión:**

Sustituir MemorySaver por PostgresSaver en las ejecuciones gestionadas por la API.

**Justificación:**

Permitir la conservación de checkpoints después de reiniciar el servicio.

**Implementación:**

- PostgresSaver.
- Tabla `human_reviews`.
- Identificación de conversaciones mediante `thread_id`.
- Finalización transaccional del turno.
- Control de revisiones activas.
- Restricción de revisiones activas duplicadas mediante un índice único parcial.

La finalización de cada turno registra los mensajes y el estado de revisión dentro de una transacción.

**Resultado:**

Se ha validado la recuperación de una revisión pendiente después de reiniciar Docker local.

La aprobación posterior finalizó correctamente y almacenó dos mensajes sin duplicados.

Una segunda solicitud de aprobación de la misma revisión recibió HTTP 404.

**Limitaciones:**

- No se garantiza la recuperación ante cualquier fallo inesperado.
- Un fallo durante la generación inicial puede dejar una revisión en estado de ejecución.
- No se ha realizado una validación exhaustiva con múltiples procesos.
- La recuperación de una revisión pendiente tras un redespliegue remoto no ha quedado plenamente verificada.

### DT32 — Distribución del índice preconstruido

**Decisión:**

Versionar el índice ChromaDB e incorporarlo a la imagen Docker.

**Justificación:**

- Reducir el tiempo de despliegue.
- Evitar regenerar el índice durante cada construcción.
- Evitar llamadas de indexación a Gemini durante el build.
- Facilitar la distribución de una base documental previamente preparada.
- Mejorar la reproducibilidad.

El reducido tamaño del índice, aproximadamente 5,44 MiB, permite distribuirlo sin un incremento significativo del tamaño del repositorio.

**Resultado:**

Construcción Docker con un índice de 350 fragmentos disponible.

El manifiesto `data/rag_manifest.json` registra la configuración del índice y los hashes SHA-256 de los archivos correspondientes.

**Limitaciones:**

La comprobación dimensional no demuestra por sí sola la procedencia histórica del modelo utilizado para generar los embeddings.

La actualización del corpus requiere gestionar la reconstrucción y el versionado del índice.

### DT33 — Control de concurrencia y seguridad HTTP

**Decisión:**

Limitar la ejecución simultánea del agente a una petición activa por proceso.

Incorporar autenticación mediante clave API, limitación de peticiones y control de tiempos de ejecución.

**Justificación:**

Proteger el servicio y reducir el riesgo de saturación en entornos con recursos limitados.

**Implementación:**

- Autenticación mediante clave API.
- Comparación segura de claves.
- Validación de entradas.
- Rate limiting.
- Timeout de ejecución.
- Exclusión de ejecuciones simultáneas.
- Configuración de CORS mediante variables de entorno.
- Reducción de la exposición de parámetros sensibles en los registros HTTP.

**Resultado:**

La prueba de tres solicitudes concurrentes produjo una respuesta HTTP 200 y dos respuestas HTTP 503, de acuerdo con el mecanismo de exclusión.

**Limitaciones:**

Este resultado no constituye una medición de rendimiento concurrente ni demuestra escalabilidad mediante múltiples procesos.

La autenticación mediante parámetros de consulta presenta riesgos de exposición en historiales y herramientas externas.

No existe un sistema avanzado de gestión de usuarios ni autorización individual sobre los historiales.

### DT34 — Despliegue mediante Docker y Render

**Decisión:**

Desplegar FastAPI mediante un Web Service Docker y una base de datos PostgreSQL en Render.

**Justificación:**

- Validar la ejecución remota del sistema.
- Facilitar la reproducción del entorno.
- Evitar la dependencia del ordenador del desarrollador.
- Evaluar la arquitectura en un entorno de recursos limitados.
- Evitar la contratación de infraestructura de pago durante la validación.

**Resultado:**

Backend desplegado mediante los planes gratuitos de Render.

Streamlit permanece en ejecución local y se comunica con la API mediante HTTPS.

**Limitaciones:**

- Arranques en frío tras períodos de inactividad.
- Recursos de ejecución limitados.
- Dependencia de servicios externos.
- Caducidad de PostgreSQL gratuito el 15 de enero de 2027.

---

## 8. Arquitectura definitiva

La arquitectura final separa la presentación, la exposición HTTP, la lógica multiagente, las herramientas especializadas y la persistencia.

```mermaid
flowchart TD
    U[Usuario] --> ST[Streamlit local]
    ST -->|HTTPS| API[FastAPI en Render]
    API --> SEC[Seguridad y control de ejecución]
    SEC --> S[Supervisor LangGraph]

    CLI[CLI local] --> S

    S --> D[Agente documental]
    S --> A[Agente de servicios]

    D --> RAG[RAG híbrido]
    RAG --> CH[ChromaDB]
    RAG --> G[Google Gemini]

    D -->|Tarifa recuperada| A

    A --> HTTP[Servicio HTTP de instalaciones]
    A --> CALC[Calculadora determinista]
    A --> V[Herramienta multimodal]

    D --> H[Revisión humana]
    A --> H

    H --> F[Resultado final]

    API --> PG[(PostgreSQL)]
    H -. Checkpoints de la API .-> PG
```

### 8.1. Responsabilidades de los componentes

| Componente | Responsabilidad |
|---|---|
| Streamlit | Interfaz gráfica y gestión de sesión |
| FastAPI | Exposición del contrato HTTP |
| Seguridad HTTP | Autenticación y control de ejecución |
| Supervisor | Clasificación y enrutamiento |
| Agente documental | Recuperación de información normativa y económica |
| Agente de servicios | Consultas HTTP, cálculos y visión |
| ChromaDB | Almacenamiento y recuperación vectorial |
| Gemini | Generación, embeddings y visión |
| PostgreSQL | Historial, revisiones y checkpoints de la API |
| Revisión humana | Aprobación o rechazo de propuestas |

La interfaz gráfica no ejecuta directamente el grafo.

Las modalidades locales compatibles conservan la ejecución directa y MemorySaver.

---

## 9. Evidencias Human-in-the-Loop

### 9.1. Caso 1 — Presupuesto aprobado

**Consulta:**

> Calcula el presupuesto para alquilar una pista de pádel durante dos horas con iluminación.

**Flujo:**

1. El supervisor identifica la solicitud.
2. El agente documental recupera la tarifa AS6.
3. El agente de servicios calcula el presupuesto.
4. El grafo se interrumpe.
5. El usuario aprueba la respuesta.
6. El grafo finaliza.

**Resultado económico:**

| Concepto | Valor |
|---|---:|
| Duración | 120 minutos |
| Bloques de facturación | 4 |
| Precio base por bloque | 2,50 € |
| Suplemento por bloque | 1,50 € |
| Total por bloque | 4,00 € |
| Presupuesto total | 16,00 € |

**Estado final validado:**

```python
aprobado = True
estado_revision = "aprobada"
iteraciones = 3
```

La respuesta y las fuentes se conservan.

### 9.2. Caso 2 — Presupuesto rechazado

**Consulta:**

> Calcula el presupuesto para alquilar una pista de pádel durante una hora con iluminación.

**Flujo:**

1. El supervisor identifica la solicitud.
2. El agente documental recupera la tarifa.
3. El agente de servicios calcula un presupuesto de 8,00 €.
4. El grafo se interrumpe.
5. El usuario rechaza la propuesta.
6. El grafo finaliza sin aprobar el resultado.

**Estado final validado:**

```python
aprobado = False
estado_revision = "rechazada"
fuentes = []
presupuesto = {}
```

**Respuesta final:**

> La respuesta ha sido rechazada por el revisor humano.

### 9.3. Evidencias automatizadas

Los mecanismos de revisión humana se comprueban mediante archivos de pruebas como:

- `test_hitl.py`.
- `test_graph_hitl.py`.
- `test_graph_vision.py`.
- `test_graph_calculadora.py`.

Se han validado interrupciones, aprobaciones, rechazos, aislamiento de ejecuciones y conservación del estado.

También se ha comprobado que la reanudación no repite la consulta RAG en el caso simulado evaluado.

Los casos anteriores resumen ejecuciones realizadas durante el desarrollo y no constituyen transcripciones literales completas de las salidas de terminal.

### 9.4. Validación de trazabilidad (CA08)

En una ejecución real de CLI del presupuesto de pádel de 120 minutos con iluminación se observaron las siguientes trazas:

- Identificación de la consulta por el supervisor.
- Autorización de la extracción de parámetros.
- Selección del agente documental.
- Recuperación de la tarifa AS6.
- Transferencia al agente de servicios.
- Autorización de la calculadora.
- Validación de la respuesta.
- Espera de revisión.
- Aprobación humana.

El resultado fue de 16,00 €, con fuentes de la ordenanza en la página 10 y del reglamento en la página 19.

La respuesta incorporó una advertencia sobre la vigencia no verificada de los precios.

Se observaron tres iteraciones.

El mensaje de espera reapareció al reanudar el nodo.

CA08 queda validado mediante trazas de consola, sin auditoría estructurada persistente.

### 9.5. Recuperación HITL tras reiniciar Docker

Durante el PB3 se realizó una prueba de persistencia utilizando la API y PostgreSQL.

**Procedimiento:**

1. Crear una consulta de presupuesto con aprobación manual.
2. Comprobar que la revisión permanece pendiente.
3. Reiniciar el contenedor Docker.
4. Recuperar la ejecución pendiente.
5. Aprobar la propuesta.
6. Consultar el historial persistente.
7. Intentar aprobar nuevamente la misma revisión.

**Resultados:**

| Comprobación | Resultado |
|---|---|
| Revisión pendiente antes del reinicio | Correcta |
| Reinicio del contenedor | Correcto |
| Recuperación del checkpoint | Correcta |
| Aprobación posterior | HTTP 200 |
| Presupuesto final | 16,00 € |
| Mensajes almacenados | 2 |
| Duplicados observados | 0 |
| Segunda aprobación | HTTP 404 |

Los registros posteriores al reinicio mostraron la reanudación del nodo de revisión humana.

Esta prueba acredita la recuperación de una revisión pendiente después de reiniciar el contenedor local.

No acredita por sí sola la recuperación ante cualquier tipo de fallo o redespliegue remoto.

---

## 10. Problemas encontrados y soluciones aplicadas

### INC01 — Recuperación insuficiente de tarifas

**Problema:**

La búsqueda semántica no recuperaba siempre los fragmentos específicos de la tarifa AS6.

**Solución:**

Incorporación de BM25, fusión RRF y priorización de términos deportivos.

**Resultado:**

Recuperación validada de los fragmentos necesarios para el cálculo de presupuestos de pádel.

### INC02 — Interpretación de tablas económicas

**Problema:**

El modelo generativo podía confundir precios base, suplementos y unidades de facturación.

**Solución:**

Mejora de las instrucciones de generación y extracción estructurada de la tarifa AS6.

**Resultado:**

Separación entre recuperación documental y cálculo económico determinista.

### INC03 — Errores temporales del servicio generativo

**Problema:**

Posibles errores temporales durante las llamadas a Gemini.

**Solución:**

Reintentos limitados, tiempos de espera y configuración de un modelo alternativo.

**Resultado:**

Mecanismos de gestión de errores implementados.

Durante las pruebas MLOps se recuperaron errores temporales mediante reintentos.

La activación completa del modelo alternativo queda pendiente de validación específica.

### INC04 — Reconocimiento del formato WEBP

**Problema:**

La detección automática del tipo MIME mediante `mimetypes` no reconocía correctamente WEBP en el entorno Windows utilizado.

**Solución:**

Definir explícitamente la correspondencia entre extensiones y tipos MIME.

**Resultado:**

Validación satisfactoria de las pruebas de formatos de imagen.

### INC05 — Vigilancia de archivos en Streamlit

**Problema:**

Durante el PB2 se observaron incompatibilidades relacionadas con la vigilancia automática de archivos y las librerías de aprendizaje automático.

**Solución inicial:**

Desactivar la vigilancia automática mediante el parámetro `--server.fileWatcherType none`.

**Evolución durante el PB3:**

Separar la interfaz gráfica del backend.

El comando de ejecución definitivo es:

```powershell
python -m streamlit run front/streamlit_app.py
```

**Resultado:**

Streamlit funciona como cliente HTTP independiente de FastAPI.

### INC06 — Recopilación incompleta de pruebas

**Problema:**

Dos archivos de pruebas contenían comprobaciones ejecutadas directamente, en lugar de funciones reconocidas individualmente por pytest.

Inicialmente se recopilaban 121 pruebas.

**Solución:**

Adaptar las comprobaciones a funciones de prueba independientes y conservar los casos originales.

**Archivos afectados:**

- `test_parametros_presupuesto.py`.
- `test_presupuesto.py`.

**Resultado:**

144 pruebas recopiladas y superadas.

### INC07 — Instalación incompleta de dependencias

**Problema:**

La primera ejecución de pruebas en el entorno virtual independiente produjo errores de importación.

**Solución:**

Completar correctamente la instalación desde `requirements.txt`.

**Resultado:**

144 pruebas superadas en el entorno independiente.

### INC08 — Visualización de caracteres

**Problema:**

PowerShell mostraba incorrectamente algunos caracteres acentuados de los documentos Markdown.

**Solución:**

Leer los archivos especificando UTF-8:

```powershell
Get-Content README.md -Encoding UTF8
```

**Resultado:**

Visualización correcta de los documentos durante las revisiones posteriores.

### INC09 — Error de importación del módulo de seguridad

**Problema:**

La compilación sintáctica era correcta, pero pytest no podía importar `ejecutar_herramienta` desde `src/seguridad.py` porque la función no estaba presente en el archivo guardado.

**Solución:**

Comprobar el contenido real mediante PowerShell y añadir la función al módulo correspondiente.

**Resultado:**

La importación dejó de fallar y las cuatro pruebas de `test_graph.py` se superaron.

### INC10 — Sustitución accidental del archivo de pruebas

**Problema:**

`test_seguridad.py` contenía el código del módulo de seguridad en lugar de las funciones de prueba.

Pytest recopiló únicamente cuatro pruebas del grafo, en vez de las 21 esperadas.

**Solución:**

Restaurar las 17 pruebas de seguridad en el archivo correspondiente, conservando separado el código de producción en `src/seguridad.py`.

**Resultado:**

21 pruebas conjuntas superadas, seguidas de siete nuevas pruebas de integración y una regresión completa de 168 pruebas superadas.

### INC11 — Tamaño excesivo de la imagen Docker

**Problema:**

La versión basada en PyTorch alcanzaba aproximadamente 3,82 GB de tamaño de imagen.

Esta configuración dificultaba el despliegue en entornos de recursos limitados.

**Solución:**

Migrar a embeddings remotos de Gemini y eliminar las dependencias locales de aprendizaje automático que dejaron de ser necesarias.

**Resultado:**

Imagen definitiva de aproximadamente 1,51 GB, con una reducción del 60,5 %.

### INC12 — Clasificación incorrecta de consultas económicas

**Problema:**

Determinadas preguntas formuladas como consultas de precio no se identificaban correctamente como solicitudes de presupuesto.

**Solución:**

Mejorar las reglas de detección de intención económica del supervisor e incorporar pruebas de regresión.

**Resultado:**

Mejora del enrutamiento de las consultas de presupuesto en los casos evaluados.

### INC13 — Pérdida de revisiones pendientes tras reiniciar

**Problema:**

MemorySaver no permite conservar checkpoints después de finalizar el proceso.

La persistencia del historial no era suficiente para recuperar una revisión humana pendiente.

**Solución:**

Incorporar PostgresSaver y la tabla `human_reviews`.

**Resultado:**

Recuperación de revisiones pendientes tras reiniciar Docker local y finalización transaccional del turno.

### INC14 — Regeneración del índice durante el despliegue

**Problema:**

La regeneración del índice durante cada construcción podía incrementar el tiempo de despliegue y requerir llamadas adicionales a Gemini.

**Solución:**

Versionar el índice preconstruido e incorporar un manifiesto de configuración e integridad.

**Resultado:**

Construcción Docker con el índice de 350 fragmentos disponible sin necesidad de regenerarlo durante el build.

### INC15 — Error de arranque en Render

**Problema:**

El primer intento de despliegue no pudo completar el arranque debido a la ausencia de la variable `DATABASE_URL`.

**Solución:**

Configurar correctamente las variables de entorno del servicio web en Render.

**Resultado:**

FastAPI completó el arranque y estableció correctamente la conexión con PostgreSQL, sin necesidad de modificar el código de la aplicación.

### INC16 — Exposición accidental de credenciales

**Problema:**

Durante la configuración del despliegue remoto se mostraron credenciales en evidencias de configuración.

**Medida requerida:**

Renovar las credenciales afectadas y actualizar las variables de entorno correspondientes.

**Estado:**

Pendiente de ejecución.

La exposición se documenta expresamente y no se presenta como una incidencia completamente resuelta.

---

## 11. Estrategia de pruebas

Se ha utilizado pytest como framework de pruebas automatizadas.

La estrategia combina:

- Pruebas unitarias.
- Pruebas de integración.
- Pruebas con servicios reales.
- Pruebas con servicios simulados.
- Validación de entradas incorrectas.
- Simulación de errores externos.
- Validación manual de interfaces.
- Pruebas de persistencia.
- Validación de despliegue.

Las simulaciones permiten comprobar escenarios de error sin depender de que el servicio externo falle realmente durante la ejecución.

Las pruebas reales permiten comprobar la integración con documentos, ChromaDB, Gemini y PostgreSQL.

### 11.1. Evolución de resultados

| Fase | Pruebas superadas |
|---|---:|
| Implementación inicial del PB2 | 144 |
| Integración de seguridad | 168 |
| Integración MLOps | 198 |
| Persistencia HITL definitiva | 200 |

La evolución refleja la incorporación progresiva de funcionalidades y pruebas de regresión.

Los resultados históricos no deben sumarse al total definitivo.

### 11.2. Validación histórica en dos entornos

| Entorno | Resultado | Tiempo |
|---|---|---:|
| Entorno original | 144 passed | 34,69 s |
| Entorno independiente | 144 passed | 64,99 s |
| Entorno original tras CA05 | 168 passed | No comunicado |

Las dos primeras ejecuciones corresponden a la versión anterior a la integración definitiva de CA05.

La versión final de 200 pruebas no se ha repetido íntegramente en un clon independiente.

### 11.3. Validación histórica de indexación

Tras regenerar el índice documental durante el PB2, se ejecutó:

```powershell
python -m pytest test_indice_tarifas.py tests/test_retrieve.py -v
```

**Resultado:**

16 pruebas superadas en 16,45 segundos.

Se verificaron los tres documentos, ambos formatos, metadatos, fragmentos no vacíos, tarifa AS6, límite de reserva y recuperación.

Estas 16 pruebas formaban parte de la batería existente y no constituyen pruebas adicionales.

### 11.4. Validación final MLOps

La última regresión completa obtuvo el siguiente resultado:

```text
200 passed, 1 warning in 32.18s
```

| Indicador | Resultado |
|---|---:|
| Pruebas superadas | 200 |
| Pruebas fallidas | 0 |
| Advertencias | 1 |
| Tiempo total | 32,18 s |
| Porcentaje de pruebas ejecutadas superadas | 100 % |

La advertencia corresponde a una deprecación relacionada con una dependencia de telemetría.

La validación se realizó habilitando las pruebas con servicios reales mediante:

```powershell
$env:RUN_REAL_TESTS = "1"

python -m pytest -v
```

Se utilizó una base de datos PostgreSQL aislada para pruebas.

Las pruebas que requieren servicios reales necesitan las credenciales correspondientes y conexión a Internet.

No debe utilizarse la base de datos de producción para ejecutar pruebas que puedan modificar o eliminar información.

### 11.5. Interpretación de los resultados

Las 200 pruebas superadas acreditan el funcionamiento de los escenarios incluidos en la batería ejecutada.

No implican:

- Cobertura del código del 100 %.
- Ausencia de errores en todos los escenarios.
- Disponibilidad permanente de servicios externos.
- Cumplimiento íntegro de todos los criterios originales.
- Seguridad exhaustiva del sistema.
- Garantías de rendimiento en producción.

---

## 12. Reproducibilidad y MLOps

### 12.1. Gestión de dependencias

El proyecto utiliza `requirements.txt` para gestionar las dependencias directas mediante versiones fijadas.

La compatibilidad se ha comprobado mediante:

```powershell
python -m pip check
```

Se ha validado la instalación de dependencias en un entorno virtual independiente durante el PB2 y la construcción de la imagen Docker durante el PB3.

La construcción remota realizada en Render también completó correctamente la instalación de dependencias.

La versión de Python utilizada durante la validación local fue Python 3.10.11.

**Limitación:**

No todas las dependencias transitivas están completamente fijadas.

### 12.2. Gestión de modelos

El sistema utiliza:

- Un modelo remoto de embeddings.
- Un modelo generativo principal.
- Un modelo generativo alternativo configurado.

La configuración generativa se centraliza en `src/gemini_client.py`.

La configuración definitiva de embeddings utiliza `gemini-embedding-001`, con 384 dimensiones y normalización L2.

No existe un registro independiente de modelos ni un sistema automatizado de versionado.

La comprobación dimensional del índice no demuestra por sí sola la procedencia histórica del modelo utilizado para generar los embeddings.

### 12.3. Gestión de datos y versionado del índice

Los documentos originales se almacenan en `data/raw/`.

Durante el PB2, el índice vectorial se generaba localmente y permanecía excluido del repositorio.

Durante el PB3 se decidió incorporar el índice ChromaDB preconstruido a Git debido a su reducido tamaño y a la necesidad de facilitar construcciones reproducibles.

El manifiesto del índice se encuentra en:

`data/rag_manifest.json`

Este manifiesto registra la configuración y los hashes SHA-256 correspondientes.

Los dos PDF proceden de fuentes oficiales según la información aportada durante el desarrollo.

Sus condiciones particulares de redistribución no se han verificado.

La vigencia de la documentación normativa y económica debe comprobarse antes de utilizar el sistema fuera del contexto educativo.

### 12.4. Control de versiones

El proyecto utiliza Git y GitHub para gestionar el código, las especificaciones, las decisiones técnicas y las evidencias de validación.

La estrategia inicialmente definida contempla:

- `main`: versión estable.
- `develop`: rama de integración.
- `feature/*`: desarrollo de funcionalidades independientes.

La evolución MLOps se ha desarrollado y publicado en la rama:

`feature/low-memory-deployment`

Repositorio:

https://github.com/alegogasolutions/deportesevilla-mlops

### 12.5. Trazabilidad de commits relevantes

| Commit | Descripción |
|---|---|
| `1d5c02c` | Migración a embeddings Gemini y optimización Docker |
| `13c26c6` | Mejora de detección de presupuestos y pruebas de regresión |
| `b363d9c` | Persistencia de revisiones y checkpoints en PostgreSQL |
| `ad0683b` | Incorporación del índice RAG preconstruido |
| `3d3c266` | Documentación del despliegue optimizado y persistencia HITL |
| `574d3b4` | Evidencias de Render y Streamlit |
| `d56b7d3` | Registro del cierre de validación del despliegue |

Estos commits representan hitos relevantes del desarrollo y no constituyen un inventario completo del historial de Git.

### 12.6. Seguridad de credenciales

Las credenciales se configuran mediante variables de entorno.

Los mecanismos de exclusión del repositorio contemplan:

- Archivos de configuración con secretos.
- Entornos virtuales.
- Cachés de Python.
- Cachés de pruebas.
- Imágenes aportadas por los usuarios.

El índice vectorial preconstruido constituye una excepción deliberada a la política inicial de exclusión de datos generados.

El archivo `.env.example` no debe contener credenciales privadas.

Durante el PB2 se realizó una revisión básica de archivos ignorados, patrones de claves de Google y rutas sensibles del historial de Git.

La revisión histórica no encontró coincidencias del patrón de clave Google utilizado ni archivos ignorados bajo seguimiento en aquel momento.

Esta revisión no constituye un escaneo exhaustivo de todos los secretos ni de todos los objetos del historial.

Durante la configuración del despliegue remoto se produjo una exposición de credenciales en las evidencias de configuración.

Su renovación permanece pendiente y debe realizarse antes de compartir el acceso al servicio.

### 12.7. Gestión de imágenes de prueba

El archivo `data/images/pista.jpeg` utilizado durante las pruebas multimodales permanece excluido de Git porque no se ha verificado su licencia.

Durante el desarrollo se confirmó su exclusión mediante `git check-ignore`.

Para reproducir las pruebas correspondientes debe aportarse una imagen propia o con permiso de uso.

### 12.8. Observabilidad

El sistema proporciona información sobre:

- Agente seleccionado.
- Tipo de consulta.
- Estado de las herramientas.
- Número de iteraciones.
- Fuentes recuperadas.
- Errores externos.
- Autorizaciones y bloqueos.
- Decisiones humanas.
- Arranque y disponibilidad del servicio HTTP.

Render proporciona acceso a los registros de construcción y ejecución del backend.

El endpoint `/health` permite comprobar el estado del servicio y la conexión PostgreSQL.

Los registros HTTP se han configurado para reducir la exposición de parámetros sensibles.

**Limitaciones:**

- No existe un sistema centralizado de monitorización avanzada.
- No se dispone de métricas exhaustivas de producción.
- No existe una auditoría estructurada y persistente de todas las llamadas a herramientas.

### 12.9. Integración y despliegue

La aplicación se empaqueta mediante Docker y se encuentra desplegada en Render.

Se ha comprobado la construcción Docker desde una copia limpia del repositorio.

También se han validado la construcción remota, el arranque del servicio, la conexión PostgreSQL, las consultas HTTP y el redespliegue manual.

No se ha realizado una nueva validación integral de la instalación manual desde un clon independiente.

### 12.10. Automatización pendiente

Las siguientes capacidades se consideran mejoras futuras:

- Integración continua automatizada.
- Despliegue continuo controlado mediante una estrategia formal.
- Monitorización avanzada de producción.
- Evaluación continua de la calidad del RAG.
- Pruebas exhaustivas de carga.
- Recuperación automatizada ante fallos.
- Gestión avanzada del ciclo de vida de modelos y checkpoints.

---

## 13. Evaluación de rendimiento y optimización

### 13.1. Comparación de imágenes Docker

| Versión | Tamaño aproximado | Características |
|---|---:|---|
| PyTorch original | 3,82 GB | Embeddings locales |
| Gemini v1 | 1,50 GB | Embeddings remotos |
| Gemini v2 | 1,51 GB | Embeddings remotos y persistencia HITL |

La reducción porcentual se calcula mediante:

```text
Reducción = (3,82 - 1,51) / 3,82 × 100
```

**Resultado aproximado: 60,5 %.**

La reducción corresponde al tamaño de la imagen Docker, no a una medición equivalente de reducción de memoria RAM.

### 13.2. Benchmark local

Se evaluaron las versiones Gemini v1 y Gemini v2 mediante seis consultas secuenciales.

| Indicador | Gemini v1 | Gemini v2 |
|---|---:|---:|
| Consultas correctas | 6/6 | 6/6 |
| Latencia media | 5,50 s | 7,98 s |
| Mediana | 4,04 s | 5,90 s |
| Memoria observada | 153,3 MiB | 151,4 MiB |

La versión final se evaluó con las siguientes restricciones locales:

| Recurso | Límite |
|---|---:|
| Memoria | 512 MiB |
| CPU | 0,1 CPU |

Para Gemini v2:

- Latencia mínima observada: 1,50 segundos.
- Latencia máxima observada: 18,98 segundos.
- Latencia media: 7,98 segundos.
- Memoria observada: 151,4 MiB.

No se observaron errores por agotamiento de memoria durante las pruebas.

Los errores temporales de Gemini se gestionaron mediante reintentos.

### 13.3. Validación de concurrencia

Se realizaron tres solicitudes concurrentes contra la versión definitiva.

| Resultado HTTP | Solicitudes |
|---|---:|
| HTTP 200 | 1 |
| HTTP 503 | 2 |

Las respuestas HTTP 503 fueron coherentes con el mecanismo de exclusión de ejecuciones simultáneas.

Esta prueba verifica el comportamiento del control de concurrencia en el escenario evaluado.

No constituye una prueba de rendimiento concurrente ni una demostración de capacidad para procesar múltiples consultas simultáneamente.

### 13.4. Interpretación de resultados

La migración a embeddings remotos permitió reducir significativamente el tamaño de la imagen Docker.

La versión Gemini v2 incorpora persistencia de checkpoints y revisiones humanas, manteniendo un consumo de memoria observado compatible con el límite establecido durante las pruebas locales.

La latencia media observada fue superior a la de Gemini v1.

El reducido número de consultas y la variabilidad de los servicios externos impiden atribuir esta diferencia exclusivamente a la incorporación de PostgreSQL.

Las mediciones de memoria corresponden a observaciones puntuales y no representan el consumo máximo.

Los resultados no constituyen una evaluación exhaustiva de carga ni permiten establecer garantías de rendimiento en producción.

---

## 14. Validación del despliegue remoto

### 14.1. Configuración del servicio

| Parámetro | Valor |
|---|---|
| Plataforma | Render |
| Servicio | `deportesevilla-api` |
| Runtime | Docker |
| Plan del servicio web | Free |
| Base de datos | PostgreSQL Free |
| Rama | `feature/low-memory-deployment` |
| Instancias | 1 |
| Procesos del servidor | 1 |
| Servidor ASGI | Uvicorn |
| Puerto asignado durante la validación | 10000 |
| Frontend | Streamlit local |
| Comunicación | HTTPS |
| Comprobación de salud | `/health` |

**API pública:**

https://deportesevilla-api.onrender.com

**Documentación interactiva:**

https://deportesevilla-api.onrender.com/docs

**Comprobación de salud:**

https://deportesevilla-api.onrender.com/health

### 14.2. Primer despliegue funcional

| Indicador | Resultado |
|---|---|
| Commit desplegado | `3d3c266` |
| Fecha | 16/12/2026 |
| Duración | 2 minutos y 2 segundos |
| Construcción Docker | Correcta |
| Instalación de dependencias | Correcta |
| Arranque de FastAPI | Correcto |
| Conexión PostgreSQL | Correcta |
| Estado | Live |

El primer intento había fallado por ausencia de la variable `DATABASE_URL`.

La incidencia se resolvió mediante la configuración de las variables de entorno del servicio web.

### 14.3. Validación funcional de la API

| Comprobación | Resultado |
|---|---|
| Construcción remota de Docker | Correcta |
| Índice RAG | 350 fragmentos |
| GET `/health` | Correcto |
| GET `/docs` | Accesible |
| POST `/ask` | HTTP 200 |
| Presupuesto de pádel | 16,00 € |
| Interrupción HITL | Correcta |
| POST `/approve` | HTTP 200 |
| Recuperación del historial | HTTP 200 |
| Mensajes recuperados | 2 |
| Duplicados observados | 0 |

La consulta económica recuperó la tarifa AS6 de la ordenanza indexada de 2021.

La respuesta incluyó referencias documentales y una advertencia sobre la vigencia no verificada de los precios.

### 14.4. Validación de Streamlit

El frontend se ejecutó localmente mediante:

```powershell
$env:API_BASE_URL = "https://deportesevilla-api.onrender.com"

python -m streamlit run front/streamlit_app.py
```

**Comprobaciones realizadas:**

- Conexión mediante HTTPS.
- Comunicación con FastAPI.
- Comprobación del estado del servicio y PostgreSQL.
- Ejecución de una consulta de presupuesto.
- Visualización de una propuesta pendiente.
- Gestión de la aprobación humana.
- Presentación del resultado económico.

**Resultado:**

Integración funcional del frontend local con el backend remoto.

La aprobación desde Streamlit quedó registrada en las evidencias del desarrollo, aunque no se conserva una transcripción HTTP independiente de dicha operación.

Streamlit no se ha desplegado como un segundo servicio público para evitar costes adicionales.

### 14.5. Redespliegue manual

El 16 de diciembre de 2026 se realizó un redespliegue manual mediante el panel de Render.

| Indicador | Resultado |
|---|---|
| Commit desplegado | `574d3b4` |
| Tipo de despliegue | Manual |
| Duración | 1 minuto y 4 segundos |
| Estado final | Live |
| Arranque de FastAPI | Correcto |
| Puerto asignado | 10000 |
| Procesos del servidor | 1 |

Posteriormente se recuperó el historial de la conversación:

`render-persistencia-final-001`

**Resultado:**

- HTTP 200.
- Dos mensajes recuperados.
- Sin duplicados observados.
- Presupuesto de 16,00 €.

### 14.6. Alcance de la validación de persistencia remota

No se dispone de evidencia suficiente para confirmar que la revisión humana de la conversación anterior se encontraba pendiente antes del redespliegue.

Por tanto:

| Comprobación | Estado |
|---|---|
| Redespliegue manual | Validado |
| Arranque posterior de FastAPI | Validado |
| Recuperación del historial mediante PostgreSQL | Validada |
| Recuperación HITL tras reinicio Docker local | Validada |
| Recuperación de una revisión pendiente tras redespliegue remoto | No plenamente verificada |

Esta distinción evita atribuir al despliegue remoto una comprobación que únicamente se ha demostrado de forma completa en el entorno Docker local.

### 14.7. Costes y restricciones del alojamiento

Durante la validación se utilizaron los planes gratuitos del servicio web y PostgreSQL de Render.

No se contrató infraestructura de pago.

El alojamiento gratuito puede suspender el servicio web durante períodos de inactividad.

La reactivación puede provocar demoras de 50 segundos o más en las primeras peticiones, según el aviso mostrado por la plataforma durante la validación.

La base de datos PostgreSQL gratuita tiene fecha de caducidad el 15 de enero de 2027.

Su continuidad requerirá gestionar la persistencia o exportación de los datos antes de dicha fecha.

No se garantiza que las condiciones de los servicios gratuitos permanezcan invariables.

---

## 15. Evaluación de criterios de aceptación

La evaluación detallada se encuentra en:

[SDD 04 — Criterios de aceptación](../specs/04_criterios_aceptacion.md)

Se han validado las funcionalidades principales del sistema mediante pruebas automatizadas y comprobaciones manuales.

Existen diferencias entre el diseño inicial y la implementación definitiva.

Algunas constituyen equivalencias funcionales y otras representan aspectos parcialmente satisfechos o pendientes de validación.

Estas diferencias se mantienen documentadas para garantizar la transparencia del proyecto.

### 15.1. Balance de los criterios originales

| Resultado | Criterios | Total |
|---|---|---:|
| Validado | CA02, CA03, CA04, CA05, CA06, CA08, CA11, CA12 | 8 |
| Equivalencia funcional | CA01, CA07, CA09 | 3 |
| Parcial | CA10 | 1 |
| Validación limitada | CA13 | 1 |
| Total | CA01–CA13 | 13 |

### 15.2. Observaciones relevantes

**CA01 — Indexación documental**

Equivalencia funcional por el uso de los metadatos `fuente` y `pagina` en lugar de `source`.

Se ha validado la regeneración local del índice y la construcción Docker con el índice preconstruido.

**CA03 — Abstención fuera del corpus**

Durante el PB2 se realizaron tres consultas manuales fuera del corpus:

- Capital de Japón.
- Abono de transporte de Madrid.
- Tarifa de pádel en 2050.

Las tres produjeron una abstención explícita utilizando recuperación real y Gemini.

Estas comprobaciones manuales no formaban parte de las 168 pruebas automatizadas de aquella fase.

El estado técnico `ok` no distingue necesariamente una abstención de una respuesta fundamentada.

La abstención universal no está garantizada.

**CA05 — Restricción de herramientas**

Validado mediante la allowlist Python, las 24 pruebas específicas de seguridad e integración y la regresión completa.

Se mantiene la limitación del bloqueo integrado simulado en la ruta documental.

**CA07 — Control de ejecución**

Equivalencia funcional mediante el límite explícito de cuatro iteraciones.

No se ha probado específicamente el agotamiento de `recursion_limit`.

**CA08 — Trazabilidad**

Validado mediante la ejecución colaborativa real de CLI.

No existe auditoría estructurada persistente.

**CA10 — Revisión humana**

Cumplimiento parcial.

Las pruebas verifican interrupción, payload, checkpoint, aprobación, rechazo, decisión inválida, aislamiento y reanudación sin repetir RAG.

No existe revisión iterativa de la misma propuesta rechazada.

El usuario puede iniciar una nueva consulta.

**CA11 — Conservación del estado**

La implementación definitiva incorpora persistencia PostgreSQL y PostgresSaver.

Se ha validado la recuperación HITL después de reiniciar Docker local.

La recuperación de una revisión pendiente tras un redespliegue remoto no ha quedado plenamente verificada.

**CA13 — Seguridad de credenciales**

Validación limitada mediante revisión de rutas sensibles, patrones de claves y mecanismos de seguridad HTTP.

No se ha realizado un escaneo exhaustivo de secretos.

La renovación de las credenciales expuestas permanece pendiente.

### 15.3. Evidencias adicionales del PB3

| Criterio | Evidencia adicional |
|---|---|
| CA01 | Índice preconstruido, manifiesto de integridad y construcción Docker reproducible |
| CA02 | Consulta remota fundamentada y presupuesto de 16,00 € |
| CA09 | Interrupción humana mediante FastAPI y Streamlit |
| CA10 | Aprobación y rechazo mediante la API |
| CA11 | Persistencia PostgreSQL y recuperación HITL tras reiniciar Docker local |
| CA12 | Integración de Streamlit mediante el contrato HTTP |
| CA13 | Autenticación HTTP y gestión de secretos mediante variables de entorno |

Las nuevas evidencias no eliminan automáticamente las limitaciones de los criterios originales.

---

## 16. Riesgos y limitaciones

| Riesgo | Medida aplicada | Limitación residual |
|---|---|---|
| Alucinaciones del LLM | RAG y revisión humana | Posibles errores generativos |
| Tarifas desactualizadas | Advertencia documental | Vigencia no verificada |
| Errores aritméticos | Decimal y cálculo Python | Alcance limitado a AS6 |
| Fallos HTTP | Timeout y fallback | Sin fuente alternativa |
| Fallos de Gemini | Reintentos y modelo alternativo | Dependencia externa |
| Ejecuciones descontroladas | Límites en Python | Recursión no probada específicamente |
| Herramientas no autorizadas | Allowlist centralizada | Sin aislamiento general de Python |
| Consultas ambiguas | Validación de parámetros | Interpretación limitada |
| Pérdida de estado | PostgresSaver y PostgreSQL | Recuperación ante fallos no exhaustiva |
| Duplicación de mensajes | Finalización transaccional | Validación limitada a los casos evaluados |
| Exposición de credenciales | Variables de entorno y autenticación | Renovación pendiente y auditoría no exhaustiva |
| Acceso a historiales | Autenticación mediante clave API | Sin autorización individual avanzada |
| Imágenes incorrectas | Validación de extensión y tamaño | Sin validación binaria completa |
| Consumo excesivo de memoria | Optimización de dependencias | Sin medición exhaustiva de picos |
| Concurrencia | Exclusión de ejecuciones simultáneas | Una ejecución activa por proceso |
| Indisponibilidad temporal | Gestión de errores y reintentos | Dependencia de servicios externos |
| Arranque en frío | Alojamiento gratuito en Render | Demora en las primeras peticiones |
| Pérdida de datos alojados | PostgreSQL persistente | Caducidad del plan gratuito |
| Revisión humana rechazada | Finalización controlada | Sin ciclo de corrección |
| Exposición de propuestas | Supervisión humana | Respuesta provisional visible antes de aprobar |
| Redistribución documental | Identificación de fuentes | Permisos particulares pendientes de verificar |

El proyecto mantiene un alcance exclusivamente educativo.

No se recomienda utilizar información personal o confidencial sin autorización, dado que las consultas y las imágenes analizadas pueden enviarse a servicios externos de inteligencia artificial.

---

## 17. Trabajo pendiente y mejoras futuras

### 17.1. Estado de cierre

El desarrollo funcional, la optimización MLOps, la integración de PostgreSQL, la construcción Docker y el despliegue remoto se consideran finalizados dentro del alcance evaluado.

El código y las evidencias de validación se han publicado en GitHub.

La revisión documental final consolida los resultados obtenidos durante el PB2 y el PB3.

### 17.2. Actuaciones pendientes

- Renovar las credenciales expuestas durante la configuración.
- Verificar las condiciones particulares de redistribución de los PDF oficiales.
- Gestionar la continuidad o exportación de los datos antes de la caducidad de PostgreSQL gratuito, prevista para el 15/01/2027.

Estas actuaciones permanecen pendientes y no se presentan como realizadas.

### 17.3. Validaciones no realizadas de forma exhaustiva

- Recuperación de una revisión HITL pendiente tras redespliegue remoto.
- Instalación manual integral desde un clon independiente de la versión final.
- Escaneo exhaustivo de secretos.
- Medición de cobertura del código.
- Medición de picos de memoria.
- Pruebas de carga sostenida.
- Ejecución mediante múltiples procesos.
- Agotamiento específico del límite de recursión.
- Recuperación ante todos los escenarios de fallo inesperado.
- Evaluación sistemática de la calidad y abstención del RAG.
- Validación independiente del modelo generativo alternativo.

Estas comprobaciones se documentan como limitaciones y no se presentan como pruebas superadas.

### 17.4. Mejoras técnicas futuras

- Ampliar las pruebas de bloqueo integrado a las seis rutas del grafo.
- Mejorar el enrutamiento y la interpretación de consultas.
- Incorporar nuevas modalidades deportivas y tarifas.
- Actualizar y verificar la documentación normativa.
- Incorporar fuentes alternativas para servicios externos.
- Implementar autenticación mediante cabeceras HTTP.
- Incorporar gestión avanzada de usuarios.
- Implementar trazas estructuradas y auditoría persistente.
- Permitir la corrección iterativa de propuestas rechazadas.
- Mejorar la recuperación ante fallos y la gestión de checkpoints.
- Incorporar memoria contextual conversacional controlada.
- Evaluar cuantitativamente la calidad del sistema RAG.
- Automatizar las pruebas mediante integración continua.
- Incorporar monitorización avanzada de producción.
- Evaluar estrategias de escalabilidad y concurrencia.

Estas mejoras quedan fuera del alcance de la implementación validada para la presente entrega.

---

## 18. Balance final del proyecto

| Indicador | Resultado final |
|---|---|
| Desarrollo multiagente | Finalizado |
| Supervisor determinista | Implementado |
| Sistema RAG híbrido | Funcional |
| Fragmentos documentales | 350 |
| Dimensiones de embeddings | 384 |
| Calculadora determinista | Validada |
| Herramienta HTTP | Validada en los casos evaluados |
| Herramienta multimodal | Implementada en el núcleo |
| Seguridad por agente | Validada en los casos evaluados |
| Pruebas automatizadas superadas | 200 |
| Pruebas fallidas | 0 |
| Advertencias | 1 |
| Tiempo de regresión | 32,18 segundos |
| Tamaño de imagen Docker | 1,51 GB |
| Reducción del tamaño de imagen | 60,5 % |
| Consultas secuenciales correctas | 6/6 |
| Latencia media local | 7,98 segundos |
| Memoria observada en Docker local | 151,4 MiB |
| Persistencia PostgreSQL | Validada |
| Recuperación HITL tras reinicio local | Validada |
| Recuperación HITL pendiente tras redespliegue remoto | No plenamente verificada |
| API REST en Render | Validada |
| Streamlit mediante HTTPS | Validado |
| Redespliegue manual | Validado |
| Publicación en GitHub | Completada |

La finalización funcional no implica que el sistema esté preparado para un entorno de producción con requisitos elevados de disponibilidad, seguridad o escalabilidad.

---

## 19. Documentación relacionada

- [README del proyecto](../README.md)
- [SDD 01 — Producto](../specs/01_producto.md)
- [SDD 02 — Requisitos](../specs/02_requisitos.md)
- [SDD 03 — Arquitectura](../specs/03_arquitectura.md)
- [SDD 04 — Criterios de aceptación](../specs/04_criterios_aceptacion.md)
- [SDD 05 — Contrato HTTP MLOps](../specs/05_contrato_api_mlops.md)
- [Repositorio GitHub](https://github.com/alegogasolutions/deportesevilla-mlops)
- [API desplegada en Render](https://deportesevilla-api.onrender.com)
- [Documentación interactiva Swagger](https://deportesevilla-api.onrender.com/docs)

### 19.1. Fuentes de información

- [Instituto Municipal de Deportes de Sevilla](https://imd.sevilla.org/)
- [Censo de Instalaciones Deportivas de Andalucía](https://www.juntadeandalucia.es/datosabiertos/portal/dataset/censo-de-instalaciones-deportivas)

Las fuentes documentales y los servicios externos deben consultarse directamente para confirmar la vigencia y exactitud de la información.

---

## 20. Conclusiones

DeporteSevilla AI demuestra la integración de una arquitectura multiagente con recuperación documental, servicios HTTP, operaciones deterministas, visión multimodal y supervisión humana.

Durante el Project Break 2 se desarrollaron las capacidades funcionales del sistema, la colaboración entre agentes, los mecanismos de autorización de herramientas y la recuperación híbrida de información.

El Project Break 3 ha ampliado esta implementación mediante prácticas de ingeniería de software y MLOps orientadas a la reproducibilidad, la persistencia, la optimización de recursos y el despliegue.

Las decisiones adoptadas buscan equilibrar:

- Funcionalidad.
- Modularidad.
- Seguridad.
- Control de ejecución.
- Trazabilidad.
- Reproducibilidad.
- Robustez.
- Eficiencia de recursos.
- Facilidad de mantenimiento.

La colaboración entre agentes permite recuperar información documental y utilizarla en operaciones económicas deterministas, evitando delegar los cálculos monetarios al modelo generativo.

La migración de embeddings locales a embeddings remotos de Gemini permitió reducir aproximadamente un 60,5 % el tamaño de la imagen Docker, pasando de 3,82 GB a 1,51 GB.

La incorporación de PostgreSQL y PostgresSaver permite conservar el historial y los checkpoints de la API.

Se ha validado la recuperación de revisiones humanas pendientes después de reiniciar Docker local.

La batería de pruebas automatizadas ha evolucionado desde las 144 pruebas originales hasta las 200 pruebas superadas en la versión definitiva, sin fallos y con una advertencia de deprecación.

El despliegue en Render demuestra la viabilidad funcional de la arquitectura en un entorno de recursos limitados.

La integración de Streamlit mediante HTTPS confirma la separación entre la interfaz de usuario y la lógica de negocio.

Los resultados obtenidos acreditan el funcionamiento de los escenarios evaluados, pero no garantizan una cobertura completa, una disponibilidad permanente ni el cumplimiento íntegro de todos los criterios originales.

Las limitaciones pendientes se mantienen documentadas para garantizar la transparencia y facilitar futuras ampliaciones.

En conclusión, el proyecto alcanza una implementación funcional que integra inteligencia artificial generativa, sistemas multiagente y prácticas MLOps dentro del alcance académico definido.

**Se considera finalizada la fase de desarrollo, optimización MLOps y despliegue funcional de DeporteSevilla AI dentro del alcance evaluado.**

DeporteSevilla AI mantiene una finalidad exclusivamente educativa. No realiza reservas reales ni operaciones económicas y no sustituye los servicios oficiales de información del Ayuntamiento de Sevilla.