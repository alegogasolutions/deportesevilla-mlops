# DeporteSevilla AI — Project Break 3: MLOps

**Sistema inteligente multiagente para consultas sobre deporte municipal de Sevilla.**

![Python](https://img.shields.io/badge/Python-3.10-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-REST-009688)
![LangGraph](https://img.shields.io/badge/LangGraph-Multiagent-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Persistence-336791)
![Docker](https://img.shields.io/badge/Docker-Deployment-2496ED)
![Tests](https://img.shields.io/badge/Tests-200%20passed-brightgreen)
![Render](https://img.shields.io/badge/Render-Free%20Tier-purple)

## 1. Descripción del proyecto

DeporteSevilla AI es un proyecto educativo de inteligencia artificial aplicada que facilita la consulta de información deportiva de Sevilla mediante lenguaje natural.

El sistema combina una arquitectura multiagente basada en LangGraph, recuperación aumentada mediante generación (RAG), servicios HTTP, cálculos deterministas, capacidades multimodales y supervisión humana (Human-in-the-Loop).

El Project Break 3 amplía la implementación desarrollada durante el Project Break 2 mediante la incorporación de una API REST, persistencia PostgreSQL, optimización de recursos, empaquetado con Docker y despliegue en la nube.

### Objetivos

- Facilitar el acceso a información deportiva de Sevilla.
- Consultar documentación normativa y económica mediante lenguaje natural.
- Recuperar información sobre instalaciones deportivas.
- Calcular presupuestos de alquiler de pistas de pádel.
- Analizar imágenes deportivas mediante herramientas multimodales.
- Coordinar agentes especializados.
- Incorporar mecanismos de seguridad, trazabilidad y supervisión humana.
- Desplegar el sistema como un servicio HTTP reproducible y optimizado para recursos limitados.

## 2. Estado del proyecto

**Desarrollo y despliegue funcional finalizados.**

Última validación funcional: 16 de diciembre de 2026.

| Componente | Estado |
|---|---|
| Arquitectura multiagente | Implementada |
| Supervisor inteligente | Implementado |
| RAG híbrido | Implementado |
| Embeddings remotos Gemini | Implementados |
| Consultas HTTP de instalaciones | Implementadas |
| Calculadora determinista | Implementada |
| Herramienta multimodal | Implementada en el núcleo |
| Human-in-the-Loop | Implementado |
| API REST con FastAPI | Validada |
| Persistencia PostgreSQL | Validada |
| Checkpoints persistentes | Validados en Docker local |
| Seguridad y control de ejecución | Implementados |
| Docker optimizado | Validado |
| Despliegue en Render | Validado |
| Streamlit como cliente HTTP | Validado |
| Pruebas automatizadas | 200 superadas |

### Acceso al servicio

- [API desplegada en Render](https://deportesevilla-api.onrender.com)
- [Documentación interactiva Swagger](https://deportesevilla-api.onrender.com/docs)
- [Comprobación de salud](https://deportesevilla-api.onrender.com/health)
- [Repositorio GitHub](https://github.com/alegogasolutions/deportesevilla-mlops)

El backend está desplegado en Render mediante un servicio web y una base de datos PostgreSQL del plan gratuito.

Streamlit se ejecuta localmente y se comunica con la API mediante HTTPS.

El servicio gratuito puede suspenderse durante períodos de inactividad, provocando una demora en la primera petición.

## 3. Arquitectura del sistema

La arquitectura separa la presentación, la exposición HTTP, la lógica multiagente, las herramientas especializadas y la persistencia.

```mermaid
flowchart TD
    U[Usuario] --> ST[Streamlit local]
    ST -->|HTTPS| API[FastAPI en Render]
    API --> SEC[Seguridad y control de ejecución]
    SEC --> S[Supervisor LangGraph]
    CLI[Interfaz CLI] --> S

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

### 3.1. Supervisor

Identifica el tipo de consulta, selecciona el agente especializado, extrae los parámetros de los presupuestos y controla el número de iteraciones.

El enrutamiento se realiza mediante reglas deterministas.

### 3.2. Agente documental

Recupera información normativa y económica mediante RAG, identifica fuentes documentales y obtiene las tarifas necesarias para los presupuestos.

### 3.3. Agente de servicios

Consulta instalaciones deportivas mediante HTTP, realiza cálculos deterministas, analiza imágenes en las modalidades compatibles y gestiona errores de servicios externos.

### 3.4. Colaboración entre agentes

En las consultas económicas, el supervisor identifica los parámetros, el agente documental recupera la tarifa y el agente de servicios realiza el cálculo.

Esta separación reduce el riesgo de generar precios sin respaldo documental o delegar operaciones monetarias al modelo generativo.

## 4. Sistema RAG

El sistema utiliza documentación almacenada en `data/raw/`.

| Documento | Formato | Contenido |
|---|---|---|
| `ordenanza_precios.pdf` | PDF | Ordenanza de precios públicos de 2021 |
| `reglamento_imd.pdf` | PDF | Reglamento de instalaciones deportivas de 2018 |
| `informacion_proyecto.md` | Markdown | Información contextual del proyecto |

### Configuración del índice

| Parámetro | Valor |
|---|---|
| Modelo de embeddings configurado | `gemini-embedding-001` |
| Dimensiones | 384 |
| Normalización | L2 |
| Distancia vectorial | Coseno |
| Base de datos vectorial | ChromaDB |
| Colección | `deportesevilla` |
| Fragmentos documentales | 350 |
| Tamaño de fragmentación | 1000 caracteres |
| Solapamiento | 200 caracteres |

La recuperación combina búsqueda semántica, búsqueda léxica BM25, fusión mediante Reciprocal Rank Fusion (RRF) y priorización de términos deportivos.

Las respuestas documentales incorporan referencias a los documentos recuperados y sus páginas.

El índice preconstruido se distribuye con el repositorio y se incorpora a la imagen Docker. Esto evita regenerarlo durante cada despliegue.

El manifiesto `data/rag_manifest.json` registra la configuración del índice y los hashes SHA-256 de los archivos correspondientes.

La comprobación dimensional no demuestra por sí sola la procedencia histórica del modelo utilizado para generar los embeddings.

## 5. Herramientas especializadas

| Herramienta | Funcionalidad |
|---|---|
| RAG documental | Consultas fundamentadas en documentación |
| HTTP | Consulta de instalaciones deportivas |
| Calculadora determinista | Presupuestos mediante tarifas documentales |
| Visión multimodal | Análisis de imágenes deportivas |

La calculadora utiliza `Decimal` de Python para realizar operaciones monetarias.

Actualmente, los presupuestos están limitados a la tarifa AS6 de alquiler de pistas de pádel.

La herramienta HTTP consulta el Censo de Instalaciones Deportivas de Andalucía. Ante errores externos, devuelve una respuesta controlada de indisponibilidad, sin inventar datos.

La herramienta multimodal permanece disponible en el núcleo del proyecto y en las modalidades de ejecución compatibles. El contrato HTTP actual está orientado a consultas textuales.

## 6. Human-in-the-Loop y persistencia

El sistema incorpora interrupciones dinámicas de LangGraph para solicitar una decisión humana antes de finalizar determinadas respuestas.

La API permite dos modalidades:

- `auto_aprobar=true`: resolución automática de la revisión.
- `auto_aprobar=false`: interrupción y espera de aprobación o rechazo.

Las ejecuciones locales compatibles utilizan MemorySaver.

La API utiliza PostgresSaver para conservar los checkpoints de LangGraph en PostgreSQL. También almacena el historial de conversaciones y el estado de las revisiones humanas mediante la tabla `human_reviews`.

Cada conversación se identifica mediante `thread_id`.

La finalización de un turno registra los mensajes y el estado de revisión dentro de una transacción.

Se ha validado la recuperación de una revisión pendiente después de reiniciar Docker local, así como la recuperación del historial sin duplicados en los casos evaluados.

La recuperación de una revisión pendiente tras un redespliegue remoto no ha quedado plenamente verificada.

El historial persistente no implica memoria contextual acumulativa automática del modelo.

## 7. Tecnologías utilizadas

| Tecnología | Finalidad |
|---|---|
| Python | Lenguaje de programación |
| LangGraph | Orquestación multiagente |
| Google Gemini | Generación, embeddings y visión |
| Google Gen AI SDK | Comunicación con Gemini |
| ChromaDB | Almacenamiento vectorial |
| BM25 | Recuperación léxica |
| FastAPI | Exposición de la API REST |
| Pydantic | Validación de datos |
| PostgreSQL | Persistencia de conversaciones y revisiones |
| SQLModel | Gestión de datos relacionales |
| PostgresSaver | Persistencia de checkpoints |
| Streamlit | Interfaz gráfica |
| Uvicorn | Servidor ASGI |
| Docker | Empaquetado y despliegue |
| Render | Alojamiento en la nube |
| pytest | Pruebas automatizadas |
| Git y GitHub | Control de versiones |

## 8. Estructura principal del proyecto

```text
deportesevilla-mlops/
├── data/
│   ├── raw/
│   ├── chroma/
│   ├── images/
│   └── rag_manifest.json
├── entregables/
│   └── informe_decisiones.md
├── front/
│   └── streamlit_app.py
├── rag/
├── specs/
│   ├── 01_producto.md
│   ├── 02_requisitos.md
│   ├── 03_arquitectura.md
│   ├── 04_criterios_aceptacion.md
│   └── 05_contrato_api_mlops.md
├── src/
│   ├── tools/
│   ├── graph.py
│   ├── state.py
│   ├── seguridad.py
│   ├── embed.py
│   ├── retrieve.py
│   └── gemini_client.py
├── tests/
├── app.py
├── cli_agentes.py
├── main.py
├── Dockerfile
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

El árbol representa los componentes principales y no constituye un inventario exhaustivo de todos los archivos.

## 9. Instalación y configuración

Las instrucciones siguientes están orientadas a Windows y PowerShell.

### 9.1. Requisitos previos

- Python 3.10.11, versión utilizada durante la validación.
- Git.
- Conexión a Internet.
- Clave API válida de Google Gemini.
- PostgreSQL para ejecutar el backend local.
- Docker, si se utiliza la modalidad de ejecución mediante contenedores.

### 9.2. Clonar el repositorio

```powershell
git clone -b feature/low-memory-deployment https://github.com/alegogasolutions/deportesevilla-mlops.git

cd deportesevilla-mlops
```

### 9.3. Crear el entorno virtual

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### 9.4. Instalar dependencias

```powershell
python -m pip install -r requirements.txt

python -m pip check
```

### 9.5. Configurar las variables de entorno

Si todavía no existe un archivo `.env`:

```powershell
Copy-Item .env.example .env
```

Editar el archivo `.env` utilizando valores propios.

```dotenv
GEMINI_API_KEY=TU_CLAVE_GEMINI
API_KEY=TU_CLAVE_PRIVADA
DATABASE_URL=TU_URL_POSTGRESQL
API_BASE_URL=http://127.0.0.1:8000
ASK_TIMEOUT_SECONDS=120
RATE_LIMIT_PER_MINUTE=20
CORS_ORIGINS=http://localhost:8501
PORT=8000
```

| Variable | Finalidad |
|---|---|
| `GEMINI_API_KEY` | Acceso a Google Gemini |
| `API_KEY` | Autenticación de la API |
| `DATABASE_URL` | Conexión PostgreSQL |
| `API_BASE_URL` | Dirección del backend para Streamlit |
| `ASK_TIMEOUT_SECONDS` | Tiempo máximo de ejecución |
| `RATE_LIMIT_PER_MINUTE` | Límite de peticiones |
| `CORS_ORIGINS` | Orígenes HTTP permitidos |
| `PORT` | Puerto del servidor |

La clave de Gemini puede obtenerse en [Google AI Studio](https://aistudio.google.com/apikey).

Los valores anteriores son ejemplos de configuración. No deben incorporarse credenciales reales al repositorio.

### 9.6. Índice documental

El repositorio incluye un índice ChromaDB preconstruido, por lo que no es necesario regenerarlo para la ejecución ordinaria.

Si se modifica el corpus o se necesita reconstruir el índice, detener primero los procesos que lo estén utilizando.

Conservar una copia de respaldo del índice anterior:

```powershell
Move-Item -Path .\data\chroma -Destination "$env:TEMP\deportesevilla_chroma_$(Get-Date -Format yyyyMMdd_HHmmss)"
```

Ejecutar la indexación:

```powershell
python main.py indexar
```

Validar la recuperación documental:

```powershell
python -m pytest test_indice_tarifas.py tests/test_retrieve.py -v
```

La generación de embeddings requiere acceso a Gemini y está sujeta a sus cuotas y disponibilidad.

## 10. Ejecución de la aplicación

### 10.1. Backend local

Con PostgreSQL disponible y las variables de entorno configuradas:

```powershell
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Documentación interactiva:

http://127.0.0.1:8000/docs

### 10.2. Streamlit con backend local

Desde otra terminal, con el entorno virtual activado:

```powershell
$env:API_BASE_URL = "http://127.0.0.1:8000"

python -m streamlit run front/streamlit_app.py
```

### 10.3. Streamlit con backend remoto

```powershell
$env:API_BASE_URL = "https://deportesevilla-api.onrender.com"

python -m streamlit run front/streamlit_app.py
```

La variable `API_KEY` debe contener la clave configurada en el backend correspondiente.

Abrir la interfaz en:

http://localhost:8501

### 10.4. Interfaz de línea de comandos

```powershell
python cli_agentes.py
```

La CLI conserva la modalidad de ejecución directa del sistema multiagente y permite gestionar la revisión humana.

### 10.5. Ejecución mediante Docker

Construir la imagen:

```powershell
docker build -t deportesevilla-mlops:gemini-v2 .
```

Ejecutar el contenedor:

```powershell
docker run --rm --name deportesevilla-api --env-file .env -e PORT=8000 -p 8000:8000 deportesevilla-mlops:gemini-v2
```

La dirección configurada en `DATABASE_URL` debe ser accesible desde el contenedor. Si PostgreSQL se ejecuta en el equipo anfitrión mediante Docker Desktop, puede ser necesario utilizar `host.docker.internal` en lugar de `localhost`.

## 11. Contrato HTTP

| Método | Ruta | Autenticación | Función |
|---|---|---|---|
| GET | `/health` | No | Estado del servicio y PostgreSQL |
| GET | `/docs` | No | Documentación Swagger |
| POST | `/ask` | Sí | Ejecutar una consulta |
| POST | `/approve` | Sí | Aprobar o rechazar una propuesta |
| GET | `/threads/{thread_id}/messages` | Sí | Recuperar el historial |

Las rutas protegidas reciben la clave mediante el parámetro de consulta `api_key`.

### Ejemplo de petición a `/ask`

```json
{
  "pregunta": "Calcula el presupuesto de una pista de pádel durante 2 horas con iluminación.",
  "thread_id": "demo-001",
  "auto_aprobar": false
}
```

### Ejemplo de petición a `/approve`

```json
{
  "thread_id": "demo-001",
  "aprobado": true
}
```

### Códigos HTTP

| Código | Significado |
|---|---|
| 200 | Petición procesada |
| 401 | Clave API ausente o incorrecta |
| 404 | Revisión pendiente inexistente |
| 409 | Conflicto con un turno pendiente |
| 422 | Datos de entrada inválidos |
| 429 | Límite de peticiones superado |
| 503 | Servicio no disponible o agente ocupado |
| 504 | Tiempo máximo de ejecución superado |

El contrato completo se encuentra en [SDD 05 — Contrato HTTP MLOps](specs/05_contrato_api_mlops.md).

## 12. Ejemplos de uso

### Consulta documental

> ¿Qué establece el reglamento sobre las reservas de pistas deportivas?

### Consulta de instalaciones

> ¿Qué instalaciones deportivas tienen piscina en Sevilla?

### Presupuesto de pádel

> ¿Cuánto cuesta reservar una pista de pádel durante 2 horas con iluminación?

Resultado obtenido durante la validación:

| Concepto | Valor |
|---|---:|
| Duración | 120 minutos |
| Bloques de facturación | 4 |
| Precio base por bloque | 2,50 € |
| Suplemento de iluminación | 1,50 € |
| Precio total por bloque | 4,00 € |
| **Presupuesto total** | **16,00 €** |

Los importes corresponden a la documentación indexada y no constituyen una confirmación de los precios vigentes.

## 13. Optimización MLOps

La versión inicial utilizaba embeddings locales mediante Sentence Transformers y PyTorch.

Para reducir el consumo de recursos y facilitar el despliegue en planes gratuitos, se migró a embeddings remotos de Gemini.

### Comparación del tamaño de la imagen Docker

| Versión | Tamaño aproximado |
|---|---:|
| PyTorch original | 3,82 GB |
| Gemini v1 | 1,50 GB |
| Gemini v2 | 1,51 GB |

**Reducción aproximada del tamaño de la imagen: 60,5 %.**

La versión Gemini v2 incorpora persistencia de checkpoints y revisiones humanas.

### Benchmark local

| Indicador | Gemini v1 | Gemini v2 |
|---|---:|---:|
| Consultas correctas | 6/6 | 6/6 |
| Latencia media | 5,50 s | 7,98 s |
| Mediana | 4,04 s | 5,90 s |
| Memoria observada | 153,3 MiB | 151,4 MiB |

La versión final se evaluó localmente con un límite de 512 MiB de memoria y 0,1 CPU.

No se observaron errores por agotamiento de memoria durante las pruebas. Las mediciones representan observaciones puntuales, no valores máximos de consumo.

La prueba de concurrencia produjo una petición correcta y dos respuestas HTTP 503, de acuerdo con el mecanismo de exclusión de ejecuciones simultáneas.

Los resultados corresponden a un conjunto reducido de consultas y no constituyen una prueba exhaustiva de carga.

## 14. Pruebas automatizadas

El proyecto dispone de pruebas unitarias, de integración y de validación de herramientas reales y simuladas.

### Evolución de resultados

| Fase | Pruebas superadas |
|---|---:|
| Implementación inicial PB2 | 144 |
| Integración de seguridad | 168 |
| Integración MLOps | 198 |
| Persistencia HITL definitiva | 200 |

### Resultado final

```text
200 passed, 1 warning in 32.18s
```

La advertencia corresponde a una deprecación relacionada con una dependencia de telemetría.

Para ejecutar las pruebas:

```powershell
python -m pytest -v
```

La validación completa con servicios reales se realizó habilitando:

```powershell
$env:RUN_REAL_TESTS = "1"

python -m pytest -v
```

Las pruebas que utilizan servicios reales requieren las credenciales correspondientes, conexión a Internet y una base de datos PostgreSQL aislada para pruebas.

No debe utilizarse la base de datos de producción para ejecutar pruebas que puedan modificar o eliminar información.

Las pruebas multimodales que dependen de `data/images/pista.jpeg` requieren una imagen local propia o con permiso de uso. La imagen utilizada durante el desarrollo no se distribuye por no haberse verificado su licencia.

### Evaluación de criterios de aceptación

| Resultado | Criterios | Total |
|---|---|---:|
| Validado | CA02, CA03, CA04, CA05, CA06, CA08, CA11, CA12 | 8 |
| Equivalencia funcional | CA01, CA07, CA09 | 3 |
| Parcial | CA10 | 1 |
| Validación limitada | CA13 | 1 |

La superación de las pruebas no implica una cobertura del código del 100 % ni el cumplimiento íntegro de todos los criterios originales.

Las evidencias detalladas se encuentran en [SDD 04 — Criterios de aceptación](specs/04_criterios_aceptacion.md).

## 15. Despliegue en Render

El backend se encuentra desplegado mediante un Web Service con runtime Docker y una base de datos PostgreSQL.

### Configuración

- Rama: `feature/low-memory-deployment`.
- Runtime: Docker.
- Plan del servicio web: Free.
- Plan PostgreSQL: Free.
- Ruta de comprobación de salud: `/health`.
- Una instancia y un proceso servidor.
- Puerto asignado por Render mediante `PORT`.
- Credenciales configuradas mediante variables de entorno.

### Evidencias de validación

| Comprobación | Resultado |
|---|---|
| Construcción remota de Docker | Correcta |
| Arranque de FastAPI | Correcto |
| Conexión PostgreSQL | Correcta |
| Swagger | Disponible |
| Consulta remota de presupuesto | 16,00 € |
| Aprobación humana | Correcta |
| Recuperación del historial | HTTP 200 |
| Mensajes recuperados | 2, sin duplicados |
| Streamlit conectado mediante HTTPS | Correcto |
| Redespliegue manual | Correcto |
| Duración del redespliegue | 1 minuto y 4 segundos |

La recuperación de una revisión pendiente tras un redespliegue remoto no ha quedado plenamente verificada.

La base de datos gratuita tiene fecha de caducidad el 15 de enero de 2027. Su continuidad requerirá gestionar la persistencia antes de esa fecha.

## 16. Seguridad y privacidad

El sistema incorpora:

- Credenciales mediante variables de entorno.
- Exclusión del archivo `.env` del repositorio.
- Autenticación mediante clave API.
- Comparación segura de claves.
- Validación de parámetros de entrada.
- Limitación de peticiones.
- Control de tiempos de ejecución.
- Exclusión de ejecuciones simultáneas del agente.
- Allowlist centralizada de herramientas.
- Control de iteraciones.
- Gestión controlada de errores.
- Registros HTTP sin parámetros de consulta.
- Supervisión humana.

La allowlist protege las llamadas explícitas del grafo, pero no constituye un sandbox general de Python.

La autenticación mediante parámetros de consulta presenta limitaciones, ya que las credenciales pueden quedar expuestas en historiales o herramientas externas.

La revisión de secretos en Git no ha sido exhaustiva. La renovación de las credenciales expuestas durante la configuración permanece pendiente.

Las consultas documentales y las imágenes analizadas pueden enviarse a Google Gemini. No deben utilizarse datos personales o confidenciales sin autorización.

## 17. Limitaciones

- Proyecto educativo sin vinculación oficial con el Ayuntamiento de Sevilla.
- Vigencia de la documentación normativa y económica no verificada.
- Presupuestos limitados a la tarifa AS6.
- Enrutamiento determinista con limitaciones ante consultas ambiguas.
- Posibilidad de errores en las respuestas generativas.
- Dependencia de Gemini y de servicios HTTP externos.
- Una ejecución activa del agente por proceso.
- Sin validación exhaustiva de múltiples procesos.
- Sin medición exhaustiva de picos de memoria.
- Sin garantía de recuperación ante cualquier fallo inesperado.
- Sin memoria contextual acumulativa automática.
- Sin ciclo de corrección de una propuesta rechazada dentro de la misma ejecución.
- Propuesta HITL visible antes de su aprobación.
- Recuperación HITL tras redespliegue remoto no plenamente verificada.
- Sin auditoría estructurada persistente de todas las herramientas.
- Restricciones y arranques en frío del alojamiento gratuito.
- Caducidad de PostgreSQL gratuito el 15/01/2027.
- Permisos de redistribución de los PDF oficiales pendientes de verificar.

## 18. Mejoras futuras

- Actualización y verificación de la documentación normativa.
- Ampliación de modalidades deportivas y tarifas.
- Mejora del enrutamiento y extracción de parámetros.
- Evaluación sistemática de la calidad del RAG.
- Incorporación de fuentes alternativas para servicios externos.
- Autenticación mediante cabeceras HTTP y gestión avanzada de usuarios.
- Ampliación de pruebas y medición de cobertura.
- Integración y despliegue continuos.
- Auditoría estructurada de las ejecuciones.
- Corrección iterativa de propuestas rechazadas.
- Gestión avanzada del ciclo de vida de checkpoints.
- Evaluación de carga y recuperación ante fallos.
- Renovación de credenciales y revisión exhaustiva de secretos.

## 19. Desarrollo dirigido por especificaciones (SDD)

El proyecto utiliza especificaciones para definir el producto, los requisitos, la arquitectura, los criterios de aceptación y el contrato HTTP.

Se conservan los criterios originales y se documentan las diferencias entre el diseño inicial y la implementación definitiva.

| Documento | Contenido |
|---|---|
| [SDD 01 — Producto](specs/01_producto.md) | Definición y alcance |
| [SDD 02 — Requisitos](specs/02_requisitos.md) | Requisitos funcionales y técnicos |
| [SDD 03 — Arquitectura](specs/03_arquitectura.md) | Diseño e implementación |
| [SDD 04 — Criterios de aceptación](specs/04_criterios_aceptacion.md) | Validaciones y evidencias |
| [SDD 05 — Contrato HTTP MLOps](specs/05_contrato_api_mlops.md) | Especificación de la API |
| [Informe de decisiones](entregables/informe_decisiones.md) | Evolución, decisiones y resultados |

## 20. Fuentes de información

- [Instituto Municipal de Deportes de Sevilla](https://imd.sevilla.org/)
- [Censo de Instalaciones Deportivas de Andalucía](https://www.juntadeandalucia.es/datosabiertos/portal/dataset/censo-de-instalaciones-deportivas)

Los resultados del censo pueden incluir instalaciones públicas y privadas. No se garantiza su disponibilidad, horario, titularidad ni acceso público.

## 21. Conclusión

DeporteSevilla AI integra inteligencia artificial generativa, arquitectura multiagente, recuperación documental, herramientas deterministas, supervisión humana y prácticas MLOps en una aplicación funcional.

La evolución del proyecto ha permitido reducir significativamente el tamaño de la imagen Docker, incorporar persistencia PostgreSQL, superar 200 pruebas automatizadas y desplegar el backend en un entorno de recursos limitados.

El sistema demuestra la aplicación práctica de técnicas de ingeniería de software e inteligencia artificial, manteniendo una separación clara entre los resultados validados y las limitaciones pendientes.

**DeporteSevilla AI tiene una finalidad exclusivamente educativa. No realiza reservas reales ni operaciones económicas y no sustituye la información oficial de los organismos públicos.**