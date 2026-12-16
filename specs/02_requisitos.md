# SDD 02 — Requisitos (v3.0)

**Proyecto:** DeporteSevilla AI  
**Fase:** Project Break 2 y Project Break 3 — MLOps  
**Fecha de actualización:** 16/12/2026  
**Estado:** Desarrollo y despliegue funcional finalizados.

## 1. Introducción

Este documento recoge los requisitos funcionales y no funcionales de DeporteSevilla AI, junto con su correspondencia con la implementación desarrollada y las evidencias de validación obtenidas.

Se conservan los identificadores originales RF01 a RF11 y RNF01 a RNF04 para mantener la trazabilidad entre la especificación inicial, el desarrollo y las pruebas de aceptación.

Se incorporan requisitos adicionales para documentar las capacidades desarrolladas durante el Project Break 3.

Los estados de implementación reflejan las funcionalidades disponibles y las limitaciones identificadas.

Un requisito implementado no implica necesariamente que todos sus escenarios posibles hayan sido validados.

## 2. Requisitos funcionales originales

### RF01 — Interfaces de usuario

**Requisito original:**

Recibir consultas en CLI y Streamlit con un mismo contrato.

**Implementación:**

- Interfaz de línea de comandos mediante `cli_agentes.py`.
- Interfaz gráfica mediante `front/streamlit_app.py`.
- Utilización del mismo núcleo multiagente.
- Estado compartido definido mediante `EstadoAgentes`.
- Entrada de consultas textuales.
- Presentación de respuestas y fuentes.
- Aprobación y rechazo de propuestas.
- Integración de Streamlit mediante el contrato HTTP de FastAPI.
- Configuración del backend mediante `API_BASE_URL`.

Durante el PB2, Streamlit ejecutaba directamente el grafo.

Durante el PB3 se transformó en un cliente HTTP independiente.

**Estado:** implementado con adaptación arquitectónica.

**Limitación:**

La CLI y la API utilizan mecanismos de acceso diferentes, aunque comparten el núcleo funcional.

La entrada de imágenes permanece disponible en las modalidades locales compatibles y no forma parte del contrato HTTP definitivo.

### RF02 — Arquitectura multiagente

**Requisito original:**

Supervisor que delegue en al menos dos especialistas.

**Implementación:**

- Supervisor encargado del enrutamiento.
- Agente documental especializado en RAG y tarifas.
- Agente de servicios especializado en HTTP, cálculo y visión.
- Coordinación mediante LangGraph.
- Comunicación mediante un estado compartido.
- Colaboración entre especialistas para calcular presupuestos.
- Nodo de revisión humana.
- Enrutamiento determinista mediante reglas Python.

**Estado:** implementado y validado.

**Limitación:**

El supervisor puede presentar dificultades ante formulaciones ambiguas o no contempladas por sus reglas.

### RF03 — Sistema RAG completo

**Requisito original:**

RAG completo: dos formatos, carga, limpieza, chunks, embeddings, Chroma persistente, top-k, respuesta con fuentes y abstención.

**Implementación:**

- Procesamiento de documentos PDF y Markdown.
- Extracción y preparación de texto documental.
- Fragmentación en bloques de 1000 caracteres.
- Solapamiento de 200 caracteres.
- Generación remota de embeddings mediante Gemini.
- Modelo de embeddings configurado: `gemini-embedding-001`.
- Representaciones vectoriales de 384 dimensiones.
- Normalización L2.
- Distancia vectorial de coseno.
- Almacenamiento persistente mediante ChromaDB.
- Recuperación semántica y léxica mediante BM25.
- Fusión de resultados mediante Reciprocal Rank Fusion.
- Priorización de términos deportivos.
- Recuperación configurable mediante top-k.
- Generación contextualizada mediante Gemini.
- Referencias a documentos y páginas.
- Abstención ante la ausencia de documentos recuperados.
- Distribución del índice preconstruido.
- Manifiesto de configuración e integridad.

La base de conocimiento utilizada durante la validación contiene 350 fragmentos procedentes de tres documentos.

Durante el PB2 se utilizaron embeddings locales mediante Sentence Transformers.

Durante el PB3 se migró a embeddings remotos para reducir las dependencias y el tamaño de la imagen Docker.

**Estado:** implementado y validado en los casos evaluados.

**Limitaciones:**

- La recuperación de fuentes no garantiza por sí sola la exactitud de todas las afirmaciones generadas.
- No se garantiza la abstención en todos los casos de contexto insuficiente.
- No se ha realizado una evaluación exhaustiva de la calidad de recuperación.
- La comprobación dimensional no demuestra por sí sola la procedencia histórica del modelo utilizado para generar el índice.
- La vigencia actual de los documentos normativos y económicos no está verificada.

### RF04 — Herramienta HTTP externa

**Requisito original:**

Herramienta HTTP externa con fallback local, independiente del RAG.

**Implementación:**

