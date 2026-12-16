# SDD 01 — Producto (v3.0)

**Proyecto:** DeporteSevilla AI  
**Fase:** Project Break 2 y Project Break 3 — MLOps  
**Fecha de actualización:** 16/12/2026  
**Estado:** Desarrollo y despliegue funcional finalizados.

## 1. Propósito

DeporteSevilla AI es un asistente educativo multiagente para consultas sobre instalaciones, tarifas, abonos y normativa deportiva municipal de Sevilla capital.

El sistema combina inteligencia artificial generativa, recuperación documental RAG, servicios externos, cálculos deterministas, análisis multimodal y supervisión humana.

Su finalidad es facilitar el acceso a información deportiva mediante lenguaje natural, proporcionando respuestas contextualizadas, trazables y revisables.

Durante el Project Break 2 se desarrollaron las capacidades funcionales del sistema multiagente.

Durante el Project Break 3 se incorporaron prácticas de ingeniería de software y MLOps orientadas a la reproducibilidad, la persistencia, la optimización de recursos y el despliegue remoto.

## 2. Objetivos del producto

- Facilitar consultas sobre información deportiva de Sevilla.
- Recuperar información fundamentada en documentos.
- Identificar las fuentes utilizadas en las respuestas.
- Consultar instalaciones mediante servicios externos.
- Calcular presupuestos deportivos mediante operaciones deterministas.
- Incorporar capacidades de análisis multimodal.
- Permitir la revisión humana de las respuestas.
- Conservar el historial y los checkpoints de la API.
- Separar la interfaz de usuario de la lógica de negocio.
- Demostrar la integración de sistemas multiagente con prácticas MLOps.
- Facilitar el despliegue en entornos con recursos limitados.

## 3. Usuarios

El producto está orientado a:

- Ciudadanía que busca información pública sobre servicios deportivos.
- Personas interesadas en consultar instalaciones deportivas de Sevilla.
- Usuarios que desean obtener presupuestos orientativos de alquiler de pistas de pádel.
- Personas interesadas en interpretar imágenes de instalaciones deportivas.
- Estudiantes y docentes interesados en inteligencia artificial, sistemas multiagente y MLOps.
- Desarrolladores interesados en integrar servicios de inteligencia artificial mediante una API REST.

## 4. Dentro del alcance

### 4.1. Recuperación documental

- Consultas documentales mediante RAG.
- Procesamiento de documentos PDF y Markdown.
- Recuperación semántica y léxica.
- Combinación de resultados mediante Reciprocal Rank Fusion.
- Generación contextualizada mediante Google Gemini.
- Referencias a documentos y páginas.
- Abstención ante la ausencia de información documental recuperada.
- Almacenamiento vectorial persistente mediante ChromaDB.
- Utilización de embeddings remotos de Gemini.
- Distribución del índice documental preconstruido.

### 4.2. Herramientas especializadas

- Búsqueda de instalaciones mediante una fuente externa oficial.
- Gestión de errores HTTP mediante una respuesta de respaldo.
- Recuperación documental de tarifas de alquiler de pistas de pádel.
- Cálculo determinista de presupuestos mediante la tarifa AS6.
- Validación de duración, modalidad e iluminación.
- Análisis multimodal de imágenes deportivas en las modalidades de ejecución compatibles.

### 4.3. Arquitectura multiagente

- Coordinación mediante LangGraph.
- Supervisor determinista.
- Agente documental.
- Agente de servicios.
- Colaboración entre especialistas mediante un estado compartido.
- Restricción explícita de herramientas mediante una allowlist por agente.
- Control de iteraciones mediante código Python.
- Interrupción del flujo para la revisión humana.
- Aprobación o rechazo de respuestas propuestas.

### 4.4. Persistencia

- Identificación de conversaciones mediante `thread_id`.
- Almacenamiento del historial mediante PostgreSQL.
- Persistencia de checkpoints mediante PostgresSaver en la API.
- Gestión persistente de revisiones humanas.
- Recuperación del historial mediante HTTP.
- Finalización transaccional de los turnos.
- Recuperación de revisiones pendientes tras reiniciar Docker local.

### 4.5. Integración y MLOps

- Exposición del sistema mediante FastAPI.
- Documentación interactiva mediante Swagger.
- Interfaz Streamlit independiente como cliente HTTP.
- Autenticación mediante clave API.
- Validación de entradas.
- Limitación de peticiones.
- Control de tiempos de ejecución.
- Restricción de ejecuciones simultáneas.
- Empaquetado mediante Docker.
- Optimización de dependencias y tamaño de imagen.
- Versionado del código y del índice documental mediante Git.
- Despliegue del backend en Render.
- Comunicación entre Streamlit y el backend mediante HTTPS.
- Validación mediante pruebas automatizadas y comprobaciones manuales.

