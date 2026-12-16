# SDD 03 — Arquitectura (v2.1)

## 1. Introducción

DeporteSevilla AI utiliza una arquitectura modular multiagente
implementada mediante LangGraph.

El sistema combina agentes especializados, recuperación documental,
herramientas deterministas, servicios externos, inteligencia artificial
generativa y supervisión humana.

La arquitectura definitiva evoluciona respecto al diseño inicial
para adaptarse a las necesidades identificadas durante el desarrollo
y la validación del proyecto.

## 2. Arquitectura general

El sistema se organiza en cinco capas:

1. Interfaces de usuario.
2. Orquestación multiagente.
3. Herramientas especializadas.
4. Datos y servicios externos.
5. Supervisión humana.

La autorización de herramientas es un control transversal
implementado en Python, no un nodo adicional del grafo.

```mermaid
flowchart TD
    CLI[CLI] --> S[Supervisor]
    UI[Streamlit] --> S

    S --> D[Agente documental]
    S --> A[Agente de servicios]

    S -. Validación .-> SEC[seguridad.py]
    D -. Validación .-> SEC
    A -. Validación .-> SEC

    S --> P[Extracción de parámetros]
    D --> R[RAG]
    D --> T[Extracción de tarifas]

    A --> HTTP[Herramienta HTTP]
    A --> C[Calculadora determinista]
    A --> V[Visión multimodal]

    R --> CH[ChromaDB]
    R --> G[Gemini]
    T --> CH

    HTTP --> API[API Junta de Andalucía]
    V --> G

    T -. Tarifa recuperada .-> C
```

Las interfaces utilizan el mismo grafo y el mismo contrato
de estado, evitando duplicar la lógica de negocio.

## 3. Arquitectura multiagente

Archivo principal:

`src/graph.py`

El grafo se construye mediante StateGraph de LangGraph.

Está compuesto por cuatro nodos principales:

- supervisor
- documental
- servicios
- revision_humana

Los nodos se conectan mediante transiciones condicionales
que determinan el flujo de ejecución.

### 3.1. Supervisor

El supervisor es el punto de entrada del grafo.

Responsabilidades:

- Recibir la consulta.
- Identificar el tipo de operación.
- Seleccionar el especialista correspondiente.
- Validar los parámetros iniciales.
- Controlar el número de iteraciones.
- Finalizar consultas inválidas.

El enrutamiento se realiza mediante reglas deterministas
implementadas en Python.

El modelo generativo no selecciona arbitrariamente
las herramientas disponibles.

La extracción de parámetros del supervisor y las llamadas
de ambos especialistas pasan por ejecutar_herramienta(),
que comprueba los permisos antes de invocar la función.

### 3.2. Agente documental

Especialista encargado de la recuperación de información
procedente de la base de conocimiento.

Responsabilidades:

- Ejecutar consultas RAG.
- Recuperar fragmentos relevantes.
- Generar respuestas contextualizadas.
- Identificar documentos y páginas.
- Extraer tarifas documentales.
- Transferir información estructurada al agente de servicios.

Herramientas principales:

- consultar_documentos
- consultar_tarifa_padel

### 3.3. Agente de servicios

Especialista encargado de operaciones externas,
deterministas y multimodales.

Responsabilidades:

- Consultar instalaciones deportivas.
- Procesar resultados de servicios HTTP.
- Calcular presupuestos.
- Analizar imágenes deportivas.
- Gestionar errores de herramientas.
- Formatear los resultados.

Herramientas principales:

- consultar_instalaciones
- calcular_presupuesto_padel
- analizar_imagen

### 3.4. Nodo de revisión humana

Responsabilidades:

- Interrumpir la ejecución del grafo.
- Presentar la respuesta propuesta.
- Solicitar una decisión humana.
- Reanudar la ejecución.
- Aplicar la aprobación o el rechazo.
- Finalizar el flujo.

La decisión de aprobación no corresponde al modelo generativo.

## 4. Grafo de ejecución

```mermaid
flowchart TD
    START([START]) --> S[supervisor]

    S -->|Documental o presupuesto| D[documental]
    S -->|Instalaciones o imagen| A[servicios]
    S -->|Error, límite o bloqueo| ENDNODE([END])

    D -->|Tarifa recuperada| A
    D -->|Consulta documental correcta| H[revision_humana]
    D -->|Error, límite o bloqueo| ENDNODE

    A -->|Resultado correcto| H
    A -->|Error, límite o bloqueo| ENDNODE

    H --> I[Interrupción]
    I --> J{Decisión humana}

    J -->|aprobar| OK[Respuesta aprobada]
    J -->|rechazar u otra decisión| NO[Respuesta rechazada]

    OK --> ENDNODE
    NO --> ENDNODE
```

