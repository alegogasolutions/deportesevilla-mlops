
# DeporteSevilla AI — Project Break 3: MLOps

Evolución del agente multiagente DeporteSevilla AI del PB2
hacia un servicio desplegado mediante FastAPI, PostgreSQL,
Docker y Render.

## Contrato HTTP

| Método | Ruta | API key | Función |
|---|---|---|---|
| GET | `/health` | No | Estado del servicio y PostgreSQL |
| GET | `/docs` | No | Documentación Swagger |
| POST | `/ask` | Sí | Ejecutar un turno del agente |
| POST | `/approve` | Sí | Aprobar o rechazar una propuesta |
| GET | `/threads/{thread_id}/messages` | Sí | Recuperar historial |

### Ejemplo de petición a /ask

```json
{
  "pregunta": "Calcula el presupuesto de una pista de pádel durante 2 horas con iluminación.",
  "thread_id": "demo-001",
  "auto_aprobar": false
}
```

### Ejemplo de petición a /approve

```json
{
  "thread_id": "demo-001",
  "aprobado": true
}
```

### Códigos HTTP previstos

| Código | Significado |
|---|---|
| 200 | Petición procesada |
| 401 | API key ausente o incorrecta |
| 404 | Revisión pendiente inexistente |
| 409 | Conflicto con un turno pendiente |
| 422 | Entrada inválida |
| 429 | Límite de peticiones superado |
| 503 | Servicio no disponible |
| 504 | Tiempo de espera superado |

## Desarrollo dirigido por especificaciones (SDD)

El contrato HTTP se define antes de implementar la API.

Especificación:
[Contrato HTTP MLOps](specs/05_contrato_api_mlops.md).

## Estado del proyecto

En desarrollo. El contrato anterior describe el comportamiento
previsto del servicio.

---

## Documentación heredada del Project Break 2

DeporteSevilla AI
Sistema inteligente multiagente para consultas sobre deporte municipal de Sevilla, desarrollado como proyecto educativo de inteligencia artificial aplicada.

La aplicación combina una arquitectura multiagente basada en LangGraph, recuperación aumentada mediante generación (RAG), servicios HTTP, cálculos deterministas, análisis multimodal de imágenes y supervisión humana (Human-in-the-Loop).

1. Objetivos del proyecto

- Facilitar el acceso a información deportiva de Sevilla.
- Consultar documentación normativa y económica mediante lenguaje natural.
- Recuperar información de instalaciones deportivas desde fuentes oficiales.
- Calcular presupuestos de alquiler de pistas de pádel.
- Analizar imágenes de instalaciones deportivas.
- Coordinar agentes especializados mediante LangGraph.
- Incorporar mecanismos de control, trazabilidad y supervisión humana.
- Reducir el riesgo de respuestas sin respaldo documental.

2. Estado del proyecto
   La implementación funcional se encuentra desarrollada y validada mediante pruebas automatizadas.
   Componente Estado
   Sistema RAG Implementado
   Recuperación semántica y léxica Implementado
   Arquitectura multiagente Implementado
   Supervisor Implementado
   Agente documental Implementado
   Agente de servicios Implementado
   Herramienta HTTP con fallback Implementado
   Calculadora determinista Implementado
   Visión multimodal Implementado
   Control de iteraciones Implementado
   Human-in-the-Loop Implementado
   Interfaz CLI Implementado
   Interfaz Streamlit Implementado
   Control de permisos por agente Implementado y validado
   Pruebas automatizadas 168 superadas
   Validación de dependencias Completada para la batería original de 144 pruebas
   Regeneración del índice 350 fragmentos; 16 pruebas superadas
   Trazabilidad de ejecución Validada mediante CLI (CA08)

3. Arquitectura multiagente
   El sistema utiliza LangGraph para coordinar un supervisor y dos agentes especializados.

