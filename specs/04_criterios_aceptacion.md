SDD 04 — Criterios de aceptación (v2.2)
1. Introducción
Este documento recoge los criterios de aceptación originales
de DeporteSevilla AI y su evaluación respecto a la implementación
desarrollada.

Se conservan los identificadores CA01 a CA13 y la formulación
original de cada criterio para garantizar la trazabilidad.

La evaluación distingue entre:
- Validado: existe evidencia de funcionamiento del criterio.
- Equivalencia funcional: la finalidad se satisface mediante
  una implementación diferente de la prevista inicialmente.
- Parcial: existe una implementación relacionada, pero quedan
  aspectos pendientes de comprobar o desarrollar.
- Validación limitada: las comprobaciones realizadas no permiten
  garantizar el cumplimiento en todos los escenarios.
2. Criterios de aceptación
CA01 — Indexación documental
Criterio original:

Indexar corpus con al menos dos formatos y metadatos source.

Implementación:
- Procesamiento de documentos PDF y Markdown.
- Extracción de texto.
- Fragmentación documental.
- Generación de embeddings.
- Almacenamiento persistente en ChromaDB.
- Conservación de metadatos de fuente y página.
Evidencias:
- ordenanza_precios.pdf.
- reglamento_imd.pdf.
- informacion_proyecto.md.
- 350 fragmentos documentales indexados.
- test_tarifas_pdf.py.
- test_indice_tarifas.py.
- tests/test_retrieve.py.
Resultado: equivalencia funcional.
Observación:

La implementación utiliza los campos fuente y pagina
en lugar del campo source previsto inicialmente.

El índice se regeneró desde cero tras mover el anterior a una carpeta temporal de respaldo. El comando python main.py indexar almacenó 350 fragmentos. Las 16 pruebas de test_indice_tarifas.py y tests/test_retrieve.py se superaron en 16,45 segundos. Se mantiene la equivalencia funcional por los nombres de los metadatos. Posteriormente se validó la construcción de la imagen Docker desde una copia limpia del repositorio y mediante el proceso de construcción remoto de Render. El índice preconstruido contiene 350 fragmentos documentales con embeddings de 384 dimensiones.

La instalación manual completa desde un clon independiente no se ha validado específicamente.

CA02 — Respuesta fundamentada
Criterio original:

Pregunta in-corpus devuelve respuesta fundamentada y fuente.

Implementación:
- Recuperación semántica y léxica.
- Fusión de resultados mediante RRF.
- Generación contextualizada mediante Gemini.
- Referencias a documentos y páginas.
- Recuperación de tarifas documentales.
Evidencias:
- test_rag_tool.py.
- test_retrieve_hibrido.py.
- tests/test_retrieve.py.
- test_tarifas.py.
- Pruebas manuales de consultas documentales.
Resultado: validado para los casos evaluados.
Observación:

La presencia de fuentes recuperadas no garantiza que todas
las afirmaciones generadas estén correctamente fundamentadas.
CA03 — Abstención
Criterio original:

Pregunta fuera de corpus provoca abstención explícita.

Implementación:
- Validación de preguntas vacías.
- Abstención cuando no se recuperan documentos.
- Instrucciones al modelo para reconocer información
  documental insuficiente.
- Gestión de consultas no reconocidas.
Evidencias automatizadas:
- test_rag_tool.py.
- tests/test_retrieve.py.
Evidencias de pruebas manuales reales:

  Consulta        Resultado
¿Cuál es la capital de Japón?   Abstención correcta
¿Cuál es el precio del abono de transporte de Madrid?   Abstención correcta
¿Cuál será la tarifa de pádel en 2050?  Abstención correcta
Las tres consultas se ejecutaron directamente mediante
la herramienta consultar_documentos, utilizando el índice
vectorial real y el modelo Gemini.

En los tres casos se recuperaron fragmentos documentales,
pero el modelo reconoció que la información disponible
no permitía responder a la pregunta.

Resultado: validado para los casos evaluados.

Observaciones:
- Las tres pruebas manuales finalizaron correctamente.
- No se inventaron respuestas ni precios.
- El estado técnico ok no distingue una abstención
  de una respuesta documental fundamentada.