El flujo permite que los especialistas colaboren directamente
sin necesidad de retornar al supervisor después de cada operación.

La síntesis y el formateo de las respuestas se integran
en los especialistas.

No existen nodos independientes denominados sintetizar
o aplicar en la implementación definitiva.

## 5. Contrato de estado

Archivo:

`src/state.py`

El estado compartido se define mediante TypedDict
y la clase EstadoAgentes.

| Campo | Tipo | Finalidad |
|---|---|---|
| pregunta | str | Consulta del usuario |
| agente_actual | Literal | Especialista seleccionado |
| respuesta | str | Respuesta propuesta o final |
| fuentes | list[dict] | Referencias documentales |
| estado_herramienta | str | Resultado técnico de la operación |
| iteraciones | int | Contador de iteraciones |
| ruta_imagen | str | Ruta opcional de una imagen |
| aprobado | bool | Decisión humana |
| estado_revision | Literal | Estado de revisión |
| tipo_consulta | Literal | Tipo de operación |
| tarifa | dict | Tarifa documental recuperada |
| duracion_minutos | int | Duración solicitada |
| modalidad | str | Entrenamiento o competición |
| iluminacion | bool | Necesidad de iluminación |
| presupuesto | dict | Resultado económico estructurado |

Los campos específicos de determinadas operaciones
se declaran mediante NotRequired.

Los tipos de consulta contemplados son:

- documental
- instalaciones
- presupuesto
- vision

El estado compartido permite transmitir resultados
entre los diferentes nodos del grafo.

## 6. Arquitectura RAG

El sistema RAG se divide en dos procesos principales:

- Indexación documental.
- Recuperación y generación de respuestas.

### 6.1. Indexación documental

```mermaid
flowchart TD
    A[PDF y Markdown] --> B[load.py]
    B --> C[chunk.py]
    C --> D[embed.py]
    D --> E[index.py]
    E --> F[(ChromaDB)]
```

Componentes:

| Módulo | Responsabilidad |
|---|---|
| load.py | Carga y extracción documental |
| chunk.py | Fragmentación de documentos |
| embed.py | Generación de embeddings |
| index.py | Almacenamiento vectorial persistente |

Configuración:

- Formatos: PDF y Markdown.
- Tamaño de fragmento: 1000 caracteres.
- Solapamiento: 200 caracteres.
- Dimensión de embeddings: 384.
- Base de datos: ChromaDB.
- Métrica vectorial: coseno.
- Colección: deportesevilla.

Modelo de embeddings:

`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

La base documental validada contiene 350 fragmentos.

### 6.2. Recuperación híbrida

Archivo:

`src/retrieve.py`

```mermaid
flowchart TD
    Q[Consulta] --> E[Embedding de consulta]
    Q --> T[Tokenización]

    E --> S[Búsqueda semántica]
    T --> L[Búsqueda BM25]

    S --> R[Fusión RRF]
    L --> R

    R --> P[Prioridad de términos deportivos]
    P --> K[Selección top-k]
    K --> C[Contexto recuperado]