```mermaid
flowchart TD
    CLI[Interfaz CLI] --> S[Supervisor]
    UI[Interfaz Streamlit] --> S

    S -->|Consulta documental o presupuesto| D[Agente documental]
    S -->|Instalaciones o imagen| A[Agente de servicios]
    S -->|Consulta inválida, bloqueo o límite| F[Fin]

    D -->|Consulta documental correcta| H[Revisión humana]
    D -->|Tarifa recuperada| A
    D -->|Error o bloqueo| F

    A -->|Resultado correcto| H
    A -->|Error o bloqueo| F

    H -->|Aprobar| OK[Respuesta aprobada]
    H -->|Rechazar| NO[Respuesta rechazada]

    OK --> F
    NO --> F
```

Las seis llamadas explícitas a herramientas del grafo pasan por ejecutar_herramienta() en src/seguridad.py. Este control transversal no añade un nodo al grafo.
3.1. Supervisor
El supervisor recibe la consulta del usuario y determina qué agente debe intervenir.

Sus responsabilidades son:

- Identificar el tipo de consulta mediante reglas deterministas.
- Seleccionar el agente especializado.
- Extraer los parámetros necesarios para los presupuestos.
- Controlar el número de iteraciones.
- Finalizar consultas inválidas o incompletas.
  3.2. Agente documental
  Especializado en la recuperación de información documental.

Sus funciones principales son:

- Consultar la base de conocimiento mediante RAG.
- Recuperar información normativa.
- Identificar documentos y páginas de origen.
- Recuperar tarifas de alquiler de pistas de pádel.
- Compartir información estructurada con el agente de servicios.
  3.3. Agente de servicios
  Especializado en operaciones y herramientas externas.

Sus funciones principales son:

- Consultar instalaciones deportivas mediante HTTP.
- Calcular presupuestos utilizando tarifas documentales.
- Analizar imágenes mediante Gemini.
- Gestionar errores de los servicios externos.
- Formatear los resultados para el usuario.
  3.4. Colaboración entre agentes
  Las consultas de presupuesto requieren la intervención de ambos agentes.

El flujo es:

1. El supervisor identifica los parámetros solicitados.
2. El agente documental recupera la tarifa correspondiente.
3. La tarifa se incorpora al estado compartido de LangGraph.
4. El agente de servicios recibe la información.
5. La calculadora realiza la operación determinista.
6. La respuesta se somete a revisión humana.
   Esta colaboración evita que el modelo generativo tenga que inventar precios o realizar directamente las operaciones económicas.
7. Sistema RAG
   El proyecto implementa un sistema de Retrieval-Augmented Generation (RAG) para responder consultas utilizando documentación almacenada localmente.
   4.1. Fuentes documentales
   La base de conocimiento utiliza dos formatos documentales: PDF y Markdown.
   Documento Formato Contenido
   ordenanza_precios.pdf PDF Ordenanza de precios públicos de 2021
   reglamento_imd.pdf PDF Reglamento de instalaciones deportivas de 2018
   informacion_proyecto.md Markdown Información contextual del proyecto

Los documentos se encuentran en data/raw/.
4.2. Proceso de indexación

```mermaid
flowchart TD
    A[Documentos PDF y Markdown] --> B[Extracción de texto]
    B --> C[Fragmentación]
    C --> D[Generación de embeddings]
    D --> E[ChromaDB]
```

El proceso incluye:

- Extracción de texto mediante pypdf y lectura de Markdown.
- Fragmentación en bloques de 1000 caracteres.
- Solapamiento de 200 caracteres.
- Generación local de embeddings.
- Almacenamiento persistente en ChromaDB.
- Conservación de metadatos de documento y página.
  Modelo de embeddings:

sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

La regeneración desde cero del índice local produjo 350 fragmentos documentales en 11 lotes. Se superaron las 16 pruebas de indexación y recuperación en 16,45 segundos. Los metadatos fuente y pagina satisfacen funcionalmente el criterio CA01, que originalmente solicitaba source.
4.3. Recuperación híbrida
El sistema combina:

- Recuperación semántica mediante embeddings.
- Recuperación léxica mediante BM25.
- Fusión de resultados mediante Reciprocal Rank Fusion (RRF).
- Priorización de coincidencias con términos deportivos.

