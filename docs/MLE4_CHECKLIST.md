# Checklist de entrega MLE IV

Fecha del enunciado: 12 de diciembre de 2026. El profesor evalúa el último commit de esa fecha. La hora límite no se especifica en el PDF; conservar el enlace al commit definitivo.

| Requisito | Implementación/evidencia | Verificación requerida |
| --- | --- | --- |
| Problema, diccionario de API y arquitectura | README | Revisar |
| Mejor modelo .pkl dentro de app | app/model.pkl + model-manifest.json | Hash y paridad API |
| Transformaciones y umbral originales | src/fraud + app/service.py | Pruebas de paridad |
| FastAPI y Swagger | app/main.py | HTTP real |
| Control de versiones | Rama MLE IV y commits | PR hacia main |
| Docker e infraestructura | Dockerfile, compose.yaml, render.yaml | Build y health en contenedor |
| CI/CD | .github/workflows | Runs reales, publicación y despliegue |
| Monitoreo de aplicación | Prometheus y Grafana en monitoring/ | Scrape, queries y datasource reales |
| Monitoreo de modelo | Evidently, PSI, KS/BH, ADWIN, Streamlit | Evidencias históricas conservadas |
| Corte temporal | 1–250 / 251–300 / 301–400 / 401–743 | Manifiestos originales |
| Experimentos y modelo productivo | MLflow/DagsHub, versión 1 Production | Recuperado y verificado 12/12/2026 |
| Docker Hub | jorgesialer05/proyecto-mle-fraude | Pendiente publicación autenticada |
| URL pública, Swagger y health | Completar solo tras verificar | Pendiente despliegue |
| Conclusiones e historial | README y RELEASE_DRAFT | Numeración pendiente |

## Evidencias previas verificadas en la auditoría

22 pruebas históricas aprobadas. Modelo local y nueva descarga remota idénticos. Métricas offline y replay recalculadas desde predicciones originales, con coincidencia exacta. Paridad de inferencia comprobada además en 2.000 filas offline y 2.000 de producción. Cuatro notebooks con 39 celdas ejecutadas sin errores guardados; no se repitió entrenamiento.

El tag 1.0.0, main y development partían de `a0545af40c879833b6dc29953ef0da43a749e35a`. La rama MLE IV se crea desde development. Los nuevos resultados de serving se documentan aparte de los históricos.

## Enlaces históricos

- [Repositorio](https://github.com/jorgesialer/Proyecto-mle-fraude)
- [Release MLE III](https://github.com/jorgesialer/Proyecto-mle-fraude/releases/tag/1.0.0)
- [Modelo y evaluación](https://dagshub.com/jorgesialer/Proyecto-mle-riesgo.mlflow/#/experiments/3/runs/5cc382370d9f41eda4e300af13eb1ba1)
- [Interpretación](https://dagshub.com/jorgesialer/Proyecto-mle-riesgo.mlflow/#/experiments/3/runs/095cbbaffc5f41c9909c437b98808c33)
- [Monitoreo](https://dagshub.com/jorgesialer/Proyecto-mle-riesgo.mlflow/#/experiments/3/runs/8718daf1d9734bd68975ea8df3800641)
