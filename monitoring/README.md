# Monitoreo

## Aplicación

- `prometheus/prometheus.yml`: scrape cada cinco segundos sobre `api:8000/metrics`.
- `grafana/provisioning/`: datasource y dashboard aprovisionados automáticamente.
- `grafana/dashboards/fraud-api.json`: ocho paneles versionados.
- `scripts/smoke_api.py`: solicitudes HTTP reales; no altera el modelo.
- `scripts/check_monitoring.py`: verifica consultas PromQL y datasource contra servicios reales.

Los contadores se reinician con el proceso. `rate` trata esos reinicios. Ejecutar un worker por contenedor; para escalar, scrape por réplica y agregación en Prometheus. Los contadores operativos no necesitan etiquetas; precision, recall, F2 y ADWIN sobre errores sí.

## Modelo y datos: evidencia histórica conservada

| Recurso | Ubicación |
| --- | --- |
| Implementación de replay/PSI/KS/ADWIN/Evidently | `src/fraud/monitor.py` |
| Reporte Evidently | [HTML](../reports/evidently_drift.html) |
| Notebook ejecutado | [04_monitoreo](../notebooks/04_monitoreo.ipynb) |
| Reporte completo | [HTML](../reports/04_monitoreo.html) |
| Métricas, ventanas, drift, calidad y ADWIN | [resultados.json](../reports/resultados.json) |
| Visualización histórica | `streamlit_app/app.py` |
| Predicciones y registros detallados locales | `artifacts/monitoring/`, `artifacts/run_reports/monitoring/` (ignorados por Git) |

Referencia: 50.000 filas de 301–400. Replay: todas las 575.590 filas de 401–743. Las etiquetas están disponibles de forma inmediata en este replay histórico; en un sistema real llegan con demora.

El reporte Evidently usa su propia metodología sobre muestras. Las alertas propias usan PSI >= 0,2 o KS con efecto >= 0,1 y BH al 5%. Son procedimientos distintos. No se deben fusionar sus alertas ni interpretarlas automáticamente como deterioro del modelo.

Para reproducir únicamente el monitoreo, conservar previamente los reportes entregados, instalar `requirements.txt`, recuperar el modelo y disponer de las particiones preparadas y sus manifiestos; ejecutar `python -m src.fraud.monitor`. El módulo reutiliza los resultados existentes del mismo modelo. No lanzar entrenamiento para actualizar un panel.