- Consultas HTTP mediante Requests.
- Integración con el servicio del Censo de Instalaciones Deportivas de Andalucía.
- Filtrado de instalaciones deportivas de Sevilla.
- Búsqueda mediante términos deportivos.
- Agrupación de registros por instalación.
- Control de tiempos de espera.
- Gestión de errores de conexión.
- Gestión de respuestas HTTP incorrectas.
- Gestión de respuestas JSON inválidas.
- Respuesta local de respaldo ante errores del servicio.
- Funcionamiento independiente del sistema RAG.

**Estado:** implementado con limitaciones.

**Limitaciones:**

El fallback local informa de la indisponibilidad del servicio, pero no proporciona datos desde una fuente alternativa.

El censo no garantiza disponibilidad, horarios, titularidad ni acceso público a las instalaciones recuperadas.

### RF05 — Herramienta auxiliar determinista

**Requisito original:**

Herramienta auxiliar determinista.

**Implementación:**

- Calculadora económica mediante Python.
- Utilización del tipo `Decimal`.
- Validación de importes y cantidades.
- Redondeo monetario a dos decimales.
- Recuperación documental de la tarifa AS6.
- Cálculo de presupuestos de alquiler de pistas de pádel.
- Validación de duración, modalidad e iluminación.
- Aplicación de límites de duración y bloques de facturación.
- Colaboración entre el agente documental y el agente de servicios.

Las operaciones económicas se realizan mediante código Python y no mediante cálculos generados por el modelo de lenguaje.

**Ejemplo validado:**

| Concepto                  |       Valor |
| ------------------------- | ----------: |
| Duración                  | 120 minutos |
| Bloques de facturación    |           4 |
| Precio base por bloque    |      2,50 € |
| Suplemento de iluminación |      1,50 € |
| Presupuesto total         |     16,00 € |

**Estado:** implementado y validado.

**Limitaciones:**

El cálculo se encuentra limitado a la tarifa AS6 de la documentación económica indexada.

No se garantiza la vigencia actual de los precios ni se aplican descuentos o bonificaciones.

### RF06 — Herramienta multimodal

**Requisito original:**

Herramienta multimodal imagen a texto.

**Implementación:**

- Análisis de imágenes mediante Google Gemini.
- Interpretación de elementos deportivos visibles.
- Compatibilidad con JPG, JPEG, PNG y WEBP.
- Tamaño máximo de archivo de 10 MB.
- Validación de existencia, extensión y tamaño.
- Gestión de errores temporales del servicio.
- Integración con el agente de servicios.
- Disponibilidad desde la CLI y las modalidades locales compatibles.

**Estado:** implementado en el núcleo multiagente.

**Limitaciones:**

- La descripción generada no constituye una certificación de seguridad, identidad o cumplimiento normativo.
- La validación de extensión no garantiza que el contenido binario sea una imagen válida.
- La API REST definitiva está orientada a consultas textuales.
- La interfaz Streamlit HTTP definitiva no incorpora subida de imágenes.

### RF07 — Control de herramientas e iteraciones

**Requisito original:**

Allowlist y límites de pasos en Python.

**Implementación:**

- Conjunto cerrado de herramientas implementadas en Python.
- Allowlist centralizada por agente en `src/seguridad.py`.
- Validación explícita de permisos antes de ejecutar herramientas.
- Invocación controlada desde los agentes.
- Enrutamiento mediante reglas deterministas.
- Ausencia de ejecución arbitraria de herramientas seleccionadas por el modelo generativo.
- Límite máximo de cuatro iteraciones.
- Comprobación del límite en el supervisor y los especialistas.
- Límite adicional de recursión en la configuración del grafo.
- Finalización controlada cuando se alcanza el límite.
- Finalización controlada ante herramientas no autorizadas.

**Herramientas autorizadas:**

| Agente     | Herramientas                                                               |
| ---------- | -------------------------------------------------------------------------- |
| Supervisor | `extraer_parametros_presupuesto`                                           |
| Documental | `consultar_documentos`, `consultar_tarifa_padel`                           |
| Servicios  | `consultar_instalaciones`, `calcular_presupuesto_padel`, `analizar_imagen` |

**Constante de control:**

```python
MAX_ITERACIONES = 4
```

**Configuración adicional:**

```python
recursion_limit = 10
```

**Estado:** implementado y validado en los casos evaluados.

**Limitaciones:**

- El contador de iteraciones no representa todas las llamadas internas a servicios externos.
- No se ha probado específicamente el agotamiento del límite de recursión.
- No se han simulado individualmente las seis rutas de bloqueo integrado.
- La allowlist no constituye un sandbox general de Python.

### RF08 — Trazabilidad de ejecución

**Requisito original:**

Trazas de decisiones y llamadas de herramientas.

**Implementación:**

- Identificación del agente seleccionado.
- Trazas de ejecución de los nodos.
- Registro del estado de las herramientas.
- Registro de autorizaciones y bloqueos.
- Contador de iteraciones.
- Identificación de fuentes documentales recuperadas.
- Información sobre errores de servicios externos.
- Registro del resultado de la revisión humana.
- Registros de construcción y ejecución en Render.
- Recuperación del historial de conversaciones mediante PostgreSQL.

