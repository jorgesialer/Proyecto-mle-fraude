"""FastAPI y métricas operativas; un proceso de inferencia por contenedor."""
from contextlib import asynccontextmanager
import logging
import os
from pathlib import Path
from time import perf_counter
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram, generate_latest, CONTENT_TYPE_LATEST
from .schemas import Transaction, Prediction
from .service import ModelService

ROOT=Path(__file__).resolve().parent
logger=logging.getLogger(__name__)

def create_app(model_path=None, manifest_path=None):
    registry=CollectorRegistry()
    requests=Counter('fraud_api_requests','Solicitudes HTTP',['method','route','status'],registry=registry)
    errors=Counter('fraud_api_errors','Respuestas HTTP de error',['status'],registry=registry)
    http_latency=Histogram('fraud_api_request_duration_seconds','Latencia HTTP',['route'],registry=registry)
    predictions=Counter('fraud_predictions','Predicciones completadas',['classification'],registry=registry)
    inference=Histogram('fraud_inference_duration_seconds','Ingeniería e inferencia',registry=registry,
                        buckets=(.001,.005,.01,.025,.05,.1,.25,.5,1,2,5))
    ready=Gauge('fraud_model_ready','Modelo cargado y verificado',registry=registry)
    for label in ['fraud','non_fraud']:predictions.labels(label)
    @asynccontextmanager
    async def lifespan(application):
        application.state.service=None
        try:
            application.state.service=ModelService(Path(model_path or ROOT/'model.pkl'),
                                                   Path(manifest_path or ROOT/'model-manifest.json'))
            ready.set(1)
        except Exception as exc:
            ready.set(0)
            logger.error('Modelo no disponible: %s',type(exc).__name__)
        yield
        ready.set(0)
        application.state.service=None
    application=FastAPI(title='Detección de fraude PaySim',version=os.getenv('APP_VERSION','2.0.0-dev'),
        description='Análisis posterior a transacción con saldos finales. El score no es una probabilidad calibrada.',
        lifespan=lifespan)
    application.state.registry=registry

    @application.middleware('http')
    async def operational_metrics(request:Request,call_next):
        start=perf_counter();status=500
        try:
            response=await call_next(request)
            status=response.status_code
            return response
        except Exception:
            logger.error('Error interno de API',exc_info=False)
            return JSONResponse(status_code=500,content={'detail':'Error interno de inferencia'})
        finally:
            route=getattr(request.scope.get('route'),'path','unmatched')
            method=request.method if request.method in {'GET','POST','PUT','PATCH','DELETE','HEAD','OPTIONS'} else 'OTHER'
            requests.labels(method,route,str(status)).inc()
            http_latency.labels(route).observe(perf_counter()-start)
            if status>=400:errors.labels(str(status)).inc()

    @application.exception_handler(RequestValidationError)
    async def validation_error(request,exc):
        # No reflejar datos financieros, NaN/Inf ni objetos de excepciones en JSON.
        detail=[{'loc':e['loc'],'msg':e['msg'],'type':e['type']} for e in exc.errors()]
        return JSONResponse(status_code=422,content={'detail':detail})

    @application.get('/health')
    def health(request:Request):
        service=request.app.state.service
        if service is None:raise HTTPException(503,'Modelo no disponible')
        return {'status':'ok','model_name':service.manifest['registered_name'],
                'model_version':service.manifest['registered_version'],'model_sha256':service.sha256,
                'threshold':service.model.threshold,'app_version':application.version,
                'git_sha':os.getenv('RENDER_GIT_COMMIT') or os.getenv('GIT_SHA','local')}

    @application.post('/predict',response_model=Prediction)
    def predict(transaction:Transaction,request:Request):
        service=request.app.state.service
        if service is None:raise HTTPException(503,'Modelo no disponible')
        with inference.time():result=service.predict(transaction)
        predictions.labels('fraud' if result['is_fraud'] else 'non_fraud').inc()
        return result

    @application.get('/metrics',include_in_schema=False)
    def metrics():
        return Response(generate_latest(registry),headers={'Content-Type':CONTENT_TYPE_LATEST})
    return application

app=create_app()