```

El sistema combina recuperación semántica y léxica.

La fusión de resultados utiliza Reciprocal Rank Fusion
con una constante k de 60.

Adicionalmente, se aplica una bonificación a los fragmentos
que contienen términos deportivos prioritarios.

La herramienta RAG solicita ocho resultados mediante top-k.

### 6.3. Generación de respuestas

Archivos:

- src/generate.py
- src/gemini_client.py
- src/tools/rag_ask.py

Los fragmentos recuperados se incorporan al contexto
enviado al modelo generativo.

Las instrucciones de generación buscan:

- Utilizar información documental.
- Evitar afirmaciones sin respaldo.
- Identificar fuentes.
- Interpretar correctamente las tablas económicas.
- Diferenciar precios base y suplementos.
- Advertir sobre información insuficiente.

Si no se recuperan documentos, la herramienta devuelve
una respuesta de abstención.

Las referencias recuperadas no constituyen una garantía
automática de exactitud de la respuesta generada.

## 7. Arquitectura de herramientas

### 7.1. Inventario de herramientas principales

| Herramienta | Agente | Tecnología |
|---|---|---|
| RAG | Documental | ChromaDB, BM25 y Gemini |
| HTTP | Servicios | Requests y API REST |
| Calculadora | Servicios | Python y Decimal |
| Visión | Servicios | Gemini multimodal |

Existen módulos auxiliares para la extracción de tarifas,
la interpretación de parámetros y el cálculo de presupuestos.

Las seis llamadas directas a herramientas desde el grafo
se autorizan mediante src/seguridad.py (véase sección 9.3).

### 7.2. Herramienta documental

Archivo:

`src/tools/rag_ask.py`

Entrada:

- Pregunta del usuario.

Salida:

- Respuesta generada.
- Fuentes recuperadas.
- Estado de la herramienta.

Utiliza el sistema RAG para responder consultas
sobre la documentación indexada.

### 7.3. Herramienta HTTP

Archivos:

- src/tools/http_client.py
- src/tools/instalaciones.py

Fuente externa:

Censo de Instalaciones Deportivas de Andalucía.

Endpoint:

https://www.juntadeandalucia.es/datosabiertos/portal/api/3/action/datastore_search

Identificador del recurso:

`8e8e1b8f-6626-4a0b-93f8-9c99c4340797`

La herramienta realiza consultas HTTP independientes del RAG.

El procesamiento incluye:

- Filtrado por provincia y municipio.
- Búsqueda mediante términos deportivos.
- Agrupación por código de instalación.
- Eliminación de espacios deportivos duplicados.
- Normalización de determinados términos.
- Control de tiempos de espera.
- Gestión de errores HTTP y JSON.

Ante un fallo del servicio, se devuelve una respuesta
local de respaldo que informa de la indisponibilidad.

El fallback no proporciona datos de una fuente alternativa.

### 7.4. Herramienta determinista

Archivos:

- src/tools/calculadora.py
- src/tools/tarifas.py
- src/tools/presupuesto.py
- src/tools/parametros_presupuesto.py

La herramienta calcula presupuestos de alquiler
de pistas de pádel mediante la tarifa AS6.

El precio se recupera de la documentación indexada
y las operaciones económicas se realizan mediante Decimal.

Se comprueban:

- Duración.
- Modalidad.
- Iluminación.
- Importes.
- Bloques de facturación.
- Duración mínima y máxima.

El cálculo no depende de la capacidad aritmética
del modelo generativo.

### 7.5. Herramienta multimodal

Archivo:

`src/tools/vision.py`

La herramienta recibe una pregunta y una ruta de imagen.

Valida:

- Existencia del archivo.
- Extensión permitida.
- Tamaño máximo.
- Pregunta no vacía.

Formatos permitidos:

- image/jpeg
- image/png
- image/webp

Tamaño máximo: 10 MB.

La imagen se envía al modelo multimodal mediante
el SDK de Google Gen AI.

La herramienta devuelve una descripción textual
y el estado de la operación.

## 8. Colaboración entre agentes

El cálculo de presupuestos constituye el principal
caso de colaboración entre especialistas.

```mermaid
sequenceDiagram
    participant U as Usuario
    participant S as Supervisor
    participant D as Documental
    participant R as RAG
    participant A as Servicios
    participant C as Calculadora
    participant H as Revisión humana

    U->>S: Solicitud de presupuesto
    S->>S: Validar permiso y extraer parámetros
    S->>D: Solicitar tarifa AS6
    D->>D: Validar permiso de consultar_tarifa_padel
    D->>R: Recuperar documentación
    R-->>D: Fragmentos y fuentes
    D->>D: Extraer tarifa estructurada
    D->>A: Tarifa mediante estado compartido
    A->>A: Validar permiso de calcular_presupuesto_padel
    A->>C: Calcular presupuesto
    C-->>A: Resultado económico
    A->>H: Respuesta propuesta
    H-->>U: Solicitar aprobación
    U->>H: Aprobar o rechazar
    H-->>U: Resultado final
