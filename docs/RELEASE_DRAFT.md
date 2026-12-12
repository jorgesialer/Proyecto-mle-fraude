# Borrador de release MLE IV (sin publicar)

Numeración propuesta: **2.0.0**. Mantener pendiente de confirmación: el enunciado pide 1.0.0 y contempla 3.0.0 al reutilizar curso I, sin especificar reutilización de MLE III. No mover el tag 1.0.0.

## Cambio principal

Servir el modelo original de fraude PaySim con FastAPI, contrato validado, trazabilidad de artefacto y monitoreo operativo. Reutiliza las transformaciones, los parámetros, el umbral y los resultados de MLE III.

## Componentes

- FastAPI, health/readiness, Swagger y métricas Prometheus.
- Modelo original en `app/model.pkl`, con manifiesto y verificación de hash.
- Streamlit conservado en `streamlit_app/` para evitar colisión en Windows.
- Dockerfile, lock de inferencia, Compose y provisioning de Grafana.
- CI con pruebas históricas/API e integración real; publicación Docker Hub y despliegue Render desde main mediante secretos.
- Documentación del contrato, limitaciones y separación de métricas operativas/supervisadas.

## Condiciones previas a publicar

- [ ] Confirmar numeración con el profesor.
- [x] CI/CD de la rama aprobada y evidencias revisadas (run 49035961008).
- [x] Docker Hub publicado con digest y commit comprobados.
- [x] URL Render, Swagger y health verificados con el modelo correcto.
- [x] Evidencias de Prometheus y Grafana disponibles.
- [ ] PR revisada y fusionada; seleccionar el commit definitivo de entrega.

No publicar la release automáticamente. No alterar métricas de octubre ni declarar un despliegue antes de verificarlo.