```mermaid
flowchart TD
    Q[Consulta del usuario] --> S[Búsqueda semántica]
    Q --> L[Búsqueda léxica BM25]
    S --> R[Fusión RRF]
    L --> R
    R --> P[Priorización de términos deportivos]
    P --> C[Contexto documental]
    C --> G[Gemini]
    G --> A[Respuesta y fuentes recuperadas]
```

La recuperación híbrida facilita la identificación de información específica, especialmente códigos de tarifas y términos presentes en tablas documentales.
4.4. Trazabilidad
Las respuestas documentales incorporan referencias a los documentos recuperados y sus páginas.

Las fuentes recuperadas permiten revisar el contexto utilizado por el sistema, aunque no garantizan por sí solas la exactitud de todas las afirmaciones generadas.
4.5. Abstención fuera del corpus
Se han superado tres pruebas manuales mediante consultar_documentos, con recuperación real y Gemini: capital de Japón, precio del abono de transporte de Madrid y tarifa de pádel en 2050. En los tres casos el modelo reconoció que el corpus no permitía responder. El estado técnico ok no distingue la abstención de una respuesta fundamentada; las fuentes recuperadas pueden ser irrelevantes. No se garantiza la abstención en todos los escenarios. 5. Herramientas implementadas
5.1. Herramienta RAG
Archivo: src/tools/rag_ask.py

Recupera fragmentos relevantes de la base de conocimiento y genera respuestas contextualizadas mediante Gemini.

Incluye tratamiento de consultas vacías, ausencia de documentos y determinados errores temporales del servicio generativo.
5.2. Herramienta HTTP
Archivos:

- src/tools/http_client.py
- src/tools/instalaciones.py
  Consulta el Censo de Instalaciones Deportivas de Andalucía mediante su API de datos abiertos.

Permite:

- Filtrar instalaciones de Sevilla.
- Buscar por términos deportivos.
- Agrupar registros pertenecientes a una misma instalación.
- Eliminar espacios deportivos duplicados.
- Gestionar errores de conexión y tiempos de espera.
- Devolver una respuesta de respaldo cuando el servicio no está disponible.
  El fallback informa de la indisponibilidad del servicio sin inventar datos.
  5.3. Calculadora determinista
  Archivos:
- src/tools/calculadora.py
- src/tools/tarifas.py
- src/tools/presupuesto.py
- src/tools/parametros_presupuesto.py
  Permite calcular presupuestos de alquiler de pistas de pádel utilizando la tarifa AS6 recuperada de la documentación.

Utiliza el tipo Decimal de Python para evitar errores de precisión monetaria.

El sistema valida:

- Duración de la reserva.
- Modalidad de entrenamiento o competición.
- Necesidad de iluminación.
- Duración mínima.
- Duración máxima.
- Bloques de facturación.
- Validez de los importes.
  Ejemplo de cálculo según la ordenanza de 2021:
  Duración Sin iluminación Con iluminación
  60 minutos 5,00 € 8,00 €
  90 minutos 7,50 € 12,00 €
  120 minutos 10,00 € 16,00 €

Estos importes corresponden a la documentación indexada y no constituyen una confirmación de los precios vigentes.
5.4. Herramienta multimodal
Archivo: src/tools/vision.py

Permite analizar imágenes deportivas mediante Gemini.

Formatos admitidos:

- JPG.
- JPEG.
- PNG.
- WEBP.
  Tamaño máximo: 10 MB.

La herramienta comprueba la existencia del archivo, su extensión, tamaño y la presencia de una pregunta válida.

Incluye mecanismos de reintento y gestión de errores temporales. 6. Control de ejecución
6.1. Límite de iteraciones
El sistema establece un límite de iteraciones mediante código Python.
MAX_ITERACIONES = 4
El supervisor y los agentes comprueban este límite antes de continuar con sus operaciones.

Adicionalmente, la configuración de ejecución de LangGraph establece un límite de recursión.

