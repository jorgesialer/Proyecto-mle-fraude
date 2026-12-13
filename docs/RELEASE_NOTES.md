# Notas de release 2.0.0 — MLE IV

Evolución del proyecto MLE III para servir el modelo original de fraude PaySim y operar una API con monitoreo. La versión 2.0.0 fue elegida y autorizada por el autor el 12 de diciembre de 2026. El enunciado no especifica la numeración para reutilizar MLE III; la release 1.0.0 se conserva.

## Cambios

- FastAPI con Pydantic, Swagger y endpoints predict, health y metrics.
- Artefacto original en app/model.pkl, validado por SHA-256 y con umbral 0.9741922616958618.
- Dockerfile con runtime fijado, Docker Compose y usuario sin privilegios.
- Prometheus y dashboard Grafana aprovisionado automáticamente.
- GitHub Actions para pruebas, integración, publicación Docker Hub y despliegue por hook en Render.
- Streamlit conservado en streamlit_app/ y monitoreo histórico Evidently/PSI/KS/ADWIN reutilizado.

## Validación

29 pruebas en Windows y Linux, referencia de scores del entorno original, 200 predicciones HTTP en contenedor y 40 en el servicio público. Ocho consultas PromQL, datasource Grafana y captura real comprobados. Evidencias versionadas en evidencias/mle4/ci-cd-95ecd17/; el pipeline vuelve a validar main antes de publicar su imagen y desplegar el commit de entrega.

## Enlaces

- [Swagger](https://proyecto-mle-fraude.onrender.com/docs)
- [Health](https://proyecto-mle-fraude.onrender.com/health)
- [Docker Hub](https://hub.docker.com/r/jorgesialer05/proyecto-mle-fraude)
- [Pull Request #4](https://github.com/jorgesialer/Proyecto-mle-fraude/pull/4)
- [Pipeline de main](https://github.com/jorgesialer/Proyecto-mle-fraude/actions/workflows/ci.yml)

El modelo analiza transacciones posteriores a su ejecución y su score no está calibrado como probabilidad. Render usa plan Free, con suspensión por inactividad. Prometheus/Grafana son reproducibles con Compose y sus evidencias de CI no representan monitoreo público permanente. Las métricas históricas permanecen intactas.
