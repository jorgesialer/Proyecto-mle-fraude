"""Verifica series ya ingeridas, consultas reales y provisioning de Grafana."""
import argparse,json,os,time,math,base64,urllib.request,urllib.parse
from pathlib import Path
def get(url,auth=None):
    req=urllib.request.Request(url)
    if auth:req.add_header('Authorization','Basic '+base64.b64encode(auth.encode()).decode())
    with urllib.request.urlopen(req,timeout=10) as r:return json.load(r)
def query(expression):
    response=get('http://127.0.0.1:9090/api/v1/query?'+urllib.parse.urlencode({'query':expression}))
    assert response['status']=='success' and response['data']['result'],expression
    assert all(math.isfinite(float(row['value'][1])) for row in response['data']['result']),expression
    return response['data']['result']
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    dashboard=json.loads((root/'monitoring/grafana/dashboards/fraud-api.json').read_text())
    auth='admin:'+os.environ['GRAFANA_ADMIN_PASSWORD']
    # Los contadores recién creados por un error necesitan dos scrapes para rate().
    # Esperar la evidencia de ingestión, no asumir que ya está en Prometheus.
    for attempt in range(30):
        try:
            assert float(query('up{job="fraud-api"}')[0]['value'][1])==1
            assert float(query('sum(fraud_predictions_total)')[0]['value'][1])>0
            assert float(query('sum(fraud_api_errors_total)')[0]['value'][1])>0
            assert get('http://127.0.0.1:3000/api/dashboards/uid/fraud-api',auth)['dashboard']['uid']=='fraud-api'
            result={panel['title']:query(panel['targets'][0]['expr']) for panel in dashboard['panels']}
            datasource=get('http://127.0.0.1:3000/api/datasources/uid/prometheus/health',auth)
            assert datasource['status']=='OK',datasource
            break
        except Exception:
            if attempt==29:raise
            time.sleep(2)
    evidence={'verified':True,'queries':result,'datasource':datasource,'ingestion_attempts':attempt+1}
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(evidence,indent=2),encoding='utf-8')
    print(json.dumps(evidence,indent=2))
if __name__=='__main__':main()
