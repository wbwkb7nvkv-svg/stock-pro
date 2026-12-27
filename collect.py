from stock_server import fetch,get,quote,ET,json,datetime,timezone,ThreadPoolExecutor
from pathlib import Path
import time
P=Path('data'); P.mkdir(exist_ok=True)
keys=[x.strip() for x in Path('universe.txt').read_text().splitlines() if x.strip()]
def read(name,default):
 try:return json.loads((P/name).read_text())
 except Exception:return default
def write(name,obj):
 p=P/name; tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False));tmp.replace(p)
old=read('quotes.json',{}).get('data',{}); errors=[]; fresh=0
with ThreadPoolExecutor(max_workers=3) as ex:
 for k,a,e in ex.map(fetch,keys):
  if a:old[k]=a;fresh+=1
  else:errors.append(e)
write('quotes.json',dict(data={k:v for k,v in old.items() if k in keys},errors=errors,updated=datetime.now(timezone.utc).isoformat(),fresh=fresh,total=len(keys)))
items=[]; failures=[]
for q in ['테슬라 주식','코스피 증시','미국 증시','미국 경제 금리']:
 try:
  xml=ET.fromstring(get('https://news.google.com/rss/search?q='+quote(q)+'&hl=ko&gl=KR&ceid=KR:ko'))
  for n in xml.findall('.//item')[:10]:items.append(dict(title=n.findtext('title',''),url=n.findtext('link',''),date=n.findtext('pubDate','')))
 except Exception:failures.append(q)
if items:write('news.json',dict(items=list({i['url']:i for i in items}.values()),errors=failures,updated=datetime.now(timezone.utc).isoformat()))
if not fresh:raise SystemExit('No fresh quotes; previous snapshot retained')
