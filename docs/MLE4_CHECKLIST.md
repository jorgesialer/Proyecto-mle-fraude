# Checklist de entrega MLE IV

Fecha del enunciado: 12 de diciembre de 2026. Implementación sobre `feature/mle4-mlops`, en el mismo repositorio de fraude. El último commit de esa fecha es la referencia indicada por el profesor; la hora límite no se especifica en el PDF.

## Enlaces de entrega comprobados

- [Repositorio](https://github.com/jorgesialer/Proyecto-mle-fraude)
- [Pull Request #4 hacia main](https://github.com/jorgesialer/Proyecto-mle-fraude/pull/4)
- [Swagger público](https://proyecto-mle-fraude.onrender.com/docs)
- [Health público](https://proyecto-mle-fraude.onrender.com/health)
- [Métricas operativas](https://proyecto-mle-fraude.onrender.com/metrics)
- [Docker Hub](https://hub.docker.com/r/jorgesialer05/proyecto-mle-fraude)
- [CI/CD completa verificada](https://github.com/jorgesialer/Proyecto-mle-fraude/actions/runs/49035961008)
- [MLflow: modelo original y evaluación](https://dagshub.com/jorgesialer/Proyecto-mle-riesgo.mlflow/#/experiments/3/runs/5cc382370d9f41eda4e300af13eb1ba1)
- [Release MLE III conservada](https://github.com/jorgesialer/Proyecto-mle-fraude/releases/tag/1.0.0)

## Cumplimiento y evidencia

| Requisito | Resultado | Evidencia |
| --- | --- | --- |
| Problema supervisado y PaySim | Conservado y documentado | README e historial MLE III |
| Diccionario de predict y arquitectura end-to-end | Implementados | README: contrato HTTP y diagramas |
| Mejor modelo .pkl en /app | Recuperado, incluido y verificado | app/model.pkl y model-manifest.json |
| Transformaciones y umbral originales | Conservados | Paridad con referencia del entorno original |
| FastAPI/Pydantic/Swagger | Verificados | 29 pruebas y HTTP público |
| Docker/Dockerignore/Compose | Construidos y ejecutados | CI: API, Prometheus y Grafana |
| CI/CD | Verificada en preview | Pruebas → integración → Docker Hub → hook Render → verificación pública |
| Ruta de publicación desde main | Preparada | deploy.yml; se activará después de fusionar la PR |
| Infraestructura declarativa | Versionada y validada estructuralmente | render.yaml y esquema oficial; servicio actual creado mediante MCP |
| Prometheus | Scrape y ocho consultas verificados | monitoring.json de CI |
| Grafana | Datasource y ocho paneles verificados | Captura real de CI |
| Evidently/PSI/KS/ADWIN | Reutilizados | src/fraud/monitor.py y reportes históricos enlazados en monitoring/ |
| Desempeño del modelo | Histórico conservado | Métricas recalculadas sin diferencias en la auditoría |
| Corte temporal 400/401 | Conservado | 1–250 / 251–300 / 301–400 / 401–743 |
| MLflow y modelo Production | Recuperados y comprobados | fraud-paysim-posttransaction, versión 1 READY/Production |
| Streamlit | Conservado y comprobado | Carga y filtro temporal sin excepciones; cuatro indicadores |
| Seguridad y reproducibilidad | Aplicadas | Secretos en GitHub; modelo por hash; lock runtime; imágenes base por digest; usuario sin privilegios |
| Conclusiones e historial | Actualizados | README y notas de release |
| Numeración final | 2.0.0 elegida y autorizada por el autor | El enunciado no define reutilización de MLE III; se conserva 1.0.0 |
| Cierre formal | Estado consultable en GitHub | PR #4 y release 2.0.0 registran la fusión, el commit y la fecha de publicación |

## Ejecución acreditada

Código probado y desplegado por CI: `95ecd1733ae4fbdaf7c8edd451d8d1e9d8b6ee8c`. Run `49035961008`, con tests, integration y publish-preview aprobados. Hay 29 pruebas: 22 históricas y siete de serving, incluyendo referencia de scores del entorno original. En el contenedor se completaron 200 predicciones HTTP; en Render, otras 40. Estos conteos corresponden a la muestra ilustrativa y no estiman desempeño poblacional.

[Procedencia completa](../evidencias/mle4/ci-cd-95ecd17/provenance.json), [verificación pública](../evidencias/mle4/ci-cd-95ecd17/deployment/deployed-api.json), [consultas Prometheus](../evidencias/mle4/ci-cd-95ecd17/integration/monitoring.json) y [captura Grafana](../evidencias/mle4/ci-cd-95ecd17/integration/grafana.png). Las nuevas revisiones documentales conservan esta evidencia asociada a su commit; para identificar la instancia actual consultar `/health.git_sha` y el run posterior que la desplegó.

Imagen publicada: `jorgesialer05/proyecto-mle-fraude:sha-95ecd1733ae4fbdaf7c8edd451d8d1e9d8b6ee8c`. Digest: `sha256:fc2d451c913f12f18b31c88503002af3f9693f8bbd43345a71972cbddfd0dd59`. Se verificó mediante lectura anónima del registro y la etiqueta OCI del commit. Render reconstruye el Dockerfile del mismo commit; no se afirma identidad binaria entre ambos builds.

## Revisión final antes de entregar

- [x] Recuperar el modelo original sin reentrenar.
- [x] Ejecutar pruebas históricas y nuevas en Windows y Linux.
- [x] Construir la imagen y comprobar su carga en contenedor.
- [x] Publicar la imagen en Docker Hub y verificar su procedencia.
- [x] Desplegar automáticamente por hook y verificar API/Swagger/health/modelo/commit.
- [x] Verificar Prometheus/Grafana mediante tráfico real y conservar captura.
- [x] Mantener métricas históricas y release 1.0.0.
- [x] Preparar PR y notas de release 2.0.0.
- [x] Autorizar 2.0.0 como numeración de esta entrega.
La fusión y la publicación se registran en [PR #4](https://github.com/jorgesialer/Proyecto-mle-fraude/pull/4) y [release 2.0.0](https://github.com/jorgesialer/Proyecto-mle-fraude/releases/tag/2.0.0). La entrega al docente la realiza el autor después de revisar el correo.

No se envió correo ni mensaje al docente. El servicio usa plan Free: puede suspenderse por inactividad. Grafana/Prometheus corrieron en el runner temporal y se pueden reproducir localmente con Compose; no se presentan como servicios públicos permanentes. Las métricas operativas no sustituyen precision/recall con etiquetas confirmadas.