## 5. Fuera del alcance

- Realización de reservas reales.
- Procesamiento de pagos.
- Modificación de datos municipales.
- Confirmación de disponibilidad en tiempo real.
- Garantía de vigencia actual de tarifas y normativa.
- Aplicación automática de descuentos y bonificaciones.
- Cálculo de presupuestos para modalidades distintas del pádel.
- Certificación de seguridad o cumplimiento normativo de instalaciones.
- Sustitución de los servicios oficiales de información municipal.
- Gestión avanzada de cuentas y permisos individuales.
- Memoria contextual acumulativa automática de todas las conversaciones.
- Corrección iterativa de una misma propuesta rechazada.
- Subida de imágenes mediante el contrato HTTP definitivo.
- Despliegue público independiente de Streamlit.
- Escalabilidad horizontal validada.
- Garantías de disponibilidad permanente.
- Monitorización avanzada de producción.
- Integración y despliegue continuos completamente automatizados.

## 6. Restricciones

### 6.1. Restricciones funcionales

- Uso exclusivamente educativo.
- Utilización de fuentes públicas.
- RAG nuevo equivalente en magnitud al PB1, como requisito original del proyecto.
- Límite máximo de cuatro iteraciones, controlado mediante Python.
- Presupuestos basados en la documentación económica de 2021, cuya vigencia actual no está verificada.
- Análisis de imágenes limitado a JPG, JPEG, PNG y WEBP.
- Tamaño máximo de imagen de 10 MB.
- Dependencia de la disponibilidad de los servicios externos.
- Revisión de respuestas técnicamente correctas mediante el mecanismo HITL, con posibilidad de aprobación automática en la API.

### 6.2. Restricciones técnicas

- Dependencia de Google Gemini para generación, embeddings y visión.
- Una ejecución activa del agente por proceso de la API.
- MemorySaver temporal en las modalidades locales compatibles.
- PostgreSQL necesario para la persistencia de la API.
- Historial persistente sin incorporación automática de todos los mensajes anteriores al contexto del modelo.
- Contrato HTTP orientado a consultas textuales.
- Dependencia de la conectividad y de las cuotas de servicios externos.

### 6.3. Restricciones de seguridad

- Prohibición de incorporar secretos al repositorio Git.
- Configuración de credenciales mediante variables de entorno.
- Acceso a los endpoints protegidos mediante clave API.
- Restricción de herramientas por agente.
- Ausencia de un sistema avanzado de autorización individual sobre conversaciones.
- Renovación pendiente de las credenciales expuestas durante la configuración del despliegue.
- Permisos de redistribución del corpus documental pendientes de verificar.

### 6.4. Restricciones de alojamiento

El backend se encuentra desplegado mediante los planes gratuitos de Render.

Esta modalidad implica:

- Recursos de ejecución limitados.
- Posibles arranques en frío tras períodos de inactividad.
- Demoras adicionales en las primeras peticiones.
- Ausencia de garantías de disponibilidad permanente.
- Caducidad de PostgreSQL gratuito el 15 de enero de 2027.

La interfaz Streamlit permanece en ejecución local y se comunica con el backend remoto mediante HTTPS.

## 7. Interfaces del producto

### 7.1. CLI

Interfaz de línea de comandos que permite:

- Introducir consultas.
- Proporcionar rutas de imágenes.
- Ejecutar el grafo multiagente.
- Visualizar respuestas y fuentes.
- Aprobar o rechazar propuestas.

La ejecución local compatible utiliza MemorySaver para conservar el estado durante las interrupciones.

### 7.2. Streamlit

Interfaz gráfica ubicada en:

`front/streamlit_app.py`

Funciona como cliente HTTP independiente de FastAPI.

Permite:

- Introducir consultas textuales.
- Comprobar el estado del backend.
- Visualizar respuestas y referencias documentales.
- Gestionar identificadores de conversación.
- Consultar el historial persistente.
- Configurar la aprobación automática.
- Aprobar o rechazar propuestas pendientes.

La dirección del backend se configura mediante `API_BASE_URL`.

La versión HTTP definitiva no incorpora un mecanismo de subida de imágenes.

### 7.3. API REST

La API REST constituye el punto de acceso programático al sistema.

Está implementada mediante FastAPI.

| Método | Endpoint | Funcionalidad |
|---|---|---|
| GET | `/health` | Comprobación del servicio y PostgreSQL |
| GET | `/docs` | Documentación interactiva |
| POST | `/ask` | Realización de consultas |
| POST | `/approve` | Aprobación o rechazo de propuestas |
| GET | `/threads/{thread_id}/messages` | Recuperación del historial |

