import json, pathlib, datetime, math
import yfinance as yf
import feedparser
root=pathlib.Path(__file__).resolve().parents[1]
out=root/'data'; out.mkdir(exist_ok=True)
def read(name, default):
    try: return json.loads((out/name).read_text())
    except Exception: return default
def write(name, obj):
    p=out/name; tmp=p.with_suffix('.tmp'); tmp.write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False)); tmp.replace(p)
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
old=read('quotes.json',{}); data=old.get('data',{}); errors=[]; fresh=0
keys=[x.strip() for x in (root/'universe.txt').read_text().splitlines() if x.strip()]
for key in keys:
    try:
        market,symbol=key.split(':',1)
        ticker=symbol+('.KS' if market=='KR' and '.' not in symbol else '')
        frame=yf.Ticker(ticker).history(period='6mo',interval='1d',auto_adjust=False,timeout=15)
        rows=[]
        for date,row in frame.iterrows():
            values={k:float(row[k.title()]) for k in ('open','high','low','close','volume')}
            if all(math.isfinite(v) for v in values.values()) and values['low']>0:
                rows.append(dict(date=date.strftime('%Y-%m-%d'),**values))
        if len(rows)<61: raise ValueError('insufficient daily history')
        data[key]=rows; fresh+=1
    except Exception as e: errors.append(key+': '+str(e)[:100])
write('quotes.json',dict(updated=now,fresh=fresh,total=len(keys),errors=errors,data={k:v for k,v in data.items() if k in keys}))
items=[]
for query in ['한국 증시 경제','미국 증시 경제','테슬라']:
    from urllib.parse import quote
    try:
        feed=feedparser.parse('https://news.google.com/rss/search?q='+quote(query)+'&hl=ko&gl=KR&ceid=KR:ko')
        for e in feed.entries[:8]:
            items.append(dict(title=e.title,url=e.link,date=e.get('published','')))
    except Exception as e: print(e)
if items: write('news.json',dict(updated=now,items=items))
print(f'Collected {fresh}/{len(keys)} symbols; {len(errors)} errors')

indices=read('indices.json',{}).get('data',{})
for name,ticker in [('KOSPI','^KS11'),('KOSDAQ','^KQ11'),('NASDAQ','^IXIC'),('S&P 500','^GSPC'),('DOW','^DJI'),('USD/KRW','KRW=X'),('US 10Y','^TNX'),('VIX','^VIX')]:
    try:
        frame=yf.Ticker(ticker).history(period='6mo',auto_adjust=False,timeout=15)
        h=frame['Close'].dropna()
        history=[]
        for date,row in frame.iterrows():
            vals={k:float(row[k.title()]) for k in ('open','high','low','close')}
            if all(math.isfinite(v) for v in vals.values()):
                history.append(dict(date=date.strftime('%Y-%m-%d'),**vals))
        if len(h)<2: raise ValueError('missing history')
        p=float(h.iloc[-1]); prev=float(h.iloc[-2])
        if not math.isfinite(p) or not math.isfinite(prev) or prev==0: raise ValueError('invalid quote')
        indices[name]=dict(price=p,change=(p/prev-1)*100,date=h.index[-1].strftime('%Y-%m-%d'),status='ok',history=history)
    except Exception as e:
        if name in indices: indices[name]['status']='stale'
        print(name,e)
write('indices.json',dict(updated=now,data=indices))