```

Ejemplo:

Solicitud de alquiler de una pista de pádel
durante dos horas con iluminación.

Parámetros:

- Duración: 120 minutos.
- Modalidad: entrenamiento.
- Iluminación: sí.

Tarifa recuperada:

- Unidad de facturación: 30 minutos.
- Precio base: 2,50 euros.
- Suplemento de iluminación: 1,50 euros.

Operación determinista:

    Bloques = 120 / 30 = 4

    Precio por bloque = 2,50 + 1,50 = 4,00 euros

    Presupuesto = 4 × 4,00 = 16,00 euros

El resultado se somete a revisión humana.

Los importes proceden de la ordenanza de 2021
y su vigencia actual no está verificada.

## 9. Control de ejecución

### 9.1. Límite de iteraciones

El límite se establece mediante una constante Python:

```python
MAX_ITERACIONES = 4
```

El supervisor y los agentes especializados comprueban
el contador antes de ejecutar sus operaciones.

Cuando se alcanza el límite, se devuelve un estado
de finalización controlada.

El contador representa las ejecuciones del supervisor
y los especialistas, no todas las llamadas internas
a herramientas o servicios externos.

### 9.2. Límite de recursión

Las interfaces establecen adicionalmente:

```python
recursion_limit = 10
```

Este mecanismo complementa el control de iteraciones
implementado en el grafo.

### 9.3. Restricción de herramientas

Archivo: `src/seguridad.py`.

La allowlist centralizada `HERRAMIENTAS_PERMITIDAS` utiliza
`MappingProxyType` y conjuntos `frozenset` para impedir
modificaciones directas de la tabla y sus permisos.

| Agente | Herramientas autorizadas |
|---|---|
| supervisor | `extraer_parametros_presupuesto` |
| documental | `consultar_documentos`, `consultar_tarifa_padel` |
| servicios | `consultar_instalaciones`, `calcular_presupuesto_padel`, `analizar_imagen` |

Funciones y excepción:

- `herramienta_permitida`: comprueba la pertenencia a la allowlist.
- `validar_herramienta`: registra la autorización o lanza `HerramientaNoAutorizada`.
- `ejecutar_herramienta`: valida antes de invocar la función con sus argumentos.
- `HerramientaNoAutorizada`: excepción derivada de `PermissionError`.

Los agentes y herramientas desconocidos se deniegan por defecto.
Las seis llamadas directas de `src/graph.py` utilizan el mecanismo.

```mermaid
flowchart TD
    A[Agente solicita herramienta] --> B[ejecutar_herramienta]
    B --> C{Permiso en allowlist}
    C -->|Sí| D[Ejecutar función]
    C -->|No| E[HerramientaNoAutorizada]
    E --> F[bloqueo_herramienta]
    F --> G([END sin revisión humana])