**Estado:** implementado con limitaciones.

**Limitación:**

No existe un sistema persistente de auditoría estructurada de todas las decisiones y llamadas de herramientas.

El historial de conversaciones no equivale a una auditoría completa de ejecución.

### RF09 — Gestión del estado y memoria

**Requisito original:**

MemorySaver y `thread_id` por conversación.

**Implementación:**

- Estado compartido mediante `EstadoAgentes`.
- Utilización de TypedDict.
- Identificadores `thread_id` independientes.
- Conservación del estado durante la interrupción humana.
- Reanudación del grafo mediante `Command`.
- Aislamiento entre ejecuciones con distintos identificadores.
- MemorySaver en las modalidades locales compatibles.
- PostgresSaver en las ejecuciones gestionadas por la API.
- Persistencia de checkpoints mediante PostgreSQL.
- Almacenamiento del historial de conversaciones.
- Gestión persistente de revisiones humanas.

**Estado:** implementado y ampliado durante el PB3.

**Evidencia:**

Se ha validado la recuperación de una revisión humana pendiente después de reiniciar Docker local.

**Limitaciones:**

- MemorySaver mantiene el estado únicamente durante la ejecución del proceso.
- El historial persistente no implica memoria contextual acumulativa automática.
- No se garantiza la recuperación ante cualquier fallo inesperado.
- La recuperación de una revisión pendiente tras redespliegue remoto no ha quedado plenamente verificada.

### RF10 — Human-in-the-Loop

**Requisito original:**

HITL obligatorio antes de aplicar; aprobación y rechazo.

**Implementación:**

- Interrupción del grafo mediante `interrupt()`.
- Presentación de la respuesta propuesta.
- Presentación de las fuentes recuperadas.
- Solicitud de aprobación o rechazo.
- Reanudación mediante `Command(resume=decision)`.
- Conservación de la respuesta cuando se aprueba.
- Sustitución de la respuesta final cuando se rechaza.
- Eliminación de las fuentes y del presupuesto del resultado final rechazado.
- Integración en CLI.
- Gestión de revisiones mediante FastAPI.
- Integración de Streamlit mediante HTTP.
- Persistencia de revisiones pendientes.
- Posibilidad de aprobación automática mediante `auto_aprobar`.

Las respuestas con resultado técnicamente correcto atraviesan el mecanismo de revisión.

Cuando la aprobación automática está habilitada, no se exige una intervención humana explícita.

Los errores, las consultas inválidas y los límites alcanzados pueden finalizar sin solicitar aprobación.

**Estado:** implementado con limitaciones respecto al requisito original.

**Limitaciones:**

- El proyecto no realiza acciones externas de reserva, pago o modificación de datos.
- La aprobación se aplica al resultado propuesto.
- La respuesta provisional puede ser visible antes de aprobarse.
- No existe un ciclo de corrección y nueva revisión de la misma propuesta.
- El rechazo no implica la eliminación de todos los checkpoints históricos.

El criterio de aceptación CA10 mantiene un cumplimiento parcial.

### RF11 — Documentación y pruebas

**Requisito original:**

Documentación, pruebas e informe de decisiones.

**Implementación:**

- `README.md` con instrucciones de instalación y ejecución.
- Especificaciones SDD.
- Informe de decisiones técnicas.
- Contrato HTTP MLOps.
- Archivo `requirements.txt` con dependencias directas fijadas.
- Archivo `.env.example` sin credenciales privadas.
- Archivo `.gitignore`.
- Dockerfile.
- Manifiesto de configuración e integridad del índice.
- Pruebas unitarias.
- Pruebas de integración.
- Pruebas con servicios reales y simulados.
- Pruebas de persistencia.
- Validación manual de CLI y Streamlit.
- Validación de dependencias.
- Validación del despliegue remoto.
- Control de versiones mediante Git y GitHub.

**Evolución de resultados:**

| Fase                           | Pruebas superadas |
| ------------------------------ | ----------------: |
| Implementación inicial del PB2 |               144 |
| Integración de seguridad       |               168 |
| Integración MLOps              |               198 |
| Persistencia HITL definitiva   |               200 |

**Resultado final:**

```text
200 passed, 1 warning in 32.18s
```

**Estado:** implementado y documentado.

**Limitaciones:**

- La superación de las pruebas no implica cobertura completa del código.
- La versión definitiva no se ha validado íntegramente mediante una instalación manual desde un clon independiente.
- No se ha realizado una auditoría exhaustiva de seguridad.

## 3. Requisitos funcionales adicionales del PB3

Los siguientes requisitos documentan las capacidades incorporadas durante la integración MLOps.

No sustituyen los identificadores originales ni modifican automáticamente los criterios de aceptación CA01 a CA13.

### RF12 — Exposición mediante API REST

**Requisito:**

Exponer las funcionalidades principales del sistema mediante una API REST independiente de las interfaces de usuario.

**Implementación:**

- FastAPI.
- Modelos Pydantic.
- Validación de solicitudes.
- Respuestas estructuradas.
- Documentación interactiva Swagger.
- Gestión de errores HTTP.
- Integración con el núcleo multiagente.

