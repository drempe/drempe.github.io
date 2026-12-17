#!/usr/bin/env python3
"""Read the supplied processed master workbook; write derived web assets only.

No raw-lab reconstruction, extra blank correction, or replicate averaging is
performed. Separate QC sheets are never appended as environmental samples.
"""
import argparse, collections, datetime as dt, hashlib, json, math, re
from pathlib import Path
import openpyxl
from openpyxl.utils import get_column_letter, column_index_from_string

ROOT=Path(__file__).resolve().parents[1]
SHEET='Geochemistry Master Database'
STATUS='CBE_SCREENED'

def number(v):
    if isinstance(v,bool): return None
    if isinstance(v,(int,float)):
        return float(v) if math.isfinite(v) else None
    if isinstance(v,str) and re.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?',v.strip()):
        f=float(v); return f if math.isfinite(f) else None
    return None

def text(v):
    if v is None:return ''
    if isinstance(v,(dt.datetime,dt.date)):return v.strftime('%Y-%m-%d')
    if isinstance(v,dt.time):return v.isoformat()
    if isinstance(v,float) and v.is_integer():return str(int(v))
    return str(v).strip()

def build(source):
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    wb=openpyxl.load_workbook(source,read_only=True,data_only=True)
    ws=wb[SHEET]
    # One display entry per reported measurement, using concentration columns,
    # never the duplicate meq/L or uncertainty columns as separate analytes.
    definitions=[
      ('M','Conductivity','Electrical conductivity','µS/cm','Field parameters'),
      ('N','pH','pH','pH units','Field parameters'),
      ('O','Temperature','Water temperature','°C','Field parameters'),
      ('T','dD','δD','‰ VSMOW','Isotopes'),('U','d18O','δ¹⁸O','‰ VSMOW','Isotopes'),
      ('V','SrRatio','⁸⁷Sr/⁸⁶Sr','ratio','Isotopes'),
      ('W','TotalColiform','Total coliform','MPN/100 mL','Bacteria'),
      ('X','EColi','E. coli','MPN/100 mL','Bacteria')]
    ions=[('HCO3','Bicarbonate'),('SO4','Sulfate'),('Cl','Chloride'),('NO3','Nitrate (as NO₃)'),('F','Fluoride'),('Br','Bromide'),('Ca','Calcium'),('Mg','Magnesium'),('Na','Sodium'),('K','Potassium'),('Sr','Strontium'),('Si','Silicon'),('TDS','Total dissolved solids')]
    traces=[('Li','Lithium'),('B','Boron'),('Al','Aluminum'),('P','Phosphorus'),('Ti','Titanium'),('V','Vanadium'),('Cr','Chromium'),('Mn','Manganese'),('Fe','Iron'),('Co','Cobalt'),('Ni','Nickel'),('Cu','Copper'),('Zn','Zinc'),('As','Arsenic'),('Se','Selenium'),('Rb','Rubidium'),('Zr','Zirconium'),('Mo','Molybdenum'),('Ag','Silver'),('Cd','Cadmium'),('Sn','Tin'),('Sb','Antimony'),('Cs','Cesium'),('Ba','Barium'),('Tl','Thallium'),('Pb','Lead'),('Bi','Bismuth'),('Th','Thorium'),('U','Uranium')]
    for i,(key,label) in enumerate(ions+traces,35):
        definitions.append((get_column_letter(i),key,label,'mg/L' if i<=47 else 'µg/L','Major ions & related measurements' if i<=47 else 'Trace elements'))
    analytes=[]
    for col,key,label,unit,category in definitions:
        if key in ('dD','d18O'): datecol='DV' if key=='dD' else 'DW'; instrument='Stable isotope analysis'; instcol=None
        elif key=='SrRatio':datecol='DY';instrument='Strontium isotope analysis';instcol=None
        elif key=='HCO3':datecol='EA';instcol='DZ';instrument='Alkalinity analysis'
        elif key in ['SO4','Cl','NO3','F','Br']:datecol='EC';instcol='EB';instrument='Ion chromatography'
        elif category in ('Major ions & related measurements','Trace elements') and key!='TDS':datecol='EE';instcol='ED';instrument='Reported elemental concentration'
        else:datecol=None;instcol=None;instrument='Field measurement' if category=='Field parameters' else 'Reported main-table value'
        analytes.append(dict(id=key,element=key,label=label,unit=unit,category=category,sourceColumn=col,method=instrument,analysisDateColumn=datecol,instrumentColumn=instcol))
    count=collections.Counter();samples=[];results=[];sites={};excluded=[];date_set=set()
    fields=['sampleId','analyteId','value','status','reportedValue','qualifier','analysisDate','instrument','sourceCell']
    allrows=list(ws.iter_rows(min_row=3,values_only=True))
    for n,v in enumerate(allrows,3):
        if not v[0] or not isinstance(v[1],dt.datetime):continue
        count['sourceSamples']+=1;sitecode=text(v[0]);date=text(v[1]);reported=number(v[33]);ions_eq=[];bad=[]
        for j,x in enumerate(v[24:33],25):
            val=number(x)
            if val is None:
                if text(x).upper()=='<LOD':val=0.
                else:bad.append(get_column_letter(j))
            ions_eq.append(val)
        calc=None
        if not bad:
            anions=sum(ions_eq[:4]);cations=sum(ions_eq[4:]);total=anions+cations
            if total>0:calc=100*(cations-anions)/total
        if reported is None:reason='missing reported charge balance'
        elif abs(reported)>10:reason='reported charge balance outside ±10%'
        elif bad or calc is None:reason='incomplete ion inputs for charge-balance verification'
        elif abs(calc)>10:reason='unrounded charge balance outside ±10%'
        else:reason=None
        if reason:
            count[reason]+=1;excluded.append(dict(sourceRow=n,site=sitecode,date=date,reason=reason));continue
        count['acceptedSamples']+=1;date_set.add(date)
        sid=('well-' if sitecode.isdigit() else '')+re.sub(r'[^a-z0-9]+','-',sitecode.lower()).strip('-')
        lat,lon=number(v[7]),number(v[8]);source_lon=lon;correction=None
        if sitecode=='EC CS' and lon is not None and lon>0:
            lon=-lon;correction='EC CS longitude sign corrected from east to west for Texas map display.'
        if lat is None or lon is None or not (-90<=lat<=90 and -180<=lon<=180):lat=lon=None
        fullname=text(v[2]);watershed=text(v[5]);watershed='' if watershed.lower() in ('n/a','na','none') else watershed;label=(f'{fullname} ({sitecode})' if fullname and fullname!=sitecode else sitecode)
        if watershed and not sitecode.isdigit() and watershed.lower() not in label.lower():label=f'{watershed} · {label}'
        if sid not in sites:
            sites[sid]=dict(id=sid,sourceSite=sitecode,label=label,type=text(v[3]),aquifer=text(v[4]),region=watershed,divideSide=text(v[6]),lat=lat,lon=lon,sourceLongitude=source_lon,coordinateCorrection=correction,coordinateBasis='Coordinates reported in master workbook; positional accuracy unspecified'+(' · longitude sign corrected' if correction else ''),coordinateConfidence='source-reported; accuracy unspecified',source=source.name,description=' · '.join(x for x in [text(v[3]),text(v[4]),text(v[6])+' of source groundwater divide' if v[6] else ''] if x))
        else:
            assert sites[sid]['lat']==lat and sites[sid]['lon']==lon, (sitecode,'coordinate change')
        sampleid=f'master-row-{n}'
        samples.append(dict(id=sampleid,siteId=sid,label=sitecode+' · '+date,date=date,dateBasis='Main-table collection date',filtration=text(v[135]) or 'Not reported',flowCondition=text(v[9]),chargeBalanceReported=reported,chargeBalanceCalculated=round(calc,8),chargeBalanceCensoredIonPolicy='<LOD = 0 for balance check only',sourceFile=source.name,sourceSheet=SHEET,sourceRow=n))
        for a in analytes:
            col=a['sourceColumn'];raw=v[column_index_from_string(col)-1];val=number(raw);rawtext=text(raw);qualifier=None
            if not rawtext:continue
            if rawtext.lower()=='removed':count['removedValues']+=1;continue
            if val is None:
                if rawtext.upper() in ('<LOD','>LOD'):qualifier=rawtext.upper();count['qualifiedValues']+=1
                else:count['otherNonNumericValues']+=1;continue
            else:count['numericValues']+=1
            adate=text(v[column_index_from_string(a['analysisDateColumn'])-1]) if a['analysisDateColumn'] else (date if a['category']=='Field parameters' else '')
            instrument=text(v[column_index_from_string(a['instrumentColumn'])-1]) if a['instrumentColumn'] else a['method']
            results.append([sampleid,a['id'],val,STATUS,rawtext,qualifier,adate,instrument,col+str(n)])
    used={r[1] for r in results};analytes=[a for a in analytes if a['id'] in used]
    count.update(sites=len(sites),mappedSites=sum(s['lat'] is not None for s in sites.values()),analytes=len(analytes),results=len(results),collectionDates=len(date_set))
    notes=[
      'Source: Geochemistry_Master_Database.xlsx, supplied by Daniella Rempe; main sheet only. The workbook is read without modification. Its reported values are used directly; no additional blank correction, dilution selection or replicate averaging is applied.',
      'Publication cohort: a reported charge-balance error within ±10%, complete major-ion inputs (Y:AG), and independently recalculated error within ±10%. Four rounded boundary records and records with missing/removed ion inputs are held back. This is a reproducible charge-balance screen, not a newly assigned author-approval flag.',
      'Recalculated error = 100 × (sum cations − sum anions) / (sum cations + sum anions), using supplied meq/L columns. Explicit <LOD ion entries contribute zero to this balance check only; missing or removed ions do not pass verification.',
      'Blanks and replicate sheets are QC context, not additional environmental samples. Removed values are excluded. <LOD and >LOD stay as qualified text and never enter numeric statistics or map color summaries. The source gives no numeric detection limit for these entries.',
      'Source ppm and ppb for aqueous concentrations are displayed as mg/L and µg/L respectively. Nitrate is reported as NO3, not as nitrogen. Bacteria, isotopes and field measurements retain their own units. No drinking-water compliance rating is inferred.',
      'All published measurements belong to the screened site/date cohort. Charge balance checks the ion chemistry; it does not independently certify the accuracy of bacteria, isotopes or every trace element. Values and removals rely on the supplied processed master table.',
      'Collection dates and analyte-specific analysis dates are kept separate. Main-table values are not merged with the previous raw-data reconstruction. Source cells are recorded in the measurement table and CSV.',
      'Map coordinates come from the main table. EC CS longitude is +98.1404638 in the source and corrected to −98.1404638 for map display; the original sign is preserved in the export. Sites without source coordinates remain available through the site menu. The workbook itself is not published.'
    ]
    data=dict(meta=dict(title='Pedernales master geochemistry',generatedAt='2026-12-17',publicationBasis='master-database-qc-screened',publicationStatus='ready',sourceFile=source.name,sourceSheet=SHEET,sourceSha256=digest,counts=dict(count),dateRange=[min(date_set),max(date_set)],notes=notes),resultFields=fields,analytes=analytes,sites=list(sites.values()),samples=samples,results=results)
    (ROOT/'data/chemistry.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
    geo=json.loads((ROOT/'data/geography.json').read_text());geo['sites']=list(sites.values());geo['meta'].update(mappedSites=count['mappedSites'],coordinateNote=notes[-1],unmappedNotes=['No source coordinates: '+', '.join(s['sourceSite'] for s in sites.values() if s['lat'] is None)])
    geo['meta']['coordinateSource']='Geochemistry_Master_Database.xlsx, main sheet H:I'
    if 'georeference' in geo['meta']:geo['meta']['divideGeoreference']=geo['meta'].pop('georeference')
    for source_note in geo.get('sources',[]):
        if source_note.get('id')=='thesis':source_note['usedFor']='Approximate groundwater divide traced from thesis Figure 2; not source instructions or draft comments.'
    (ROOT/'data/geography.json').write_text(json.dumps(geo,ensure_ascii=False,indent=2)+'\n')
    audit={'counts':dict(count),'heldBack':excluded,'sourceSha256':digest}
    (ROOT/'scratch').mkdir(exist_ok=True)
    (ROOT/'scratch/master-import-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    (ROOT/'data-audit.md').write_text('# Master database publication audit\n\nImported 2026-12-17 from `'+source.name+'`.\n\nSource SHA-256: `'+digest+'`.\n\n'+ '\n\n'.join(notes)+'\n\n## Counts\n\n'+ '\n'.join(f'- {key}: {val}' for key,val in count.items())+'\n')
    print(json.dumps(dict(count),indent=2))
    return data

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('source',type=Path);args=parser.parse_args();build(args.source)
