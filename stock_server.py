from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.request import Request,urlopen
from urllib.parse import urlparse,parse_qs,quote
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path
import json,re,xml.etree.ElementTree as ET,math
ROOT=Path(__file__).parent

def get(url):
    with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=15) as r:return r.read()
def ticker(key):
    if re.fullmatch(r'KR:\d{6}(?:\.KQ)?',key):return [key[3:]] if key.endswith('.KQ') else [key[3:]+'.KS',key[3:]+'.KQ']
    if re.fullmatch(r'US:[A-Z0-9][A-Z0-9.\-]{0,14}',key):return [key[3:]]
    raise ValueError('종목 형식 오류')
def fetch(key):
    try:
        for sym in ticker(key):
            try:
                raw=json.loads(get('https://query1.finance.yahoo.com/v8/finance/chart/'+quote(sym)+'?range=1y&interval=1d'))['chart']['result'][0]; q=raw['indicators']['quote'][0]; a=[]
                for i,t in enumerate(raw['timestamp']):
                    vals={k:q[k][i] for k in ('open','high','low','close','volume')}
                    if any(v is None or not math.isfinite(v) for v in vals.values()):continue
                    a.append(dict(date=datetime.fromtimestamp(t+raw['meta'].get('gmtoffset',0),timezone.utc).strftime('%Y-%m-%d'),**vals))
                if len(a)>=61:return key,a,None
            except Exception:continue
        return key,None,key+': 일봉 수집 실패 (제공처 제한 또는 종목 오류)'
    except ValueError as e:return key,None,key+': '+str(e)
class Handler(BaseHTTPRequestHandler):
    def send(self,data,status=200,kind='application/json; charset=utf-8'):
        self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
    def do_GET(self):
        u=urlparse(self.path)
        try:
            if u.path=='/':return self.send((ROOT/'AI-STOCK-PRO-v2.html').read_bytes(),kind='text/html; charset=utf-8')
            if u.path=='/api/quotes':
                keys=list(dict.fromkeys(parse_qs(u.query).get('symbols',[''])[0].split(',')))
                if not 1<=len(keys)<=30:raise ValueError('1~30개 종목 필요')
                with ThreadPoolExecutor(max_workers=4) as ex:results=list(ex.map(fetch,keys))
                out={'data':{k:a for k,a,e in results if a},'errors':[e for k,a,e in results if e]}
            elif u.path=='/api/news':
                items=[]
                for query in ['테슬라 주식','코스피 증시','미국 증시']:
                    xml=ET.fromstring(get('https://news.google.com/rss/search?q='+quote(query)+'&hl=ko&gl=KR&ceid=KR:ko'))
                    for n in xml.findall('.//item')[:6]:items.append({'title':n.findtext('title',''),'url':n.findtext('link',''),'date':n.findtext('pubDate','')})
                out={'items':items}
            else:return self.send(b'{}',404)
            self.send(json.dumps(out,ensure_ascii=False).encode())
        except Exception as e:self.send(json.dumps({'error':str(e)}).encode(),502)
if __name__=='__main__':
    print('Open http://127.0.0.1:8765 (local only)');ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
