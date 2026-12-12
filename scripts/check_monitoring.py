"""Verifica consultas reales de Prometheus y provisioning de Grafana."""
import argparse,json,os,time,base64,urllib.request,urllib.parse
from pathlib import Path
def get(url,auth=None):
    req=urllib.request.Request(url)
    if auth:req.add_header('Authorization','Basic '+base64.b64encode(auth.encode()).decode())
    with urllib.request.urlopen(req,timeout=10) as r:return json.load(r)
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    dashboard=json.loads((root/'monitoring/grafana/dashboards/fraud-api.json').read_text())
    result={}
    for i in range(30):
        try:
            data=get('http://127.0.0.1:9090/api/v1/query?'+urllib.parse.urlencode({'query':'up{job="fraud-api"}'}))
            assert float(data['data']['result'][0]['value'][1])==1
            auth='admin:'+os.environ['GRAFANA_ADMIN_PASSWORD']
            assert get('http://127.0.0.1:3000/api/dashboards/uid/fraud-api',auth)['dashboard']['uid']=='fraud-api'
            break
        except Exception:
            if i==29:raise
            time.sleep(2)
    for panel in dashboard['panels']:
        query=panel['targets'][0]['expr']
        response=get('http://127.0.0.1:9090/api/v1/query?'+urllib.parse.urlencode({'query':query}))
        assert response['status']=='success' and response['data']['result'],panel['title']
        result[panel['title']]=response['data']['result']
    total=get('http://127.0.0.1:9090/api/v1/query?'+urllib.parse.urlencode({'query':'sum(fraud_predictions_total)'}))
    assert float(total['data']['result'][0]['value'][1])>0
    result={'verified':True,'queries':result,'datasource':get('http://127.0.0.1:3000/api/datasources/uid/prometheus/health',auth)}
    assert result['datasource']['status']=='OK',result
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