El objetivo es evitar ejecuciones descontroladas y limitar el consumo de recursos.

El control no depende exclusivamente de instrucciones incluidas en un prompt.

El límite de recursión configurado es recursion_limit = 10. Las cuatro pruebas de test_graph.py validan el límite de iteraciones, pero no el agotamiento específico del límite de recursión.
6.2. Autorización de herramientas
El módulo src/seguridad.py centraliza los permisos mediante MappingProxyType y conjuntos frozenset.
Agente Herramientas autorizadas
Supervisor extraer_parametros_presupuesto
Documental consultar_documentos, consultar_tarifa_padel
Servicios consultar_instalaciones, calcular_presupuesto_padel, analizar_imagen

ejecutar_herramienta() comprueba los permisos antes de invocar la función. Los agentes y herramientas desconocidos se deniegan por defecto. Una denegación genera HerramientaNoAutorizada, que el grafo captura para finalizar de forma controlada con estado_herramienta = "herramienta_no_autorizada", sin revisión humana.

El mecanismo emite mensajes de autorización y bloqueo. Protege las llamadas explícitas del grafo, no constituye un aislamiento general de Python y confía en la asociación estática entre nombre y función.
6.3. Trazabilidad de ejecución
Una ejecución manual de CLI para un presupuesto de pádel de 120 minutos con iluminación mostró la selección del supervisor, la autorización de herramientas, la recuperación documental de AS6, la transferencia al agente de servicios, el cálculo de 16,00 €, la interrupción y la aprobación humana, con tres iteraciones. CA08 queda validado para esta ejecución; no existe una auditoría estructurada y persistente. 7. Human-in-the-Loop
El sistema incorpora un mecanismo de supervisión humana mediante las interrupciones de LangGraph.

Cuando una herramienta devuelve un resultado técnicamente correcto, el grafo se interrumpe antes de finalizar la respuesta.

El usuario puede:

- Aprobar la respuesta propuesta.
- Rechazar la respuesta propuesta.
  Si la respuesta se aprueba, se conserva como resultado final.

Si se rechaza, el resultado final informa del rechazo y elimina la respuesta propuesta y sus fuentes del estado final correspondiente.

Las consultas inválidas, los errores de herramientas y los límites alcanzados pueden finalizar sin solicitar revisión humana.

La gestión del estado utiliza MemorySaver y un identificador de ejecución independiente mediante thread_id.

La memoria es temporal y no garantiza la persistencia de las conversaciones después de reiniciar la aplicación.

El rechazo finaliza la ejecución y permite iniciar una nueva consulta, pero no corregir y volver a revisar la misma propuesta dentro de esa ejecución (CA10 parcial). 8. Tecnologías utilizadas
Tecnología Finalidad
Python 3.10.11 Lenguaje de programación
LangGraph Orquestación multiagente
Google Gemini Generación de texto y visión
Google Gen AI SDK Comunicación con Gemini
ChromaDB Almacenamiento vectorial
Sentence Transformers Generación de embeddings
BM25 Recuperación léxica
pypdf Extracción de texto de PDF
Requests Consultas HTTP
Streamlit Interfaz gráfica
python-dotenv Variables de entorno
pytest Pruebas automatizadas
Git Control de versiones
GitHub Alojamiento del repositorio