**Endpoints:**

| Método | Endpoint                        | Funcionalidad                 |
| ------ | ------------------------------- | ----------------------------- |
| GET    | `/health`                       | Comprobación del servicio     |
| GET    | `/docs`                         | Documentación interactiva     |
| POST   | `/ask`                          | Ejecución de consultas        |
| POST   | `/approve`                      | Gestión de revisiones humanas |
| GET    | `/threads/{thread_id}/messages` | Recuperación del historial    |

**Estado:** implementado y validado.

**Evidencia:**

Consultas remotas mediante Swagger y Streamlit con el backend desplegado en Render.

### RF13 — Persistencia del historial

**Requisito:**

Conservar los mensajes de las conversaciones independientemente de la duración del proceso de la API.

**Implementación:**

- PostgreSQL.
- Identificación mediante `thread_id`.
- Almacenamiento de mensajes de usuario y asistente.
- Recuperación mediante el endpoint de historial.
- Finalización transaccional del turno.
- Prevención de duplicados en los escenarios evaluados.

**Estado:** implementado y validado.

**Evidencia:**

Recuperación del historial mediante HTTP 200 y dos mensajes almacenados sin duplicados observados.

**Limitación:**

El historial no se incorpora automáticamente en su totalidad al contexto del modelo.

### RF14 — Persistencia de revisiones humanas

**Requisito:**

Conservar las revisiones humanas pendientes y permitir su reanudación después de reiniciar el proceso.

**Implementación:**

- PostgresSaver.
- Tabla `human_reviews`.
- Checkpoints persistentes.
- Identificación de revisiones mediante `thread_id`.
- Control de revisiones activas.
- Restricción de revisiones activas duplicadas.
- Finalización transaccional.
- Gestión de aprobaciones repetidas.

**Estado:** implementado y validado en Docker local.

**Evidencias:**

| Comprobación               | Resultado |
| -------------------------- | --------- |
| Revisión pendiente         | Correcta  |
| Reinicio Docker local      | Correcto  |
| Recuperación de checkpoint | Correcta  |
| Aprobación posterior       | HTTP 200  |
| Mensajes almacenados       | 2         |
| Duplicados observados      | 0         |
| Segunda aprobación         | HTTP 404  |

**Limitaciones:**

- Un fallo durante la generación inicial puede dejar una revisión en estado de ejecución.
- No se garantiza la recuperación ante cualquier fallo inesperado.
- La recuperación de una revisión pendiente tras redespliegue remoto no ha quedado plenamente verificada.

### RF15 — Autenticación HTTP

**Requisito:**

Restringir el acceso a las operaciones protegidas de la API mediante una credencial configurable.

**Implementación:**

- Variable de entorno `API_KEY`.
- Validación de la clave mediante comparación segura.
- Protección de los endpoints correspondientes.
- Gestión de solicitudes no autorizadas.
- Reducción de la exposición de parámetros sensibles en registros HTTP.

**Estado:** implementado y validado en los casos evaluados.

**Limitaciones:**

- La clave se transmite mediante un parámetro de consulta.
- Existe riesgo de exposición en historiales y herramientas externas.
- No existe gestión avanzada de usuarios.
- No existe autorización individual sobre los historiales.
- La renovación de las credenciales expuestas durante la configuración permanece pendiente.

### RF16 — Cliente HTTP independiente

**Requisito:**

Permitir que Streamlit utilice el sistema sin ejecutar directamente el grafo multiagente.

**Implementación:**

- Cliente ubicado en `front/streamlit_app.py`.
- Configuración mediante `API_BASE_URL`.
- Autenticación mediante `API_KEY`.
- Comunicación HTTP y HTTPS.
- Comprobación del estado del backend.
- Gestión de consultas.
- Gestión de revisiones humanas.
- Recuperación del historial.

**Estado:** implementado y validado.

**Evidencia:**

Ejecución local de Streamlit conectada mediante HTTPS al backend desplegado en Render.

**Limitación:**

Streamlit no se encuentra desplegado como un servicio público independiente.

### RF17 — Comprobación del estado del servicio

**Requisito:**

Proporcionar un mecanismo para comprobar la disponibilidad del backend y la conexión PostgreSQL.

**Implementación:**

- Endpoint GET `/health`.
- Comprobación del estado de la API.
- Comprobación de la conexión PostgreSQL.
- Visualización del estado desde Streamlit.

**Estado:** implementado y validado.

**Limitación:**

La comprobación de salud no constituye una evaluación integral de todos los servicios externos ni garantiza que cada consulta posterior pueda completarse correctamente.

## 4. Requisitos no funcionales originales

### RNF01 — Modularidad

**Requisito original:**

UI separada de lógica y herramientas.

**Implementación:**

- Separación entre interfaces, agentes y herramientas.
- Módulos independientes para carga, fragmentación, embeddings, indexación y recuperación.
- Cliente Gemini centralizado.
- Herramientas especializadas en `src/tools/`.
- Estado compartido independiente de la interfaz.
- API REST mediante FastAPI.
- Streamlit como cliente HTTP.
- Persistencia gestionada por componentes especializados.
- Pruebas independientes de los componentes.