- Las fuentes devueltas pueden incluir documentos
  recuperados que no permiten responder a la consulta.
- En la segunda prueba, las referencias no respetaron el formato
  de documento y página establecido en el prompt.
- No se garantiza la abstención en todos los escenarios
  posibles.
CA04 — Herramientas independientes
Criterio original:

Cada una de las cuatro categorías de herramientas funciona
aisladamente.

Implementación:
1. Herramienta RAG.
2. Herramienta HTTP.
3. Herramienta auxiliar determinista.
4. Herramienta multimodal.
Evidencias:

   Categoría       Archivos de pruebas
RAG     test_rag_tool.py, test_retrieve_hibrido.py
HTTP    test_http_tool.py, test_instalaciones.py
Determinista    test_calculadora.py, test_presupuesto.py
Multimodal      test_vision.py

Resultado: validado.

Las herramientas disponen de pruebas independientes
y pruebas de integración con el grafo.
CA05 — Restricción de herramientas
Criterio original:

Herramienta no permitida es bloqueada por código Python.

Implementación:
- Allowlist centralizada en src/seguridad.py mediante MappingProxyType y frozenset.
- Permisos explícitos por agente y denegación por defecto.
- Validación previa mediante ejecutar_herramienta.
- Excepción HerramientaNoAutorizada ante una denegación.
- Integración de las seis llamadas explícitas a herramientas en src/graph.py.
- Finalización controlada con estado herramienta_no_autorizada, sin revisión humana.
- Enrutamiento determinista, sin selección arbitraria de herramientas por el modelo.
Permisos:
- Supervisor: extraer_parametros_presupuesto.
- Documental: consultar_documentos y consultar_tarifa_padel.
- Servicios: consultar_instalaciones, calcular_presupuesto_padel y analizar_imagen.
Evidencias:
- src/seguridad.py y src/graph.py.
- test_seguridad.py: 17 pruebas de permisos, denegación e inmutabilidad.
- test_seguridad_integracion.py: 7 pruebas de ejecución autorizada, bloqueo previo y bloqueo integrado.
- Ejecución conjunta de test_seguridad.py y test_graph.py: 21 pruebas superadas.
- Regresión completa: 168 pruebas superadas.
Resultado: validado para los casos evaluados.

Observaciones:
- La prueba integrada simula una denegación en la ruta documental y verifica que la herramienta no se ejecuta y que no se produce una interrupción de revisión humana.
- No se ha comprobado individualmente el bloqueo integrado de las seis llamadas.
- La autorización se basa en nombres explícitos asociados a funciones por el código de confianza; no verifica la identidad del callable ni constituye un aislamiento general de Python.
CA06 — Gestión de errores HTTP
Criterio original:

Error HTTP activa fallback local o error controlado.

Implementación:
- Control de tiempos de espera.
- Gestión de errores de conexión.
- Gestión de errores HTTP.
- Gestión de respuestas JSON inválidas.
- Respuesta local de indisponibilidad.
- Finalización controlada del grafo.
Evidencias:
- test_http_tool.py.
- test_instalaciones.py.
- test_graph_servicios.py.
Casos evaluados:
- Respuesta correcta.
- Error de conexión.
- Timeout.
- Error HTTP 503.
- JSON inválido.
- Ausencia de resultados.
Resultado: validado.
Observación:

El fallback informa de la indisponibilidad del servicio.

No recupera datos de una fuente alternativa, pero satisface
la opción de error controlado contemplada en el criterio.
CA07 — Control de iteraciones
Criterio original:

MAX_STEPS y MAX_ITER detienen bucles de forma controlada.

Implementación:

MAX_ITERACIONES = 4
El supervisor y los especialistas comprueban el contador
antes de ejecutar sus operaciones.

Adicionalmente, las interfaces configuran:
recursion_limit = 10

Evidencias:
- test_graph.py.
- Pruebas de integración del grafo.
- Validaciones manuales del contador de iteraciones.
Resultado: equivalencia funcional para el límite
de iteraciones validado.
Observación:

