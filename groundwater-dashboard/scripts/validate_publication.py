"""Independently compare every published value to the supplied source workbook."""
import collections, hashlib, json, math, sys
from pathlib import Path
import openpyxl
from openpyxl.utils import column_index_from_string
ROOT=Path(__file__).resolve().parents[1]
d=json.loads((ROOT/'data/chemistry.json').read_text())
assert d['meta']['publicationStatus']=='ready'
assert d['meta']['publicationBasis']=='master-database-qc-screened'
assert len({a['id'] for a in d['analytes']})==len(d['analytes'])==50
samples={s['id']:s for s in d['samples']};analytes={a['id']:a for a in d['analytes']}
results=[dict(zip(d['resultFields'],r)) for r in d['results']]
assert len({(r['sampleId'],r['analyteId']) for r in results})==len(results)
assert len({(s['siteId'],s['date']) for s in samples.values()})==len(samples)
assert all(abs(s['chargeBalanceReported'])<=10 and abs(s['chargeBalanceCalculated'])<=10 for s in samples.values())
assert all(r['status']=='CBE_SCREENED' for r in results)
assert sum(r['value'] is not None for r in results)==11830
assert sum(r['qualifier'] is not None for r in results)==4822
assert all(r['value'] is None and r['reportedValue'] in ('<LOD','>LOD') for r in results if r['qualifier'])
assert not any(r['reportedValue'].lower()=='removed' for r in results)
assert all(s['sourceFile']=='Geochemistry_Master_Database.xlsx' for s in samples.values())
assert analytes['Ca']['unit']=='mg/L' and analytes['As']['unit']=='µg/L'
assert analytes['EColi']['unit']=='MPN/100 mL' and analytes['SrRatio']['unit']=='ratio'
assert analytes['NO3']['sourceColumn']=='AL' and analytes['U']['sourceColumn']=='BX'
assert sum(s['lat'] is not None for s in d['sites'])==34
assert all(s['lon'] is None or s['lon']<0 for s in d['sites'])
eccs=next(s for s in d['sites'] if s['sourceSite']=='EC CS')
assert eccs['sourceLongitude']>0 and eccs['lon']==-eccs['sourceLongitude']
if len(sys.argv)>1:
 source=Path(sys.argv[1]);assert hashlib.sha256(source.read_bytes()).hexdigest()==d['meta']['sourceSha256']
 ws=openpyxl.load_workbook(source,read_only=True,data_only=True)[d['meta']['sourceSheet']]
 source_rows={i:v for i,v in enumerate(ws.iter_rows(min_row=3,values_only=True),3)}
 expected=set()
 for i,v in source_rows.items():
  try:
   cb=float(v[33]);eq=[0. if x=='<LOD' else float(x) for x in v[24:33]]
   balance=100*(sum(eq[4:])-sum(eq[:4]))/sum(eq)
   if abs(cb)<=10 and abs(balance)<=10:expected.add(i)
  except (ValueError,TypeError,ZeroDivisionError):pass
 assert expected=={s['sourceRow'] for s in samples.values()}, 'Publication cohort differs from independent source calculation'
 for r in results:
  sample=samples[r['sampleId']];a=analytes[r['analyteId']];i=sample['sourceRow'];raw=source_rows[i][column_index_from_string(a['sourceColumn'])-1]
  assert r['sourceCell']==a['sourceColumn']+str(i)
  if r['value'] is not None:assert r['value']==float(raw),(r,raw)
  else:assert raw==r['reportedValue']
  assert source_rows[i][1].strftime('%Y-%m-%d')==sample['date']
 print('Every published result and collection date matches the source cell; cohort independently reproduced.')
html=(ROOT/'index.html').read_text();app=(ROOT/'app.js').read_text()
assert 'reconstruction is in progress' not in html.lower()
assert "r.status==='CBE_SCREENED'" in app
assert 'value="USE"' not in html and 'value="REVIEW"' not in html
print(json.dumps({'samples':len(samples),'sites':len(d['sites']),'mapped':34,'analytes':len(analytes),'results':len(results)},indent=2))
