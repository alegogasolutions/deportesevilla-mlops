
# 05 - Contrato HTTP MLOps

## 1. Objetivo

Publicar DeporteSevilla AI mediante una API REST con FastAPI,
reutilizando el agente multiagente y el RAG del Project Break 2.

## 2. Arquitectura

- FastAPI: exposición del agente mediante HTTP.
- LangGraph: ejecución del agente existente.
- PostgreSQL y SQLModel: historial persistente.
- PostgresSaver: checkpoints persistentes de la API.
- Docker: empaquetado de API, agente y RAG.
- Render: despliegue público.
- Streamlit: cliente HTTP independiente.

## 3. Endpoints

| Método | Ruta | Autenticación |
|---|---|---|
| GET | /health | No |
| GET | /docs | No |
| POST | /ask | API key |
| POST | /approve | API key |
| GET | /threads/{thread_id}/messages | API key |

## 4. Esquemas Pydantic

### AskIn

- pregunta: string obligatorio, no vacío.
- thread_id: string obligatorio, no vacío.
- auto_aprobar: boolean, por defecto true.

### AskOut

- respuesta: string.
- thread_id: string.
- done: boolean.
- pendiente_hitl: boolean.
- error: string o null.

### ApproveIn

- thread_id: string obligatorio.
- aprobado: boolean obligatorio.

### MessageOut

- role: user o assistant.
- content: string.
- created_at: fecha y hora.

## 5. Comportamiento del agente

- Reutilizar el grafo y las herramientas del PB2.
- Mantener la allowlist y los límites de ejecución.
- Con auto_aprobar=true, resolver automáticamente el HITL.
- Con auto_aprobar=false, devolver la propuesta pendiente.
- POST /approve permite aprobar o rechazar la propuesta.
- Reutilizar el thread_id durante la conversación.
- Impedir nuevos turnos mientras exista un HITL pendiente.
- No ejecutar el agente directamente desde Streamlit.

## 6. Persistencia

- PostgreSQL como almacenamiento del historial.
- Tablas Conversation y Message.
- Guardar usuario y asistente al cerrar el turno.
- Guardar ambos mensajes en una única transacción.
- Evitar duplicados al repetir una aprobación.
- Recuperar mensajes ordenados cronológicamente.
- Aislar el historial por thread_id.
- Mantener el historial después de un redeploy.

La API utiliza PostgresSaver para almacenar los checkpoints de LangGraph en PostgreSQL.

La tabla `human_reviews` permite gestionar el estado de las revisiones humanas y recuperar ejecuciones pendientes.

El cierre de un turno registra los mensajes y el estado de revisión dentro de una transacción.

MemorySaver se conserva para las ejecuciones locales compatibles.

La recuperación de revisiones pendientes tras reiniciar Docker se ha validado localmente. La recuperación de una revisión pendiente tras un redespliegue remoto no ha quedado plenamente verificada.

El historial SQL no implica memoria contextual del LLM.

## 7. Seguridad y errores

| Código | Comportamiento |
|---|---|
| 200 | Petición procesada correctamente |
| 401 | API key ausente o incorrecta |
| 404 | Revisión pendiente inexistente |
| 409 | Conflicto con un turno pendiente |
| 422 | Datos de entrada inválidos |
| 429 | Límite de peticiones superado |
| 503 | Servicio no disponible, agente ocupado o API_KEY sin configurar |
| 504 | Tiempo máximo de ejecución superado |

La clave API se recibe mediante el parámetro de consulta `api_key`.

Las rutas protegidas incorporan un mecanismo de limitación de peticiones.

CORS es configurable mediante variables de entorno.

El servicio admite una ejecución activa del agente por proceso. Las solicitudes concurrentes adicionales pueden recibir HTTP 503.

La transmisión de credenciales mediante parámetros de consulta constituye una limitación de seguridad, debido a su posible exposición en historiales, herramientas de diagnóstico o registros externos.

Las credenciales deben mantenerse fuera del código fuente y renovarse cuando exista una exposición accidental.

## 8. Registros

Cada petición protegida registrará:

- Método HTTP.
- Ruta sin parámetros de consulta.
- thread_id.
- duration_ms.
- Código de estado.

No se registrarán claves API, credenciales ni DATABASE_URL.

## 9. Variables de entorno

- DATABASE_URL
- API_KEY
- GEMINI_API_KEY
- CORS_ORIGINS
- ASK_TIMEOUT_SECONDS
- RATE_LIMIT_PER_MINUTE
- PORT
- API_BASE_URL (cliente Streamlit)

Los secretos permanecerán fuera del repositorio.

## 10. Criterios de aceptación

| Criterio | Estado |
|---|---|
| Swagger disponible sin autenticación | Validado |
| Health comprueba PostgreSQL | Validado |
| Ask ejecuta herramientas reales del PB2 | Validado |
| Aprobación automática funcional | Validado |
| Aprobación manual funcional | Validado |
| Rechazo manual funcional | Validado en local |
| Historial persistente y ordenado | Validado |
| Aislamiento entre conversaciones | Validado en los casos evaluados |
| Respuestas HTTP de seguridad y control | Validación automatizada y funcional |
| Registros sin secretos | Validación limitada |
| Streamlit funciona mediante HTTP | Validado |
| Docker funciona en local | Validado |
| API pública disponible en Render | Validado |
| Redespliegue manual en Render | Validado |
| Recuperación HITL tras reinicio local | Validado |
| Recuperación HITL pendiente tras redespliegue remoto | No plenamente verificado |

### Evidencias de despliegue

- URL: https://deportesevilla-api.onrender.com
- Swagger: https://deportesevilla-api.onrender.com/docs
- Servicio web: Render Free.
- Base de datos: PostgreSQL Free.
- Fecha de validación: 16/12/2026.
- Commit del redespliegue manual: `574d3b4`.
- Duración del redespliegue: 1 minuto y 4 segundos.
- Presupuesto de prueba: 16,00 €.
- Historial recuperado: dos mensajes sin duplicados.

La base de datos gratuita tiene fecha de caducidad el 15/01/2027.

## 11. Fuera de alcance

- Reescribir el grafo del PB2.
- Gestion avanzada del ciclo de vida de checkpoints.
- Kubernetes, Redis y OAuth.
- Desplegar Streamlit en la nube.
- Separar el RAG en otro microservicio.

CI/CD se considera una mejora opcional.