**Estado:** implementado.

### RNF02 — Seguridad

**Requisito original:**

Credenciales solo en variables de entorno.

**Implementación:**

- Configuración de credenciales mediante variables de entorno.
- Carga local mediante python-dotenv.
- Exclusión de archivos `.env` mediante `.gitignore`.
- Archivo `.env.example` sin secretos.
- Exclusión de entornos virtuales y cachés.
- Exclusión de imágenes de prueba sin licencia verificada.
- Validación de entradas.
- Restricción de herramientas mediante allowlist.
- Control de iteraciones.
- Autenticación HTTP mediante clave API.
- Limitación de peticiones.
- Control de tiempos de ejecución.
- Configuración de CORS.
- Comunicación remota mediante HTTPS.

El índice vectorial preconstruido constituye una excepción deliberada a la política inicial de exclusión de datos generados.

**Estado:** implementado con validación limitada.

**Limitaciones:**

- No se ha realizado un escaneo exhaustivo de secretos.
- No existe autorización avanzada por usuario.
- La autenticación mediante parámetros de consulta presenta riesgos adicionales.
- Se produjo una exposición de credenciales durante la configuración del despliegue.
- La renovación de las credenciales afectadas permanece pendiente.

### RNF03 — Reproducibilidad

**Requisito original:**

Instalación e indexación documentadas.

**Implementación:**

- Python 3.10.11 como versión validada durante el desarrollo local.
- Dependencias directas con versiones fijadas.
- Instrucciones para crear un entorno virtual.
- Configuración documentada de variables de entorno.
- Instrucciones para generar el índice vectorial.
- Instrucciones de ejecución de CLI, FastAPI y Streamlit.
- Instrucciones para ejecutar pytest.
- Validación mediante `pip check`.
- Validación histórica de 144 pruebas en un entorno virtual independiente.
- Regeneración local del índice documental.
- Dockerfile.
- Índice vectorial preconstruido.
- Manifiesto con hashes SHA-256.
- Construcción Docker desde una copia limpia del repositorio.
- Construcción remota en Render.

**Estado:** implementado y validado para la construcción Docker, con limitaciones en la reproducción manual integral.

**Limitaciones:**

- La validación histórica del entorno virtual independiente reutilizó documentos y configuración local.
- No se ha repetido íntegramente la instalación manual de la versión final desde un clon independiente.
- Las dependencias transitivas no están completamente fijadas.
- Los permisos particulares de redistribución del corpus documental no se han verificado.

### RNF04 — Robustez

**Requisito original:**

No inventar datos de fuentes; gestionar fallos de red y LLM.

**Implementación:**

- Recuperación documental antes de generar respuestas.
- Instrucciones para utilizar el contexto recuperado.
- Abstención cuando no se recuperan documentos.
- Cálculos económicos deterministas.
- Validación de parámetros de presupuestos.
- Gestión de errores HTTP.
- Control de tiempos de espera.
- Reintentos limitados ante determinados errores temporales.
- Modelo generativo alternativo configurado.
- Gestión de determinados errores de Gemini.
- Supervisión humana de los resultados.
- Persistencia de checkpoints.
- Finalización transaccional de turnos.
- Control de concurrencia.

**Estado:** implementado con limitaciones.

**Limitaciones:**

Los mecanismos anteriores reducen el riesgo de errores, pero no garantizan la ausencia de alucinaciones ni la gestión de todos los posibles fallos externos.

La vigencia actual de la documentación económica y normativa no está verificada.

La activación completa del modelo generativo alternativo no dispone de una validación independiente.

## 5. Requisitos no funcionales adicionales del PB3

### RNF05 — Eficiencia de recursos

**Requisito:**

Reducir las dependencias y el consumo de recursos necesarios para facilitar el despliegue en entornos limitados.

**Implementación:**

- Migración de embeddings locales a embeddings remotos.
- Eliminación de las dependencias de PyTorch y Sentence Transformers que dejaron de ser necesarias.
- Optimización de la imagen Docker.
- Índice documental preconstruido.
- Ejecución de un único proceso del servidor.

**Resultados:**

| Indicador                                     |     Valor |
| --------------------------------------------- | --------: |
| Imagen Docker original                        |   3,82 GB |
| Imagen Docker definitiva                      |   1,51 GB |
| Reducción del tamaño de imagen                |    60,5 % |
| Límite de memoria durante las pruebas locales |   512 MiB |
| Límite de CPU durante las pruebas locales     |   0,1 CPU |
| Memoria observada                             | 151,4 MiB |
| Consultas secuenciales correctas              |       6/6 |
| Latencia media                                |    7,98 s |
| Latencia mediana                              |    5,90 s |
| Latencia mínima                               |    1,50 s |
| Latencia máxima                               |   18,98 s |

**Estado:** implementado y validado mediante un benchmark local limitado.

**Limitaciones:**

