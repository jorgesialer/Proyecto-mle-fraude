"""Hook secreto de Render para un commit explícito de un servicio Git/Docker."""
import argparse,json,os,time,urllib.request,urllib.parse
def main():
    p=argparse.ArgumentParser();p.add_argument('--git-sha',required=True);p.add_argument('--url',required=True);a=p.parse_args()
    hook=os.environ['RENDER_DEPLOY_HOOK']
    parsed=urllib.parse.urlsplit(hook)
    if parsed.scheme!='https' or parsed.hostname!='api.render.com':raise ValueError('Hook Render HTTPS requerido')
    query=dict(urllib.parse.parse_qsl(parsed.query));query['ref']=a.git_sha
    url=urllib.parse.urlunsplit(parsed._replace(query=urllib.parse.urlencode(query)))
    try:
        with urllib.request.urlopen(urllib.request.Request(url,data=b''),timeout=30) as r:assert r.status in [200,202]
    except Exception:raise RuntimeError('Render rechazó el hook; revisar configuración secreta') from None
    for i in range(90):
        try:
            with urllib.request.urlopen(a.url.rstrip('/')+'/health',timeout=15) as r:health=json.load(r)
            if health.get('status')=='ok' and health.get('git_sha')==a.git_sha:
                print('Commit desplegado y health verificado: '+a.git_sha);return
        except Exception:pass
        time.sleep(10)
    raise RuntimeError('No se verificó el commit desplegado dentro del plazo')
if __name__=='__main__':main()
