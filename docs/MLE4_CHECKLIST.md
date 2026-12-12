# Checklist de entrega MLE IV

Fecha del enunciado: 12 de diciembre de 2026. El profesor evalúa el último commit de esa fecha. La hora límite no se especifica en el PDF; conservar el enlace al commit definitivo.

| Requisito | Implementación/evidencia | Verificación requerida |
| --- | --- | --- |
| Problema, diccionario de API y arquitectura | README | Revisar |
| Mejor modelo .pkl dentro de app | app/model.pkl + model-manifest.json | Hash y paridad API |
| Transformaciones y umbral originales | src/fraud + app/service.py | Pruebas de paridad |
| FastAPI y Swagger | app/main.py | HTTP real |
| Control de versiones | Rama MLE IV y commits | PR hacia main |
| Docker e infraestructura | Dockerfile, compose.yaml, render.yaml | Verificados en CI 49035493658 |
| CI/CD | .github/workflows | Runs reales, publicación y despliegue |
| Monitoreo de aplicación | Prometheus y Grafana en monitoring/ | Ocho consultas, datasource y captura verificados |
| Monitoreo de modelo | Evidently, PSI, KS/BH, ADWIN, Streamlit | Evidencias históricas conservadas |
| Corte temporal | 1–250 / 251–300 / 301–400 / 401–743 | Manifiestos originales |
| Experimentos y modelo productivo | MLflow/DagsHub, versión 1 Production | Recuperado y verificado 12/12/2026 |
| Docker Hub | jorgesialer05/proyecto-mle-fraude | Pendiente publicación autenticada |
| URL pública, Swagger y health | Completar solo tras verificar | Primera versión Docker pública verificada |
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

## Verificación local MLE IV

Se ejecutaron **29 pruebas** en un entorno nuevo de Python 3.12.14: 22 históricas y 7 de serving. Las siete incluyen una referencia de scores generada en el entorno original para detectar cambios entre plataformas. Se completaron 200 solicitudes HTTP reales a Uvicorn: dos alertas de fraude y 198 decisiones normales; este conteo corresponde a la muestra ilustrativa, no a desempeño poblacional. Evidencia: [local-validation.json](../evidencias/mle4/local-validation.json), con el commit de código probado y el hash del modelo.

La CI habilita acceso anónimo Viewer de Grafana solo en el runner temporal para capturar el dashboard real. Compose lo mantiene desactivado por defecto para ejecución local. Las capturas se conservan junto con las consultas verificadas en los artefactos de Actions.

## Integración remota comprobada

[CI 49035493658](https://github.com/jorgesialer/Proyecto-mle-fraude/actions/runs/49035493658): 29 pruebas Linux aprobadas; build Docker y Compose reales; validación de configuración con promtool; 200 solicitudes de inferencia; ocho consultas PromQL y datasource Grafana verificados. [Procedencia y archivos](../evidencias/mle4/ci-integration-8e61a24/provenance.json). [Captura real](../evidencias/mle4/ci-integration-8e61a24/grafana.png).

Streamlit también se verificó después del traslado: carga inicial y filtro de periodo, sin excepciones y con cuatro indicadores. Se conserva el dashboard histórico.