Las mediciones de memoria corresponden a observaciones puntuales y no representan el consumo máximo.

El benchmark no constituye una prueba exhaustiva de carga ni garantiza un rendimiento equivalente en producción.

### RNF06 — Control de concurrencia

**Requisito:**

Evitar la saturación del servicio mediante mecanismos de control de ejecuciones simultáneas.

**Implementación:**

- Una ejecución activa del agente por proceso.
- Exclusión de solicitudes simultáneas.
- Respuestas HTTP controladas.
- Limitación de peticiones.
- Control de tiempos de ejecución.

**Evidencia:**

| Resultado de tres solicitudes concurrentes | Cantidad |
| ------------------------------------------ | -------: |
| HTTP 200                                   |        1 |
| HTTP 503                                   |        2 |

Las respuestas HTTP 503 fueron coherentes con el mecanismo de exclusión implementado.

**Estado:** implementado y validado en el escenario evaluado.

**Limitaciones:**

- No constituye una prueba de rendimiento concurrente.
- No demuestra escalabilidad horizontal.
- No se ha realizado una validación exhaustiva con múltiples procesos.
- La limitación de ejecuciones simultáneas puede reducir la capacidad de atención de usuarios concurrentes.

### RNF07 — Desplegabilidad

**Requisito:**

Permitir el empaquetado y despliegue remoto del backend mediante una infraestructura reproducible.

**Implementación:**

- Docker.
- FastAPI.
- Uvicorn.
- Configuración mediante variables de entorno.
- Puerto asignado por la plataforma.
- Índice documental incorporado a la imagen.
- PostgreSQL externo.
- Despliegue en Render.
- Comunicación mediante HTTPS.
- Endpoint de comprobación de salud.

**Configuración validada:**

| Componente                            | Configuración        |
| ------------------------------------- | -------------------- |
| Plataforma                            | Render               |
| Servicio                              | `deportesevilla-api` |
| Runtime                               | Docker               |
| Plan web                              | Free                 |
| Base de datos                         | PostgreSQL Free      |
| Procesos del servidor                 | 1                    |
| Puerto asignado durante la validación | 10000                |
| Frontend                              | Streamlit local      |

**Estado:** implementado y validado.

**Evidencias:**

- Construcción remota correcta.
- Instalación de dependencias correcta.
- Arranque de FastAPI.
- Conexión PostgreSQL.
- Consultas mediante Swagger.
- Integración de Streamlit mediante HTTPS.
- Redespliegue manual correcto.

**Limitaciones:**

- Arranques en frío.
- Recursos limitados.
- Dependencia de servicios externos.
- Caducidad de PostgreSQL gratuito el 15/01/2027.
- Ausencia de garantías de disponibilidad permanente.

### RNF08 — Integridad y gestión del índice documental

**Requisito:**

Facilitar la distribución reproducible del índice documental y registrar su configuración e integridad.

**Implementación:**

- Índice ChromaDB preconstruido.
- Colección `deportesevilla`.
- Versionado mediante Git.
- Incorporación del índice a Docker.
- Manifiesto `data/rag_manifest.json`.
- Registro de hashes SHA-256.
- Configuración documentada de embeddings.
- Conservación de metadatos documentales.

**Resultados:**

| Indicador                    | Valor    |
| ---------------------------- | -------- |
| Documentos originales        | 3        |
| Fragmentos                   | 350      |
| Dimensiones                  | 384      |
| Tamaño aproximado del índice | 5,44 MiB |

**Estado:** implementado.

**Limitaciones:**

- La comprobación dimensional no demuestra por sí sola la procedencia histórica del modelo de embeddings.
- La actualización documental requiere gestionar la reconstrucción del índice.
- No se ha automatizado completamente el ciclo de actualización.
- Los permisos particulares de redistribución documental permanecen pendientes de verificar.

### RNF09 — Observabilidad

**Requisito:**

Proporcionar información suficiente para identificar el estado del servicio y analizar incidencias durante el desarrollo y despliegue.

**Implementación:**

- Trazas de ejecución del grafo.
- Registro de autorizaciones y bloqueos.
- Registro de errores externos.
- Información sobre decisiones humanas.
- Registros de construcción Docker.
- Registros de ejecución en Render.
- Endpoint `/health`.
- Recuperación del historial persistente.
- Información sobre resultados HTTP.

**Estado:** implementado con limitaciones.

**Limitaciones:**

- No existe monitorización avanzada centralizada.
- No se dispone de métricas exhaustivas de producción.
- No existe auditoría estructurada persistente de todas las llamadas a herramientas.
- No se han configurado alertas automatizadas de disponibilidad.

### RNF10 — Mantenibilidad y control de versiones

**Requisito:**

Facilitar la evolución del sistema mediante una estructura modular, documentación técnica y control de versiones.

**Implementación:**

- Organización modular del código.
- Separación entre interfaces, agentes y herramientas.
- Configuración centralizada.
- Especificaciones SDD.
- Informe de decisiones técnicas.
- Pruebas automatizadas.
- Git y GitHub.
- Desarrollo mediante ramas de funcionalidades.
- Registro de decisiones y limitaciones.
- Documentación del contrato HTTP.
- Versionado del índice documental.