9. Estructura del proyecto
   deportesevilla-ai/
   ├── data/
   │ ├── raw/
   │ │ ├── informacion*proyecto.md
   │ │ ├── ordenanza_precios.pdf
   │ │ └── reglamento_imd.pdf
   │ ├── images/ # Local, excluido de Git
   │ │ └── pista.jpeg # Imagen aportada por el usuario
   │ └── chroma/ # Generado localmente
   ├── entregables/
   │ └── informe_decisiones.md
   ├── specs/
   │ ├── 01_producto.md
   │ ├── 02_requisitos.md
   │ ├── 03_arquitectura.md
   │ └── 04_criterios_aceptacion.md
   ├── rag/
   │ ├── **init**.py
   │ └── ingest.py
   ├── src/
   │ ├── **init**.py
   │ ├── load.py
   │ ├── chunk.py
   │ ├── embed.py
   │ ├── index.py
   │ ├── retrieve.py
   │ ├── generate.py
   │ ├── gemini_client.py
   │ ├── state.py
   │ ├── graph.py
   │ ├── seguridad.py
   │ └── tools/
   │ ├── **init**.py
   │ ├── rag_ask.py
   │ ├── http_client.py
   │ ├── instalaciones.py
   │ ├── calculadora.py
   │ ├── tarifas.py
   │ ├── presupuesto.py
   │ ├── parametros_presupuesto.py
   │ └── vision.py
   ├── tests/
   │ └── test_retrieve.py
   ├── test_seguridad.py
   ├── test_seguridad_integracion.py
   ├── test*\*.py # Resto de pruebas en la raíz
   ├── main.py
   ├── cli_agentes.py
   ├── app.py
   ├── listar_modelos.py
   ├── .env.example
   ├── .gitignore
   ├── requirements.txt
   └── README.md
   Los directorios specs/ y entregables/ conservan la documentación de especificación y decisiones del proyecto.
10. Instalación y configuración
    10.1. Requisitos previos

- Python 3.10.11, versión utilizada durante la validación.
- Git.
- Conexión a Internet.
- Clave API válida de Google Gemini.
- Espacio suficiente para las dependencias y el modelo de embeddings.
  Las instrucciones siguientes están orientadas a Windows y PowerShell.
  10.2. Crear un entorno virtual
  Desde la raíz del proyecto:
  python -m venv .venv
  Activar el entorno:
  .\.venv\Scripts\Activate.ps1
  10.3. Instalar dependencias
  python -m pip install -r requirements.txt
  Comprobar la compatibilidad:
  python -m pip check
  Resultado esperado:
  No broken requirements found.
  10.4. Configurar las variables de entorno
  Copiar el archivo de ejemplo:
  Copy-Item .env.example .env
  Realizar este paso únicamente si no existe un archivo .env configurado previamente.

Editar .env e introducir una clave API válida:
GEMINI_API_KEY=TU_CLAVE_API
La clave puede obtenerse mediante Google AI Studio:

https://aistudio.google.com/apikey

El archivo .env no debe incorporarse al repositorio.
10.5. Indexar los documentos
La base de datos vectorial no se distribuye con el repositorio.

Para generarla localmente:
python main.py indexar
Durante la primera ejecución puede ser necesario descargar el modelo de embeddings.

La base de datos se almacena en data/chroma/.

Este paso debe realizarse antes de utilizar las consultas documentales o ejecutar las pruebas que requieren el índice vectorial.

Para regenerar desde cero un índice existente, detener las aplicaciones que lo utilicen y moverlo a una copia de respaldo antes de indexar:
Move-Item -Path .\data\chroma -Destination "$env:TEMP\deportesevilla_chroma_$(Get-Date -Format yyyyMMdd_HHmmss)"
python main.py indexar
python -m pytest test_indice_tarifas.py tests/test_retrieve.py -v
El comando de movimiento solo es necesario si existe data/chroma/. La indexación ordinaria actualiza los registros, pero no garantiza eliminar fragmentos obsoletos. La regeneración limpia se ha comprobado en el entorno original, no desde un clon nuevo. 11. Ejecución de la aplicación
11.1. Interfaz de línea de comandos
python cli_agentes.py
La interfaz permite introducir preguntas, proporcionar opcionalmente una ruta de imagen y aprobar o rechazar las respuestas propuestas.
11.2. Interfaz gráfica
python -m streamlit run app.py --server.fileWatcherType none
Abrir en el navegador:

http://localhost:8501

La interfaz permite realizar consultas, adjuntar imágenes y gestionar la revisión humana.