La implementación utiliza mecanismos diferentes
de las constantes previstas inicialmente.

El contador representa ejecuciones del supervisor
y los especialistas, no todas las llamadas internas
a herramientas o servicios externos.

El límite de recursión está configurado, pero no se ha validado mediante una prueba específica de agotamiento ni su tratamiento controlado. Las cuatro pruebas existentes de test_graph.py comprueban el límite del supervisor, documental, servicios y colaboración. Se conserva la equivalencia funcional sin ampliar el código.
CA08 — Trazabilidad de ejecución
Criterio original:

Una consulta produce traza del supervisor,
especialistas y herramientas.

Implementación:
- Mensajes de ejecución del supervisor.
- Identificación de especialistas.
- Estado de las herramientas y registros de autorización por agente.
- Contador de iteraciones.
- Fuentes documentales recuperadas.
- Información de errores.
- Resultado de revisión humana.
Evidencias:
- Ejecuciones manuales de CLI.
- Información de ejecución en Streamlit.
- Pruebas de integración del grafo.
- Estado compartido de LangGraph.
Resultado: validado para la ejecución evaluada.
Observación:

Existe trazabilidad básica mediante mensajes
de ejecución y campos del estado.

No existe una auditoría estructurada y persistente
de todas las decisiones y llamadas a herramientas.

La ejecución manual de python cli_agentes.py con la consulta «Calcula el presupuesto para alquilar una pista de pádel durante 2 horas con iluminación.» mostró la selección del agente documental, la recuperación de la tarifa AS6, su transferencia a servicios, la calculadora y las tres autorizaciones (extraer_parametros_presupuesto, consultar_tarifa_padel y calcular_presupuesto_padel). La revisión humana fue aprobada, con resultado de 16,00 €, estado ok y 3 iteraciones. Esta evidencia satisface la traza solicitada para el caso evaluado; no existe una prueba automatizada específica de trazas.
CA09 — Interrupción humana
Criterio original:

El grafo se detiene antes de aplicar esperando
decisión humana.

Implementación:
- Nodo revision_humana.
- Interrupción dinámica mediante interrupt().
- Presentación de la respuesta propuesta.
- Solicitud de aprobación o rechazo.
- Reanudación mediante Command.
Evidencias:
- test_hitl.py.
- test_graph_hitl.py.
- test_graph_vision.py.
- Pruebas manuales de CLI y Streamlit.
Resultado: equivalencia funcional.
Observación:

El nodo revision_humana sustituye al nodo aplicar
previsto inicialmente.

Las respuestas con estado técnico correcto requieren
una decisión humana antes de finalizar.

El sistema no realiza acciones externas de reserva,
pago o modificación de datos.
CA10 — Aprobación y rechazo
Criterio original:

Aprobación establece done=True; rechazo mantiene
done=False y admite revisión.

Implementación:

Aprobación:
aprobado = True
estado_revision = "aprobada"
Rechazo:
aprobado = False
estado_revision = "rechazada"
Cuando se aprueba:
- Se conserva la respuesta propuesta.
- Se conservan las fuentes.
- Finaliza la ejecución.
  Cuando se rechaza:
- Se sustituye la respuesta final.
- Se eliminan las fuentes del resultado final.
- Se vacía el presupuesto del resultado final.
- Finaliza la ejecución.
Evidencias:
- test_hitl.py.
- test_graph_hitl.py.
- test_graph_vision.py.
- Validación manual de CLI y Streamlit.
Resultado: parcial.
Observación:

El campo aprobado sustituye funcionalmente al campo
done previsto inicialmente para registrar la decisión.

La aprobación y el rechazo están implementados
y validados.

Después de un rechazo puede iniciarse una nueva consulta.

No existe un ciclo de corrección y nueva revisión
de la misma propuesta dentro de la misma ejecución.
CA11 — Conservación del estado
Criterio original:

Mismo thread_id conserva estado dentro del proceso.

**Implementación:**