La evolución MLOps se ha desarrollado en:

`feature/low-memory-deployment`

**Estado:** implementado.

**Limitaciones:**

No se dispone de un proceso completo de integración continua, evaluación continua del RAG y despliegue automatizado formalmente validado.

## 6. Matriz de trazabilidad

### 6.1. Requisitos funcionales originales

| ID   | Requisito               | Componentes principales                                                                   | Estado                      |
| ---- | ----------------------- | ----------------------------------------------------------------------------------------- | --------------------------- |
| RF01 | Interfaces              | `cli_agentes.py`, `front/streamlit_app.py`, `app.py`                                      | Implementado con adaptación |
| RF02 | Multiagente             | `graph.py`, `state.py`                                                                    | Implementado                |
| RF03 | RAG                     | `load.py`, `chunk.py`, `embed.py`, `index.py`, `retrieve.py`, `generate.py`, `rag_ask.py` | Implementado                |
| RF04 | HTTP y fallback         | `http_client.py`, `instalaciones.py`                                                      | Con limitaciones            |
| RF05 | Cálculo determinista    | `calculadora.py`, `tarifas.py`, `presupuesto.py`, `parametros_presupuesto.py`             | Implementado                |
| RF06 | Multimodal              | `vision.py`, `gemini_client.py`                                                           | Implementado en el núcleo   |
| RF07 | Control de ejecución    | `graph.py`, `seguridad.py`                                                                | Implementado                |
| RF08 | Trazabilidad            | Grafo, herramientas, registros e interfaces                                               | Con limitaciones            |
| RF09 | Estado y memoria        | LangGraph, MemorySaver, PostgresSaver, PostgreSQL                                         | Implementado y ampliado     |
| RF10 | HITL                    | Grafo, CLI, FastAPI, Streamlit y PostgreSQL                                               | Con limitaciones            |
| RF11 | Documentación y pruebas | README, specs, entregables y pytest                                                       | Implementado                |

### 6.2. Requisitos funcionales adicionales

| ID   | Requisito               | Componentes principales        | Estado                        |
| ---- | ----------------------- | ------------------------------ | ----------------------------- |
| RF12 | API REST                | `app.py`, FastAPI, Pydantic    | Validado                      |
| RF13 | Historial persistente   | PostgreSQL y API REST          | Validado                      |
| RF14 | Revisiones persistentes | PostgresSaver, `human_reviews` | Validado en Docker local      |
| RF15 | Autenticación HTTP      | `security.py`, `API_KEY`       | Implementado con limitaciones |
| RF16 | Cliente HTTP            | `front/streamlit_app.py`       | Validado                      |
| RF17 | Estado del servicio     | `/health`, PostgreSQL          | Validado                      |

### 6.3. Requisitos no funcionales

| ID    | Requisito             | Componentes principales                             | Estado                       |
| ----- | --------------------- | --------------------------------------------------- | ---------------------------- |
| RNF01 | Modularidad           | Interfaces, agentes y herramientas                  | Implementado                 |
| RNF02 | Seguridad             | Variables de entorno, allowlist, autenticación HTTP | Validación limitada          |
| RNF03 | Reproducibilidad      | Docker, dependencias, README e índice               | Validado para Docker         |
| RNF04 | Robustez              | RAG, reintentos, herramientas y HITL                | Con limitaciones             |
| RNF05 | Eficiencia            | Embeddings remotos y Docker                         | Validación local limitada    |
| RNF06 | Concurrencia          | Seguridad HTTP y exclusión de ejecuciones           | Validado en el caso evaluado |
| RNF07 | Desplegabilidad       | Docker, Render y PostgreSQL                         | Validado                     |
| RNF08 | Integridad documental | ChromaDB y manifiesto SHA-256                       | Implementado                 |
| RNF09 | Observabilidad        | Registros, trazas y endpoint de salud               | Con limitaciones             |
| RNF10 | Mantenibilidad        | Git, GitHub, SDD y pytest                           | Implementado                 |

## 7. Validación

Los requisitos se validan mediante:

- Pruebas unitarias.
- Pruebas de integración.
- Pruebas de regresión.
- Pruebas con servicios reales.
- Pruebas con servicios simulados.
- Comprobaciones manuales.
- Pruebas de persistencia.
- Benchmark local.
- Validación de construcción Docker.
- Validación del despliegue remoto.

### 7.1. Resultados automatizados finales

```text
200 passed, 1 warning in 32.18s
```

| Indicador                                  | Resultado |
| ------------------------------------------ | --------: |
| Pruebas superadas                          |       200 |
| Pruebas fallidas                           |         0 |
| Advertencias                               |         1 |
| Tiempo total                               |   32,18 s |
| Porcentaje de pruebas ejecutadas superadas |     100 % |

La advertencia corresponde a una deprecación relacionada con una dependencia de telemetría.

La validación se realizó habilitando las pruebas con servicios reales mediante `RUN_REAL_TESTS=1` y utilizando una base de datos PostgreSQL aislada para pruebas.