Se desactiva la vigilancia automática de archivos para evitar posibles incompatibilidades observadas con las librerías de aprendizaje automático en Windows. 12. Ejemplos de uso
Consulta documental
¿Qué establece el reglamento sobre las reservas de pistas deportivas?
Consulta de instalaciones
¿Qué instalaciones deportivas tienen piscina en Sevilla?
Presupuesto de pádel
Calcula el presupuesto para alquilar una pista de pádel
durante 2 horas con iluminación.
Resultado esperado según la documentación indexada:
Duración: 120 minutos
Bloques de facturación: 4
Precio base por bloque: 2,50 €
Suplemento de iluminación: 1,50 €
Precio total por bloque: 4,00 €
Presupuesto total: 16,00 €
Consulta con parámetros incompletos
Calcula el presupuesto de una pista de pádel durante 2 horas.
El sistema informa de que es necesario indicar si se requiere iluminación.
Análisis multimodal
La imagen utilizada durante el desarrollo procede de Internet y no se distribuye porque su licencia no está verificada. Para reproducir las pruebas que esperan esa ruta, aportar una fotografía propia o con permiso de uso, en formato JPEG, y guardarla como:
New-Item -ItemType Directory -Force data/images
Adjuntar la imagen local:
data/images/pista.jpeg
Pregunta:
¿Qué instalaciones deportivas se observan en esta imagen?
Revisión humana
Después de generar una respuesta válida, el usuario puede aprobarla o rechazarla antes de finalizar la ejecución. 13. Pruebas automatizadas
El proyecto incluye 168 pruebas automatizadas distribuidas en 21 archivos.

Las pruebas cubren:

- Calculadora determinista.
- Cliente Gemini.
- Arquitectura multiagente.
- Autorización y bloqueo de herramientas.
- Control de iteraciones.
- Colaboración entre agentes.
- Human-in-the-Loop.
- Consultas HTTP.
- Gestión de errores externos.
- Indexación documental.
- Recuperación híbrida.
- Extracción de tarifas.
- Validación de presupuestos.
- Análisis multimodal.
  Para ejecutar todas las pruebas:
  python -m pytest -v
  Algunas pruebas requieren una clave API válida, conexión a Internet y una base de datos vectorial previamente indexada. Las pruebas multimodales que utilizan data/images/pista.jpeg requieren aportar previamente una imagen JPEG local con permiso de uso.
  Resultados de validación
  Entorno Pruebas superadas Errores Tiempo
  Entorno original (validación anterior) 144/144 0 34,69 s
  Entorno independiente (validación anterior) 144/144 0 64,99 s
  Entorno original (tras CA05) 168/168 0 No comunicado
  Índice regenerado (subconjunto de la batería) 16/16 0 16,45 s

Ambos entornos utilizan Python 3.10.11.

Las 24 pruebas nuevas se distribuyen en test_seguridad.py (17) y test_seguridad_integracion.py (7). Comprueban permisos, inmutabilidad, ejecución autorizada, bloqueo previo a la llamada y finalización controlada del grafo mediante una denegación simulada en la ruta documental. Las 168 pruebas se han ejecutado en el entorno original; la validación independiente corresponde a la batería anterior de 144 pruebas.

CA03, CA05 y CA08 están validados dentro del alcance de los casos evaluados. Las 16 pruebas del índice regenerado son una repetición de pruebas existentes, no se suman a las 168. Las tres pruebas manuales de abstención no forman parte del total automatizado. Véase [SDD 04](specs/04_criterios_aceptacion.md).

La validación independiente permite comprobar el funcionamiento de las dependencias instaladas desde requirements.txt.

El porcentaje de pruebas superadas es del 100 %. Esto no implica una cobertura del código del 100 %.

Los tiempos de ejecución pueden variar según el equipo, la conexión y la disponibilidad de los servicios externos.
Evaluación final de aceptación
Resultado Criterios Total
Validado CA02, CA03, CA04, CA05, CA06, CA08, CA11, CA12 8
Equivalencia funcional CA01, CA07, CA09 3
Parcial CA10 1
Validación limitada CA13 1