- MemorySaver para las ejecuciones locales compatibles.
- PostgresSaver para los checkpoints persistentes de la API.
- PostgreSQL para el historial de conversaciones.
- Tabla `human_reviews` para gestionar revisiones humanas.
- Identificador `thread_id`.
- Conservación del estado durante interrupciones.
- Reanudación mediante Command.
- Separación entre conversaciones.

**Evidencias:**

- Pruebas automatizadas de HITL.
- Pruebas de integración del grafo.
- Pruebas de persistencia PostgreSQL.
- Recuperación de una revisión pendiente tras reiniciar Docker.
- Recuperación del historial mediante la API desplegada en Render.

**Casos evaluados:**

- Conservación del estado durante la interrupción.
- Recuperación del checkpoint.
- Reanudación de la ejecución.
- Aislamiento entre identificadores.
- Reanudación sin repetir la consulta RAG.
- Persistencia tras reiniciar el contenedor local.
- Historial sin duplicados en los casos comprobados.

**Resultado:** validado para los casos evaluados.

**Observación:**

La implementación supera el requisito original de conservación del estado dentro del proceso mediante la incorporación de persistencia PostgreSQL en la API.

La recuperación de una revisión pendiente tras un redespliegue remoto no ha quedado plenamente verificada.

El historial persistente no implica memoria contextual acumulativa automática entre consultas.

CA12 — Contrato común de aplicación
Criterio original:

CLI y Streamlit usan el mismo contrato de aplicación.

Implementación:
- EstadoAgentes como contrato compartido.
- Mismo grafo multiagente.
- Mismas herramientas especializadas.
- Mismos mecanismos de revisión humana.
- Separación entre interfaces y lógica de negocio.
Evidencias:
- src/state.py.
- src/graph.py.
- cli_agentes.py.
- app.py.
- front/streamlit_app.py.
- Contrato HTTP definido mediante FastAPI y Pydantic.
- Validación de Streamlit como cliente HTTP del backend remoto.
- Pruebas manuales de ambas interfaces.
Resultado: validado mediante revisión de la implementación
y pruebas manuales.
CA13 — Seguridad de credenciales
Criterio original:

Ninguna clave privada aparece en Git.

Implementación:
- Credenciales mediante variables de entorno.
- Archivo .env excluido del repositorio.
- Archivo .env.example sin claves privadas.
- Exclusión de archivos de secretos de Streamlit.
- Exclusión de entornos virtuales.
- Exclusión de archivos generados.
Comprobaciones realizadas:
- Revisión del archivo .gitignore.
- Validación mediante git check-ignore.
- Comprobación de archivos ignorados bajo seguimiento.
- Revisión del historial Git de las rutas sensibles.
- Revisión del contenido histórico de .env.example.
Resultado: validación limitada.
Observación:

No se han identificado credenciales en las rutas
sensibles revisadas.

La comprobación no constituye un escaneo exhaustivo
de todos los archivos y objetos del historial Git.

En la revisión final, git status --short no mostró archivos de credenciales; git ls-files -ci --exclude-standard no devolvió resultados. El historial de rutas sensibles remitió al commit inicial 77a29f7, previamente revisado. La búsqueda git grep --untracked -l -E "AIza[0-9A-Za-z_-]{35}" no devolvió coincidencias. Se completa la revisión básica, manteniendo la validación limitada: no cubre todos los formatos de secretos ni todo el historial.
3. Matriz de aceptación
ID	Criterio	Resultado
CA01	Indexación documental	Equivalencia funcional
CA02	Respuesta fundamentada	Validado
CA03	Abstención fuera del corpus	Validado
CA04	Cuatro herramientas independientes	Validado
CA05	Bloqueo de herramientas no permitidas	Validado
CA06	Gestión de errores HTTP	Validado
CA07	Control de iteraciones	Equivalencia funcional
CA08	Trazabilidad	Validado
CA09	Interrupción humana	Equivalencia funcional
CA10	Aprobación, rechazo y revisión	Parcial
CA11	Conservación del estado	Validado
CA12	Contrato común	Validado
CA13	Seguridad de credenciales	Validación limitada