Los resultados históricos de 144, 168 y 198 pruebas corresponden a fases anteriores y no deben sumarse al resultado definitivo.

### 7.2. Validación funcional adicional

| Comprobación                                         | Resultado                |
| ---------------------------------------------------- | ------------------------ |
| Construcción Docker                                  | Correcta                 |
| Construcción remota en Render                        | Correcta                 |
| Arranque de FastAPI                                  | Correcto                 |
| Conexión PostgreSQL                                  | Correcta                 |
| Consulta remota de presupuesto                       | 16,00 €                  |
| Interrupción HITL                                    | Correcta                 |
| Aprobación mediante API                              | Correcta                 |
| Recuperación del historial                           | Correcta                 |
| Recuperación HITL tras reinicio Docker local         | Correcta                 |
| Prevención de duplicados en el caso evaluado         | Correcta                 |
| Segunda aprobación de revisión finalizada            | HTTP 404                 |
| Integración de Streamlit mediante HTTPS              | Correcta                 |
| Redespliegue manual en Render                        | Correcto                 |
| Recuperación HITL pendiente tras redespliegue remoto | No plenamente verificada |

### 7.3. Alcance de las evidencias

La ejecución satisfactoria de las 200 pruebas constituye evidencia del funcionamiento de los casos evaluados.

No garantiza:

- Cobertura completa del código.
- Ausencia de errores en situaciones no contempladas.
- Cumplimiento íntegro de todos los criterios originales.
- Seguridad exhaustiva.
- Disponibilidad permanente.
- Escalabilidad en producción.
- Recuperación ante cualquier fallo inesperado.

## 8. Relación con los criterios de aceptación

Los criterios específicos de aceptación se documentan en:

[SDD 04 — Criterios de aceptación](04_criterios_aceptacion.md)

Se conserva el balance de los criterios originales:

| Resultado                 | Total |
| ------------------------- | ----: |
| Criterios validados       |     8 |
| Equivalencias funcionales |     3 |
| Cumplimiento parcial      |     1 |
| Validación limitada       |     1 |
| Total                     |    13 |

Los requisitos adicionales del PB3 documentan nuevas capacidades y evidencias.

Su incorporación no modifica automáticamente la clasificación de los criterios de aceptación originales.

CA10 mantiene un cumplimiento parcial debido a la ausencia de un ciclo de corrección y nueva revisión de la misma propuesta.

CA13 mantiene una validación limitada debido a la ausencia de una auditoría exhaustiva de secretos y a la renovación pendiente de las credenciales expuestas.

## 9. Limitaciones y actuaciones pendientes

Las principales actuaciones pendientes son:

- Renovación de las credenciales expuestas.
- Verificación de los permisos de redistribución del corpus documental.
- Gestión de la continuidad de PostgreSQL antes del 15/01/2027.

Las principales validaciones no realizadas de forma exhaustiva son:

- Recuperación de revisiones pendientes tras redespliegue remoto.
- Instalación manual integral desde un clon independiente de la versión final.
- Cobertura del código.
- Escaneo exhaustivo de secretos.
- Medición de picos de memoria.
- Pruebas de carga sostenida.
- Ejecución mediante múltiples procesos.
- Recuperación ante todos los escenarios de fallo.
- Evaluación sistemática de la calidad del RAG.
- Validación independiente del modelo generativo alternativo.

Estas limitaciones se mantienen explícitas y no se presentan como comprobaciones superadas.

## 10. Documentación relacionada

- [README del proyecto](../README.md)
- [SDD 01 — Producto](01_producto.md)
- [SDD 03 — Arquitectura](03_arquitectura.md)
- [SDD 04 — Criterios de aceptación](04_criterios_aceptacion.md)
- [SDD 05 — Contrato HTTP MLOps](05_contrato_api_mlops.md)
- [Informe de decisiones técnicas](../entregables/informe_decisiones.md)
- [Repositorio GitHub](https://github.com/alegogasolutions/deportesevilla-mlops)
- [API desplegada en Render](https://deportesevilla-api.onrender.com)
- [Documentación interactiva Swagger](https://deportesevilla-api.onrender.com/docs)

## 11. Conclusión

La implementación definitiva de DeporteSevilla AI integra los requisitos funcionales originales del Project Break 2 y las capacidades adicionales desarrolladas durante el Project Break 3.

La incorporación de FastAPI, PostgreSQL, PostgresSaver, Docker y embeddings remotos amplía la arquitectura original mediante mecanismos de persistencia, integración, seguridad HTTP, optimización de recursos y despliegue.

Las 200 pruebas automatizadas superadas, las comprobaciones manuales y la validación del backend remoto acreditan el funcionamiento del sistema dentro del alcance evaluado.

El desarrollo y el despliegue funcional se consideran finalizados, manteniendo documentadas las limitaciones técnicas y las actuaciones pendientes.

El proyecto conserva una finalidad exclusivamente educativa y no constituye un servicio oficial del Ayuntamiento de Sevilla.