La evaluación se limita a las evidencias documentadas en [SDD 04](specs/04_criterios_aceptacion.md). 14. Fuentes de información
Instituto Municipal de Deportes de Sevilla
https://imd.sevilla.org/

Fuente de referencia para información deportiva municipal y documentación normativa.
Censo de Instalaciones Deportivas de Andalucía
https://www.juntadeandalucia.es/datosabiertos/portal/dataset/censo-de-instalaciones-deportivas

Fuente utilizada para las consultas de instalaciones deportivas mediante API.

Los resultados del censo pueden incluir instalaciones públicas y privadas.

No se garantiza su disponibilidad, horario, acceso público ni titularidad municipal. 15. Seguridad y privacidad
El proyecto incorpora las siguientes medidas:

- Exclusión de credenciales mediante .gitignore.
- Configuración de secretos mediante variables de entorno.
- Distribución de un archivo .env.example sin claves privadas.
- Exclusión de los entornos virtuales.
- Exclusión de la base de datos vectorial generada.
- Exclusión de las imágenes subidas por los usuarios.
- Conservación exclusivamente local de la imagen de prueba; data/images/\* se excluye de Git.
- Validación de parámetros de entrada.
- Control de iteraciones.
- Allowlist centralizada e inmutable y validación previa de las seis llamadas a herramientas del grafo.
- Gestión de errores de servicios externos.
- Revisión humana de las respuestas propuestas.
  La revisión básica de Git no identificó archivos ignorados bajo seguimiento ni claves con el patrón de Google revisado en archivos no ignorados. Se revisaron las rutas sensibles del historial y el archivo histórico .env.example. No se trata de un escaneo exhaustivo de secretos.

Los PDF proceden de fuentes oficiales según la información aportada durante el desarrollo; no se han verificado sus condiciones particulares de redistribución.

Las consultas documentales y las imágenes analizadas pueden enviarse al servicio externo de Google Gemini.

No deben utilizarse imágenes ni documentos con información personal o confidencial sin la autorización correspondiente. 16. Limitaciones actuales

- El proyecto tiene una finalidad educativa y no constituye un servicio oficial del Ayuntamiento de Sevilla.
- La vigencia actual de la documentación normativa y económica no está verificada.
- Los presupuestos utilizan tarifas de la ordenanza de 2021.
- El cálculo determinista de presupuestos está limitado al alquiler de pistas de pádel mediante la tarifa AS6.
- No se aplican automáticamente descuentos ni bonificaciones.
- El supervisor utiliza reglas deterministas y no un clasificador generativo.
- La extracción de parámetros puede presentar limitaciones ante consultas ambiguas o complejas.
- La recuperación documental no garantiza encontrar siempre todos los fragmentos relevantes.
- Las respuestas generativas pueden contener errores de interpretación.
- El fallback HTTP informa de la indisponibilidad, pero no dispone de una fuente alternativa de datos.
- La memoria de LangGraph es temporal.
- La allowlist no es un sandbox ni un sistema de autenticación; el bloqueo integrado se ha probado con una denegación simulada en la ruta documental, no individualmente en las seis rutas.
- No existe todavía una auditoría estructurada de todas las llamadas.
- La revisión de secretos en Git no ha sido exhaustiva.
- La aplicación depende de la disponibilidad de servicios externos.
- La validación multimodal no certifica el estado, seguridad o cumplimiento normativo de una instalación.
- Las dependencias directas tienen versiones fijadas, pero no todas las dependencias transitivas.
- La validación en un entorno independiente ha reutilizado los documentos, el índice vectorial y la configuración local existentes; solo se ejecutaron las 144 pruebas originales.
- No se ha validado una instalación integral desde un clon nuevo.
- El agotamiento del límite de recursión no se ha probado específicamente.
- No existe un ciclo de corrección de la misma propuesta rechazada.

17. Mejoras futuras