El contrato completo se documenta en:

[SDD 05 — Contrato HTTP MLOps](05_contrato_api_mlops.md)

## 8. Casos de uso principales

| Caso de uso | Descripción |
|---|---|
| CU01 — Consulta documental | Recuperar información normativa y económica |
| CU02 — Consulta de instalaciones | Buscar instalaciones deportivas mediante un servicio externo |
| CU03 — Presupuesto de pádel | Recuperar la tarifa AS6 y calcular el importe mediante Python |
| CU04 — Análisis multimodal | Interpretar imágenes deportivas desde las modalidades compatibles |
| CU05 — Revisión humana | Aprobar o rechazar una respuesta propuesta |
| CU06 — Historial | Recuperar los mensajes asociados a una conversación |
| CU07 — Recuperación de revisión | Reanudar una revisión pendiente mediante checkpoints persistentes |
| CU08 — Integración HTTP | Utilizar el sistema desde Streamlit, Swagger u otro cliente compatible |
| CU09 — Comprobación de disponibilidad | Consultar el estado de la API y PostgreSQL |

## 9. Arquitectura del producto

El producto separa las siguientes capas:

| Capa | Componentes |
|---|---|
| Presentación | CLI y Streamlit |
| Exposición de servicios | FastAPI |
| Seguridad | Autenticación y control de ejecución |
| Orquestación | LangGraph |
| Inteligencia artificial | Google Gemini |
| Recuperación documental | ChromaDB, BM25 y RRF |
| Herramientas | HTTP, calculadora y visión |
| Supervisión | Human-in-the-Loop |
| Persistencia | PostgreSQL y PostgresSaver |
| Infraestructura | Docker y Render |

La arquitectura detallada se documenta en:

[SDD 03 — Arquitectura](03_arquitectura.md)

## 10. Criterios generales de calidad

- Modularidad del código.
- Separación de responsabilidades.
- Trazabilidad documental.
- Reproducibilidad de la instalación y construcción Docker.
- Gestión controlada de errores.
- Precisión en las operaciones económicas.
- Transparencia sobre las limitaciones del sistema.
- Supervisión humana de los resultados.
- Persistencia de conversaciones y checkpoints.
- Protección de credenciales.
- Control de recursos.
- Validación mediante pruebas automatizadas.
- Documentación de decisiones técnicas.

## 11. Estado de implementación

Las funcionalidades principales del producto han sido implementadas y validadas dentro del alcance académico definido.

### 11.1. Resultados finales

| Indicador | Resultado |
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
| Consultas secuenciales correctas | 6/6 |
| Persistencia PostgreSQL | Validada |
| Recuperación HITL tras reinicio local | Validada |
| Despliegue en Render | Validado |
| Streamlit mediante HTTPS | Validado |

Las mediciones de memoria corresponden a observaciones puntuales y no representan el consumo máximo.

La superación de las pruebas ejecutadas no implica una cobertura completa del código.

### 11.2. Acceso al backend

- API: https://deportesevilla-api.onrender.com
- Swagger: https://deportesevilla-api.onrender.com/docs
- Estado del servicio: https://deportesevilla-api.onrender.com/health

La disponibilidad está condicionada por las restricciones del alojamiento gratuito y los servicios externos.

### 11.3. Limitaciones pendientes

- Recuperación de una revisión HITL pendiente tras redespliegue remoto no plenamente verificada.
- Renovación de credenciales expuestas.
- Verificación de permisos de redistribución documental.
- Continuidad de PostgreSQL antes de su caducidad.
- Evaluación exhaustiva de rendimiento, seguridad y escalabilidad.

## 12. Documentación relacionada

- [README del proyecto](../README.md)
- [SDD 02 — Requisitos](02_requisitos.md)
- [SDD 03 — Arquitectura](03_arquitectura.md)
- [SDD 04 — Criterios de aceptación](04_criterios_aceptacion.md)
- [SDD 05 — Contrato HTTP MLOps](05_contrato_api_mlops.md)
- [Informe de decisiones técnicas](../entregables/informe_decisiones.md)
- [Repositorio GitHub](https://github.com/alegogasolutions/deportesevilla-mlops)

## 13. Declaración de alcance

DeporteSevilla AI constituye una implementación educativa de inteligencia artificial generativa, sistemas multiagente y prácticas MLOps.

El desarrollo y el despliegue funcional se consideran finalizados dentro de los escenarios evaluados.

El proyecto no constituye un servicio oficial del Ayuntamiento de Sevilla, no realiza reservas ni operaciones económicas y no sustituye la consulta directa de las fuentes oficiales.