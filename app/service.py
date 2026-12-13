"""Carga verificada del artefacto original y transformaciones compartidas."""
import hashlib
import json
from pathlib import Path
import cloudpickle
import numpy as np
import pandas as pd
from src.fraud.schema import engineer_features

class ModelService:
    def __init__(self, path: Path, manifest_path: Path):
        self.model=None
        self.manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
        blob=path.read_bytes()
        self.sha256=hashlib.sha256(blob).hexdigest()
        if self.sha256!=self.manifest['sha256']:
            raise ValueError('Hash del modelo distinto al manifiesto')
        # Solo se carga el artefacto conocido incluido en la imagen, nunca un upload.
        model=cloudpickle.loads(blob)
        if model.threshold!=self.manifest['threshold'] or not np.array_equal(model.classes_,[0,1]):
            raise ValueError('Política o clases del modelo incompatibles')
        self.model=model

    def predict(self, transaction):
        x=engineer_features(pd.DataFrame([transaction.model_dump()]))
        score=float(self.model.predict_proba(x)[0,1])
        if not np.isfinite(score) or not 0<=score<=1:
            raise RuntimeError('Score inválido')
        return {'score':score,'is_fraud':bool(score>=self.model.threshold),
                'threshold':self.model.threshold,'model_name':self.manifest['registered_name'],
                'model_version':self.manifest['registered_version'],'model_sha256':self.sha256}