Resumen: 8 criterios validados, 3 con equivalencia funcional, 1 parcial y 1 con validación limitada.
## 4. Inventario histórico de pruebas automatizadas (168 pruebas)
Archivo Número de	pruebas
test_calculadora.py	12
test_gemini.py	6
test_graph.py	4
test_graph_calculadora.py	1
test_graph_hitl.py	2
test_graph_servicios.py	5
test_graph_vision.py	5
test_hitl.py	8
test_http_tool.py	5
test_indice_tarifas.py	7
test_instalaciones.py	10
test_parametros_presupuesto.py	14
test_presupuesto.py	9
test_rag_tool.py	9
test_retrieve_hibrido.py	9
test_seguridad.py	17
test_seguridad_integracion.py	7
test_tarifas.py	11
test_tarifas_pdf.py	6
test_vision.py	12
tests/test_retrieve.py	9
Total	168


5. Resultados de ejecución
Comando utilizado:
python -m pytest -v
Entorno original
- Python: 3.10.11.
- Pruebas recopiladas: 144.
- Pruebas superadas: 144.
- Pruebas fallidas: 0.
- Tiempo de ejecución: 34,69 segundos.
  Entorno virtual independiente
- Python: 3.10.11.
- Dependencias instaladas desde requirements.txt.
- Pruebas recopiladas: 144.
- Pruebas superadas: 144.
- Pruebas fallidas: 0.
- Tiempo de ejecución: 64,99 segundos.
  La validación independiente reutilizó los documentos,
  el índice vectorial y la configuración local existentes.
  Entorno original tras la integración de seguridad (CA05)
- Python: 3.10.11.
- Pruebas superadas: 168.
- Pruebas fallidas: 0 (según el resultado comunicado).
- Tiempo de ejecución: no comunicado.
- Las 24 pruebas nuevas no se han repetido en el entorno virtual independiente.
  Regeneración del índice (CA01)
- Índice anterior conservado como respaldo temporal.
- 350 fragmentos regenerados.
- Comando: python -m pytest test_indice_tarifas.py tests/test_retrieve.py -v.
- Resultado: 16/16 pruebas superadas en 16,45 segundos.
- Son pruebas ya incluidas en las 168, no pruebas adicionales.
6. Validaciones manuales
Interfaz CLI
Casos comprobados:
- Consulta documental.
- Búsqueda de instalaciones deportivas.
- Presupuesto de pádel con iluminación.
- Presupuesto de pádel sin iluminación.
- Duración superior al máximo permitido.
- Parámetros incompletos.
- Análisis multimodal.
- Aprobación y rechazo de respuestas.
  Interfaz Streamlit
  Casos comprobados:
- Introducción de consultas.
- Visualización de respuestas.
- Presentación de fuentes.
- Presupuestos económicos.
- Validación de parámetros.
- Aprobación de respuestas.
- Rechazo de respuestas.
- Análisis de imágenes.
- Consultas de instalaciones deportivas.
  Herramienta RAG: abstención fuera del corpus
- Capital de Japón: abstención correcta.
- Abono de transporte de Madrid: abstención correcta.
- Tarifa de pádel en 2050: abstención correcta.
Resultado: 3 de 3 pruebas manuales superadas mediante consultar_documentos, con recuperación real y Gemini. Estas pruebas no forman parte de las 168 pruebas automatizadas.
Validación manual de trazabilidad (CA08): presupuesto de 120 minutos con iluminación, 16,00 €, tres iteraciones, tres autorizaciones y aprobación humana.
7. Validaciones pendientes y mejoras
- Ampliación de las pruebas de abstención fuera del corpus.
- Ampliación opcional del bloqueo integrado a las restantes rutas de herramientas.
- Validación específica del límite de recursión.
- Auditoría estructurada y persistente de trazas (mejora opcional).
- Posibilidad de corregir una propuesta rechazada dentro
  de la misma ejecución.