- Actualización y verificación de la vigencia documental.
- Incorporación de nuevas modalidades deportivas y tarifas.
- Mejora del enrutamiento de consultas.
- Interpretación más robusta de parámetros.
- Evaluación sistemática de la calidad de las respuestas RAG.
- Incorporación de fuentes alternativas para servicios externos.
- Persistencia de conversaciones y revisiones humanas.
- Ampliación de las pruebas y medición de cobertura.
- Automatización de pruebas mediante integración continua.
- Trazas estructuradas de ejecución (CA08).
- Validación específica del agotamiento del límite de recursión.
- Revisión iterativa de propuestas rechazadas.
- Escaneo exhaustivo de secretos y comprobación de las condiciones particulares de redistribución de los PDF oficiales.
- Validación integral desde una copia nueva del repositorio y repetición de las 168 pruebas en un entorno independiente.

18. Control de versiones
    El proyecto utiliza Git como sistema de control de versiones.

Estrategia prevista:

- main: versión estable.
- develop: rama de integración.
- feature/\*: desarrollo de funcionalidades independientes.
  Se recomienda utilizar commits descriptivos y revisar los cambios antes de incorporarlos a la rama estable.

19. Documentación del proyecto
    Las especificaciones iniciales se encuentran en:

- [Definición del producto](specs/01_producto.md)
- [Requisitos](specs/02_requisitos.md)
- [Arquitectura](specs/03_arquitectura.md)
- [Criterios de aceptación](specs/04_criterios_aceptacion.md)
  El informe de decisiones se encuentra en:
- [Informe de decisiones](entregables/informe_decisiones.md)

20. Finalidad académica
    DeporteSevilla AI es un proyecto educativo orientado al aprendizaje y aplicación práctica de:

- Inteligencia artificial generativa.
- Sistemas multiagente.
- Retrieval-Augmented Generation.
- Integración de herramientas.
- Procesamiento multimodal.
- Supervisión humana.
- Desarrollo modular.
- Pruebas automatizadas.
- Ingeniería de software.
  El sistema no realiza reservas reales ni operaciones económicas y no sustituye la información oficial de los organismos públicos.


## Version optimizada MLOps - Gemini v2

### Arquitectura

- FastAPI y LangGraph.
- Gemini embeddings de 384 dimensiones.
- ChromaDB con 350 fragmentos versionados.
- PostgreSQL para historial y revisiones humanas.
- PostgresSaver para checkpoints persistentes.
- Docker optimizado para recursos limitados.
- Streamlit como cliente HTTP independiente.

### Construccion

    docker build -t deportesevilla-mlops:gemini-v2 .

El indice preconstruido se incluye en Docker.
Su manifiesto SHA-256 esta en data/rag_manifest.json.

Para regenerarlo, utilizar un directorio Chroma limpio,
configurar GEMINI_API_KEY y ejecutar:

    python main.py indexar

### Variables de entorno

- GEMINI_API_KEY
- DATABASE_URL
- API_KEY
- CORS_ORIGINS
- ASK_TIMEOUT_SECONDS
- RATE_LIMIT_PER_MINUTE
- PORT

### Validacion

- 200 pruebas automatizadas superadas.
- Recuperacion HITL tras reinicio de Docker.
- Historial persistente sin duplicados.
- Presupuesto de prueba: 16,00 EUR.
- Seis de seis consultas secuenciales correctas.
- Latencia media Gemini v2: 7,98 segundos.
- Memoria observada: 151,4 MiB de 512 MiB.
- Sin OOM observado durante las pruebas.

### Restricciones

Una ejecucion activa por proceso.
Las solicitudes simultaneas adicionales reciben HTTP 503.
El cliente debe reintentar posteriormente.

La memoria medida no representa el consumo pico.
Existe dependencia de Gemini y servicios externos.
La propuesta HITL es visible antes de su aprobacion.
No se garantiza la recuperacion ante cualquier fallo.
No se ha validado el uso de multiples procesos.

### Despliegue en Render

Crear PostgreSQL y un Web Service con runtime Docker.
Configurar las variables de entorno desde Render.
Utilizar /health como ruta de comprobacion de salud.
Mantener una instancia y un proceso servidor.

Validacion remota pendiente.