```

Ante una denegación, el grafo captura la excepción y devuelve
`estado_herramienta = "herramienta_no_autorizada"`, un mensaje
de error, fuentes y presupuesto vacíos e incrementa las iteraciones.
Si el bloqueo ocurre en el supervisor, establece `agente_actual`
en `ninguno`. La ejecución finaliza sin solicitar aprobación humana.

La asociación entre nombre y función se establece explícitamente
en el código del grafo. El mecanismo confía en esa asociación:
no verifica la identidad del callable ni constituye un sandbox
para código arbitrario o para llamadas internas de las herramientas.

### 9.4. Trazabilidad

La ejecución conserva información relativa a:

- Agente seleccionado.
- Tipo de consulta.
- Número de iteraciones.
- Estado de las herramientas.
- Fuentes documentales.
- Resultados económicos.
- Decisión humana.

También existen mensajes de ejecución y diagnóstico, incluidos
los mensajes de autorización y bloqueo de herramientas por agente.

No se dispone de un sistema persistente de auditoría
estructurada de todas las llamadas.

## 10. Cliente de inteligencia artificial

Archivo:

`src/gemini_client.py`

El cliente centraliza la comunicación con Google Gemini.

Configuración implementada:

- Modelo principal: gemini-3.5-flash-lite.
- Modelo alternativo: gemini-3.1-flash-lite.
- Dos intentos por modelo.
- Espera entre reintentos: 2 segundos.
- Tiempo de espera HTTP: 30000 milisegundos.
- Temperatura de generación: 0.2.

Los mecanismos de reintento contemplan determinados
errores temporales del servicio.

La disponibilidad del modelo alternativo depende
del servicio y de la cuenta utilizada.

Su funcionamiento como mecanismo completo de respaldo
no ha sido validado de forma independiente.

## 11. Human-in-the-Loop

La implementación utiliza las interrupciones dinámicas
de LangGraph.

El nodo revision_humana invoca:

```python
interrupt(...)
```

La interrupción proporciona información sobre:

- Pregunta.
- Agente.
- Respuesta propuesta.
- Fuentes recuperadas.
- Solicitud de aprobación.

La ejecución se reanuda mediante:

```python
Command(resume=decision)
```

### 11.1. Aprobación

Cuando la decisión es aprobar:

- aprobado se establece en True.
- estado_revision se establece en aprobada.
- Se conserva la respuesta propuesta.
- Se conservan las fuentes.
- Finaliza la ejecución.

### 11.2. Rechazo

Cuando la decisión no es aprobar:

- aprobado se establece en False.
- estado_revision se establece en rechazada.
- Se sustituye la respuesta final.
- Se eliminan las fuentes del resultado final.
- Se vacía el presupuesto del resultado final.
- Finaliza la ejecución.

El rechazo no implica la eliminación de todos
los checkpoints históricos ni de la propuesta
previamente mostrada al usuario.

### 11.3. Condiciones de revisión

Las operaciones con estado técnico correcto
se someten a revisión humana.

Los errores, las consultas inválidas y los límites
alcanzados pueden finalizar directamente.

La aprobación humana no garantiza por sí sola
la exactitud factual de la información.

## 12. Persistencia y gestión de memoria

La arquitectura distingue dos modalidades de ejecución:

- **Ejecución local:** utiliza MemorySaver para conservar los checkpoints durante la vida del proceso.
- **Ejecución mediante API:** utiliza PostgresSaver para almacenar de forma persistente los checkpoints de LangGraph en PostgreSQL.

Cada conversación dispone de un identificador `thread_id`, que permite:

- Identificar y separar conversaciones.
- Conservar el estado durante una interrupción.
- Recuperar los checkpoints asociados.
- Reanudar una ejecución pendiente de revisión humana.
- Consultar el historial de mensajes.

PostgreSQL almacena el historial de conversaciones y las revisiones humanas pendientes mediante la tabla `human_reviews`.

La finalización de un turno registra los mensajes del usuario y del asistente, junto con el estado de la revisión, dentro de una transacción.

La recuperación de revisiones pendientes tras reiniciar el contenedor Docker se ha validado experimentalmente.

El historial persistente no implica que el modelo utilice automáticamente todos los mensajes anteriores como contexto conversacional.

La recuperación de una revisión pendiente tras un redespliegue remoto en Render no ha quedado plenamente verificada.

## 13. Interfaces de usuario

### 13.1. CLI

Archivo:

`cli_agentes.py`

Responsabilidades:

- Recibir consultas.
- Recibir rutas opcionales de imágenes.
- Inicializar el estado.
- Invocar el grafo.
- Detectar interrupciones.
- Mostrar respuestas y fuentes.
- Solicitar aprobación o rechazo.
- Reanudar la ejecución.

### 13.2. Streamlit

Archivo:

`front/streamlit_app.py`

Responsabilidades:

- Proporcionar una interfaz gráfica para el usuario.
- Recibir consultas.
- Gestionar el estado de sesión y el identificador de conversación.
- Comunicarse con FastAPI mediante peticiones HTTP.
- Mostrar las respuestas y sus fuentes documentales.
- Gestionar la aprobación o el rechazo de propuestas.
- Consultar el historial persistente de mensajes.

La interfaz no ejecuta directamente el grafo multiagente.

La lógica de negocio permanece en el backend, dentro de los agentes y herramientas del directorio `src/`.

La URL del backend se configura mediante la variable de entorno `API_BASE_URL`.

En el despliegue final, Streamlit se ejecuta localmente y se comunica mediante HTTPS con la API alojada en Render.

### 13.3. API REST

Archivo:

`app.py`

FastAPI proporciona una interfaz HTTP para ejecutar el sistema multiagente, gestionar las revisiones humanas y consultar el historial persistente.

Endpoints disponibles:

| Método | Ruta | Funcionalidad |
|---|---|---|
| GET | `/health` | Comprobación del servicio y PostgreSQL |
| GET | `/docs` | Documentación interactiva Swagger |
| POST | `/ask` | Ejecución de consultas |
| POST | `/approve` | Aprobación o rechazo humano |
| GET | `/threads/{thread_id}/messages` | Recuperación del historial |

Las operaciones protegidas requieren una clave API.

### 13.4. Despliegue

El backend se empaqueta mediante Docker y se encuentra desplegado en Render.

La arquitectura utiliza:

- Una instancia de FastAPI.
- Un proceso servidor Uvicorn.
- PostgreSQL para la persistencia.
- Google Gemini para generación y embeddings remotos.
- ChromaDB con un índice documental preconstruido de 350 fragmentos.

El servicio web y la base de datos utilizan los planes gratuitos de Render.

API pública: https://deportesevilla-api.onrender.com

Documentación interactiva: https://deportesevilla-api.onrender.com/docs

## 14. Evolución respecto a la arquitectura inicial

| Elemento | Diseño inicial | Implementación definitiva |
|---|---|---|
| Supervisor | Retorno de especialistas al supervisor | Enrutamiento inicial y transiciones condicionales |
| Especialista documental | RAG | RAG y tarifas |
| Especialista instalaciones | Instalaciones y visión | Agente de servicios |
| Herramienta determinista | hora_actual | Calculadora económica |
| Síntesis | Nodo independiente | Integrada en especialistas |
| Aplicación | Nodo aplicar | Nodo revision_humana |
| Interrupción | interrupt_before | interrupt() |
| Aprobación | done | aprobado y estado_revision |
| Estado | Contrato inicialmente previsto | EstadoAgentes |
| Límites | MAX_ITER y MAX_STEPS | MAX_ITERACIONES y recursion_limit |
| Restricción de herramientas | Allowlist Python | Allowlist centralizada y validación previa a seis llamadas explícitas |
| Memoria | MemorySaver | MemorySaver en local y PostgresSaver en la API |
| Fallback HTTP | Respaldo local previsto | Mensaje local de indisponibilidad |

Estas modificaciones responden a la evolución
funcional y técnica del proyecto.

## 15. Limitaciones arquitectónicas

- Enrutamiento mediante reglas deterministas.
- Interpretación limitada de consultas ambiguas.
- Dependencia de servicios externos.
- Persistencia PostgreSQL sin memoria contextual acumulativa automática.
- Una ejecución activa del agente por proceso.
- Dependencia de la disponibilidad de Gemini y Render.
- Recuperación HITL tras redespliegue remoto no plenamente verificada.
- Caducidad de la base de datos gratuita el 15/01/2027.
- Allowlist limitada a las llamadas explícitas del grafo; no es un sandbox ni verifica la identidad de la función asociada al nombre.
- Ausencia de auditoría estructurada persistente.
- Fallback HTTP sin fuente alternativa de datos.
- Recuperación documental no exhaustiva.
- Posibilidad de errores en respuestas generativas.
- Vigencia documental no verificada.
- Presupuestos limitados a la tarifa AS6.
- Autenticación mediante clave API, sin OAuth ni gestión avanzada de usuarios.

### 16.1. Validación final MLOps

La evolución del proyecto incorpora nuevas pruebas de integración, seguridad HTTP, persistencia y recuperación de revisiones humanas.

Resultados finales a fecha de 16 de diciembre de 2026:

- 200 pruebas automatizadas superadas.
- 0 pruebas fallidas.
- 1 advertencia de deprecación.
- Tiempo de ejecución: 32,18 segundos.
- 350 fragmentos documentales indexados.
- Embeddings de 384 dimensiones con normalización L2.
- Recuperación HITL tras reiniciar Docker.
- Historial persistente sin duplicados en los casos evaluados.
- Validación funcional de FastAPI en Render.
- Integración de Streamlit mediante HTTPS.
- Redespliegue manual de la API completado correctamente.

La migración de embeddings locales a embeddings remotos de Gemini permitió reducir el tamaño de la imagen Docker aproximadamente un 60,5 %, pasando de 3,82 GB a 1,51 GB.

Durante las pruebas locales con un límite de 512 MiB de memoria se observó un consumo de 151,4 MiB. Esta medición no representa el consumo máximo de memoria.

Los resultados acreditan el funcionamiento de los escenarios evaluados, sin implicar una cobertura completa ni garantizar la recuperación ante cualquier fallo.

## 17. Documentación relacionada

- [Definición del producto](01_producto.md)
- [Requisitos](02_requisitos.md)
- [Criterios de aceptación](04_criterios_aceptacion.md)
- [Informe de decisiones](../entregables/informe_decisiones.md)
- [README del proyecto](../README.md)