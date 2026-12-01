"""Fetch authentic NYC rows, retain exact JSON, then import once into an empty schema."""
import argparse, hashlib, json
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from db import Database

URL='https://data.cityofnewyork.us/resource/43nn-pn8j.json'
DATA=Path(__file__).resolve().parent/'data'

def key(*values):
    return hashlib.sha256(json.dumps(values, ensure_ascii=False, separators=(',',':')).encode()).hexdigest()

def day(value):
    return date.fromisoformat(value[:10]) if value else None

def normalize(rows):
    restaurants, inspections, violations, links = {}, {}, {}, Counter()
    uninspected=0
    for row in rows:
        camis=int(row['camis']); get=row.get
        restaurants[camis]=(camis,get('dba'),get('boro'),get('building'),get('street'),get('zipcode'),get('cuisine_description'))
        d=day(get('inspection_date'))
        if not d or d==date(1900,1,1):
            uninspected+=1; continue
        score=int(get('score')) if get('score') not in (None,'') else None
        fields=(camis,d.isoformat(),get('inspection_type'),get('action'),score,get('grade'),day(get('grade_date')).isoformat() if day(get('grade_date')) else None)
        iid=key(*fields)
        inspections[iid]=(iid,camis,d,get('inspection_type'),get('action'),score,get('grade'),day(get('grade_date')))
        if get('violation_code'):
            vfields=(get('violation_code'),get('violation_description'),get('critical_flag'))
            vid=key(*vfields); violations[vid]=(vid,*vfields); links[(iid,vid)]+=1
    return restaurants,inspections,violations,links,uninspected

def fetch(limit):
    import requests
    # Fetch one extra row; if the boundary splits a restaurant, omit that entire final group.
    params={'$limit':limit+1,'$order':'camis, inspection_date, :id'}
    response=requests.get(URL,params=params,timeout=120); response.raise_for_status()
    rows=response.json()
    if not isinstance(rows,list) or not rows: raise ValueError('No source records returned')
    if len(rows)>limit:
        boundary=rows[limit]['camis']; rows=rows[:limit]
        if rows[-1]['camis']==boundary: rows=[r for r in rows if r['camis']!=boundary]
    if not rows: raise ValueError('Sample too small for first restaurant group')
    return rows

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--limit',type=int,default=5000); parser.add_argument('--from-json',type=Path); args=parser.parse_args()
    if not 1<=args.limit<=20000: parser.error('limit must be 1–20000')
    rows=json.loads(args.from_json.read_text(encoding='utf-8')) if args.from_json else fetch(args.limit)
    if not isinstance(rows,list) or not rows: raise ValueError('Expected nonempty JSON list')
    DATA.mkdir(exist_ok=True)
    raw=json.dumps(rows,ensure_ascii=False,indent=2).encode('utf-8'); digest=hashlib.sha256(raw).hexdigest()
    snapshot=DATA/f'nyc_{digest[:16]}.json'; snapshot.write_bytes(raw)
    r,i,v,l,u=normalize(rows)
    with Database(importer=True).transaction() as cur:
        cur.execute('SELECT COUNT(*) AS n FROM restaurants')
        if cur.fetchone()['n']: raise RuntimeError('Import is one-time only; existing source records are not modified.')
        for statement,values in [
            ('INSERT INTO restaurants VALUES (%s,%s,%s,%s,%s,%s,%s)',r.values()),
            ('INSERT INTO inspections VALUES (%s,%s,%s,%s,%s,%s,%s,%s)',i.values()),
            ('INSERT INTO violations VALUES (%s,%s,%s,%s)',v.values()),
            ('INSERT INTO inspection_violations VALUES (%s,%s,%s)',[(*k,n) for k,n in l.items()])]:
            if values: cur.executemany(statement,list(values))
    counts=dict(source_rows=len(rows),restaurants=len(r),inspections=len(i),violation_variants=len(v),inspection_violation_links=len(l),citation_rows=sum(l.values()),uninspected_rows=u,source_url=URL,imported_utc=datetime.now(timezone.utc).isoformat(),sha256=digest,source_file=snapshot.name)
    (DATA/'import_report.json').write_text(json.dumps(counts,indent=2),encoding='utf-8'); print(json.dumps(counts,indent=2))

if __name__=='__main__': main()
