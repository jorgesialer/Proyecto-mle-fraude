"""Paridad real, contrato público, errores y trazabilidad del serving."""
import json
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import cloudpickle
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient
from prometheus_client.parser import text_string_to_metric_families
from app.main import create_app
from src.fraud.schema import engineer_features

ROOT=Path(__file__).resolve().parents[1]
FIELDS=['type','amount','oldbalanceOrg','newbalanceOrig','nameDest','oldbalanceDest','newbalanceDest']

class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=pd.read_csv(ROOT/'data/sample_illustrative.csv')[FIELDS]
        cls.model=cloudpickle.loads((ROOT/'app/model.pkl').read_bytes())
    def setUp(self):
        self.app=create_app();self.client=TestClient(self.app);self.client.__enter__()
        self.payload=self.raw.iloc[0].to_dict()
    def tearDown(self):self.client.__exit__(None,None,None)

    def test_all_illustrative_rows_match_original_scores_and_decisions(self):
        expected=self.model.predict_proba(engineer_features(self.raw))[:,1]
        classifications=self.model.predict(engineer_features(self.raw))
        for i,row in self.raw.iterrows():
            response=self.client.post('/predict',json=row.to_dict())
            self.assertEqual(response.status_code,200,response.text)
            data=response.json()
            self.assertEqual(data['score'],float(expected[i]))
            self.assertEqual(data['is_fraud'],bool(classifications[i]))
            self.assertEqual(data['threshold'],0.9741922616958618)
            self.assertFalse(data['score_calibrated'])

    def test_original_environment_golden_scores_and_decisions(self):
        golden=json.loads((ROOT/'tests/fixtures/original-scores.json').read_text())
        self.assertEqual(hashlib.sha256((ROOT/'data/sample_illustrative.csv').read_bytes().replace(b'\r\n',b'\n')).hexdigest(),golden['sample_sha256'])
        np.testing.assert_allclose(self.model.predict_proba(engineer_features(self.raw))[:,1],golden['scores'],rtol=1e-7,atol=1e-9)
        np.testing.assert_array_equal(self.model.predict(engineer_features(self.raw)),golden['predicted'])

    def test_health_and_swagger_show_real_model_identity(self):
        health=self.client.get('/health').json()
        manifest=json.loads((ROOT/'app/model-manifest.json').read_text())
        self.assertEqual(health['model_sha256'],manifest['sha256'])
        self.assertEqual(self.client.get('/docs').status_code,200)
        schema=self.client.get('/openapi.json').json()
        self.assertIn('/predict',schema['paths'])
        self.assertEqual(set(schema['components']['schemas']['Transaction']['required']),set(FIELDS))

    def test_invalid_input_and_leakage_fields_are_rejected(self):
        cases=[{'amount':-1},{'amount':True},{'amount':'12'},{'type':'NEW'},
               {'nameDest':None},{'nameDest':'bad'}, {'oldbalanceOrg':1e-300,'amount':1e15},
               {'isFraud':1},{'isFlaggedFraud':0},{'step':401},{'origin_zero_balance':0}]
        for case in cases:
            with self.subTest(case=case):self.assertEqual(self.client.post('/predict',json={**self.payload,**case}).status_code,422)
        for token in ['NaN','Infinity','-Infinity']:
            body=json.dumps(self.payload).replace('"amount": '+str(self.payload['amount']),'"amount": '+token)
            self.assertEqual(self.client.post('/predict',content=body,headers={'Content-Type':'application/json'}).status_code,422)
        missing=self.payload.copy();missing.pop('nameDest')
        self.assertEqual(self.client.post('/predict',json=missing).status_code,422)

    def test_zero_balance_keeps_original_missing_ratio(self):
        payload={**self.payload,'oldbalanceOrg':0.0}
        self.assertEqual(self.client.post('/predict',json=payload).status_code,200)

    def test_metrics_count_success_validation_and_internal_failure(self):
        self.client.post('/predict',json=self.payload)
        self.client.post('/predict',json={})
        with patch.object(self.app.state.service,'predict',side_effect=RuntimeError('private detail')):
            response=self.client.post('/predict',json=self.payload)
            self.assertEqual(response.status_code,500)
            self.assertNotIn('private',response.text)
        self.client.get('/unknown-123')
        text=self.client.get('/metrics').text
        samples={ (s.name,tuple(sorted(s.labels.items()))):s.value for f in text_string_to_metric_families(text) for s in f.samples }
        count=lambda name,**labels:samples[(name,tuple(sorted(labels.items())))]
        total=sum(s.value for f in text_string_to_metric_families(text) for s in f.samples if s.name=='fraud_predictions_total')
        self.assertEqual(total,1)
        self.assertEqual(count('fraud_api_errors_total',status='422'),1)
        self.assertEqual(count('fraud_api_errors_total',status='500'),1)
        self.assertEqual(count('fraud_model_ready'),1)
        self.assertNotIn('unknown-123',text)

    def test_missing_or_tampered_model_is_unready_and_cannot_predict(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'model.pkl'
            for blob in [None,b'invalid model']:
                if blob is not None:path.write_bytes(blob)
                with TestClient(create_app(model_path=path)) as client:
                    self.assertEqual(client.get('/health').status_code,503)
                    self.assertEqual(client.post('/predict',json=self.payload).status_code,503)
                    self.assertIn('fraud_model_ready 0.0',client.get('/metrics').text)

if __name__=='__main__':unittest.main()
