"""Solicitudes HTTP reales y comprobación de identidad del modelo servido."""
import argparse,csv,json,time,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def fetch(url,payload=None):
    body=None if payload is None else json.dumps(payload).encode()
    req=urllib.request.Request(url,data=body,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as response:return response.read()
def main():
    p=argparse.ArgumentParser();p.add_argument('--url',default='http://127.0.0.1:8000');p.add_argument('--requests',type=int,default=200)
    p.add_argument('--git-sha');p.add_argument('--output',type=Path);p.add_argument('--delay',type=float,default=0)
    a=p.parse_args();url=a.url.rstrip('/')
    manifest=json.loads((ROOT/'app/model-manifest.json').read_text())
    health=json.loads(fetch(url+'/health'))
    assert health['model_sha256']==manifest['sha256'],health
    assert health['threshold']==manifest['threshold'],health
    if a.git_sha:assert health['git_sha']==a.git_sha,health
    assert b'Swagger UI' in fetch(url+'/docs')
    schema=json.loads(fetch(url+'/openapi.json'));assert '/predict' in schema['paths']
    rows=list(csv.DictReader((ROOT/'data/sample_illustrative.csv').open()))
    keys=['type','amount','oldbalanceOrg','newbalanceOrig','nameDest','oldbalanceDest','newbalanceDest']
    counts={'fraud':0,'non_fraud':0};start=time.perf_counter()
    for i in range(a.requests):
        row=rows[i%len(rows)];payload={k:(row[k] if k in ['type','nameDest'] else float(row[k])) for k in keys}
        result=json.loads(fetch(url+'/predict',payload))
        assert result['model_sha256']==manifest['sha256']
        assert result['is_fraud']==(result['score']>=manifest['threshold'])
        assert result['score_calibrated'] is False
        counts['fraud' if result['is_fraud'] else 'non_fraud']+=1
        if a.delay:time.sleep(a.delay)
    try:fetch(url+'/predict',{})
    except urllib.error.HTTPError as e:assert e.code==422
    else:raise AssertionError('Entrada inválida aceptada')
    text=fetch(url+'/metrics').decode()
    for name in ['fraud_predictions_total','fraud_inference_duration_seconds','fraud_api_requests_total','fraud_api_errors_total','fraud_model_ready']:assert name in text
    result={'url':url,'health':health,'requests':a.requests,'classifications':counts,'elapsed_seconds':time.perf_counter()-start,'invalid_input_status':422,'verified':True}
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