- Escaneo exhaustivo de secretos (no realizado; revisión básica completada).
- Validación de una instalación manual completa desde un clon independiente. La construcción Docker desde una copia limpia y el despliegue remoto ya se han comprobado.
- Verificación de las condiciones particulares de redistribución de los PDF normativos oficiales.
- La imagen local data/images/pista.jpeg, procedente de Internet y de licencia desconocida, se excluye mediante data/images/* en .gitignore; la exclusión se comprobó con git check-ignore -v. Para ejecutar las pruebas multimodales que dependen de ella en otra instalación, se requiere una imagen propia o autorizada en esa ruta.
8. Conclusión
DeporteSevilla AI dispone de una implementación funcional
multiagente con RAG, herramientas especializadas,
supervisión humana e interfaces CLI y Streamlit.

Las 144 pruebas automatizadas originales fueron superadas
en dos entornos virtuales. Tras integrar la seguridad, las 168
pruebas automatizadas han sido superadas en el entorno original.
La repetición de la nueva batería en un entorno independiente
queda pendiente.

Adicionalmente, se han superado tres pruebas manuales de
abstención fuera del corpus (CA03), la validación manual de trazabilidad (CA08) y la regeneración del índice con 16 pruebas superadas. La revisión básica de credenciales no detectó coincidencias con el patrón de claves Google examinado.

Los resultados constituyen evidencia del funcionamiento
de los casos evaluados.

No implican una cobertura del código del 100 %
ni el cumplimiento íntegro de todos los criterios
originales de aceptación.

Las diferencias arquitectónicas, limitaciones y aspectos
pendientes se documentan expresamente para garantizar
la transparencia y trazabilidad del proyecto.
9. Documentación relacionada
- [Definición del producto](01_producto.md)
- [Requisitos](02_requisitos.md)
- [Arquitectura](03_arquitectura.md)
- [Informe de decisiones](../entregables/informe_decisiones.md)
- [README del proyecto](../README.md)

## 10. Actualización final de evidencias MLOps

**Fecha:** 16 de diciembre de 2026.

Esta actualización conserva los criterios originales y añade las evidencias obtenidas durante la fase de integración y despliegue MLOps.

| Indicador | Resultado |
|---|---|
| Pruebas automatizadas superadas | 200 |
| Pruebas fallidas | 0 |
| Advertencias | 1 |
| Tiempo de ejecución | 32,18 segundos |
| Fragmentos documentales | 350 |
| Dimensión de embeddings | 384 |
| Consultas secuenciales correctas | 6/6 |
| Latencia media | 7,98 segundos |
| Memoria observada en Docker local | 151,4 MiB |
| Límite de memoria local | 512 MiB |
| Despliegue remoto | Correcto |
| Redespliegue manual | Correcto |

### Actualización de criterios

- **CA01:** índice documental preconstruido y versionado. Construcción Docker reproducible validada.
- **CA02:** respuesta fundamentada y presupuesto de 16,00 € comprobados mediante la API remota.
- **CA09:** interrupción humana validada mediante FastAPI y Streamlit.
- **CA10:** aprobación y rechazo implementados. Se mantiene el resultado parcial por la ausencia de un ciclo de corrección dentro de la misma ejecución.
- **CA11:** persistencia PostgreSQL y recuperación HITL tras reiniciar Docker local.
- **CA12:** integración de Streamlit mediante el contrato HTTP de FastAPI.
- **CA13:** validación limitada de credenciales. La renovación de las claves expuestas durante la configuración permanece pendiente.

### Validación remota

Se ha comprobado el funcionamiento de los siguientes endpoints en Render:

- GET `/health`.
- GET `/docs`.
- POST `/ask`.
- POST `/approve`.
- GET `/threads/{thread_id}/messages`.

Se ha recuperado un historial de dos mensajes sin duplicados y se ha completado una aprobación humana desde Streamlit.

La recuperación de una revisión pendiente tras un redespliegue remoto no ha quedado plenamente verificada.

### Conclusión final

DeporteSevilla AI dispone de una implementación multiagente funcional, optimizada y desplegada en la nube.

Las evidencias obtenidas permiten acreditar el funcionamiento de los escenarios evaluados, manteniendo las limitaciones de los criterios originales.

Las 200 pruebas superadas no equivalen a una cobertura del código del 100 % ni al cumplimiento íntegro de todos los criterios de aceptación.
