# Despliegue reproducible

## Servicios y costo

Render: plan **Free**, runtime Docker, un servicio HTTP. Prometheus/Grafana se levantan con Compose local o en el runner temporal de CI. No se contratan instancias de pago. El plan gratuito puede suspender la API después de 15 minutos sin tráfico y necesita arrancar de nuevo; un scrape continuo cambia ese comportamiento. No se usa como promesa de SLA.

Docker Hub previsto: `jorgesialer05/proyecto-mle-fraude`. Este nombre identifica el destino configurado; la existencia de una imagen se acredita con una ejecución de publicación exitosa, no con el enlace previsto.

## GitHub Actions

1. En Settings > Environments, crear `production`, limitar sus ramas a main y configurar revisión si se desea.
2. En Settings > Secrets and variables > Actions, crear las variables `DOCKERHUB_USERNAME=jorgesialer05` y `RENDER_SERVICE_URL` con la URL verificada de Render.
3. Crear el secret `DOCKERHUB_TOKEN` con un Personal Access Token de Docker Hub con permiso de escritura sobre la imagen. No pegarlo en commits, logs o chat.
4. Crear el secret `RENDER_DEPLOY_HOOK` con el hook del servicio Git/Docker de Render (Settings > Deploy Hook). Es una URL secreta; no documentarla.

`ci.yml` corre sin secretos en ramas y PR. `deploy.yml` se activa tras CI exitosa de main, o manualmente desde main. También vuelve a ejecutar las pruebas antes de publicar. Etiqueta la imagen como `sha-<commit completo>` y conserva su digest en el artefacto de ejecución. Los workflows y las acciones externas están fijados por SHA.

El hook lleva `ref=<commit>`; la verificación espera `/health.git_sha` igual a ese commit y comprueba modelo, umbral, Swagger y predicciones. Render reconstruye el Dockerfile de ese commit; no se afirma identidad binaria con la imagen de Docker Hub. Para migrar a un servicio image-backed, usar una referencia por digest y el parámetro `imgURL` del hook en lugar de `ref`, actualizar el verificador y acreditar la nueva ruta.

## Render

`render.yaml` describe el servicio Git/Docker gratuito con auto deploy desactivado y health check en `/health`. Aplicar el Blueprint después de revisar la rama/servicio objetivo. Para una primera validación sin fusionar main se puede crear un servicio gratuito apuntando a `feature/mle4-mlops`, con auto deploy desactivado. Conservar el mismo servicio y cambiar la rama en la configuración al formalizar la entrega.

`RENDER_GIT_COMMIT` identifica el commit en servicios Git-backed y tiene prioridad sobre el argumento de construcción `GIT_SHA`. El Dockerfile escucha en `$PORT`, utiliza usuario sin privilegios y carga el modelo incluido en la imagen. La API no necesita DagsHub ni secretos en runtime.

Tras desplegar, ejecutar:

```powershell
python scripts/smoke_api.py --url URL_REAL --git-sha COMMIT_COMPLETO --requests 40 --output evidence/deployed-api.json
```

El directorio `evidence/` se ignora por Git para evitar versionar registros accidentales. Copiar solo evidencia revisada y sin secretos a `evidencias/mle4/`, vinculada al commit y al run que la produjo. No guardar el hook, tokens, payloads privados ni `.env`.

## Vuelta a una versión anterior

Desplegar por hook el SHA de una versión de serving que haya pasado CI. Comprobar nuevamente la identidad y la inferencia. La release MLE III 1.0.0 no tiene FastAPI y no es por sí sola una imagen de serving a la que volver.

## Fuentes oficiales

- https://render.com/docs/deploy-hooks
- https://render.com/docs/deploying-an-image
- https://render.com/docs/blueprint-spec
- https://render.com/docs/free


## Preview verificado antes de fusionar

Servicio creado en My Workspace, plan Free, Virginia, rama `feature/mle4-mlops`, auto deploy desactivado y readiness `/health`. URL: https://proyecto-mle-fraude.onrender.com. El hook ya se almacena como `RENDER_DEPLOY_HOOK`; su valor no se versiona.

La variable `MLE4_PREVIEW_PUBLISH=true` habilita en CI una publicación y despliegue de la rama MLE IV después de la integración. Solo responde a push de esa rama y no a PR. Usa la misma imagen por SHA, el mismo hook y las mismas verificaciones que la ruta de main. Permite acreditar CI/CD sin fusionar la PR ni publicar la release. Deshabilitar la variable al formalizar la entrega en main.
