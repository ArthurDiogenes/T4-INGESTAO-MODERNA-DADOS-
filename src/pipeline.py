import json, sqlite3, hashlib, uuid
from datetime import datetime,timezone
from pathlib import Path
from bson import json_util, BSON
from jobs.bronze_job import append,keys

def utc():
    return datetime.now(timezone.utc)

def raw(v):
    return json_util.dumps(v,json_options=json_util.CANONICAL_JSON_OPTIONS,ensure_ascii=True)

def extract(coll, query, size):
    with coll.find(query).batch_size(size) as cursor:
        yield from cursor

def run(db, name, field, cfg, rid, initial=False):
    coll=db[name]
    root=Path(cfg['destino'])/db.name
    root.mkdir(parents=True,exist_ok=True)
    con=sqlite3.connect(root/'control.sqlite')
    con.row_factory=sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS control_ingestion_log(
    _ingestion_id TEXT, collection TEXT, load_type TEXT, watermark_inicial TEXT,
    watermark_final TEXT, qtd_lida_origem INTEGER, qtd_gravada_destino INTEGER,
    start_time TEXT, end_time TEXT, duracao_seg REAL, status TEXT, mensagem_erro TEXT,
    origem_total INTEGER, destino_total INTEGER, nulos_pct REAL, duplicados INTEGER,
    repetidos INTEGER, quarentena INTEGER, divergencia INTEGER, primary key(_ingestion_id,collection))""")
    prev=con.execute("""SELECT watermark_final FROM control_ingestion_log WHERE
    collection=? AND status='SUCCESS' ORDER BY rowid DESC LIMIT 1""",(name,)).fetchone()
    low=datetime.fromisoformat(prev[0]) if field and prev and prev[0] and not initial else None
    high=low
    mode='incremental' if low else 'full'
    q={field:{'$gt':low}} if low else {}
    start=utc()
    folder=root/name
    path=folder/('_ingestion_date='+str(start.date()))/(rid+'.parquet')
    seen=set()
    old=set()
    n=bad=null=dup=skip=wrote=0
    total=dest=diff=None
    status='FAILED'
    err=''
    def batches():
        nonlocal n,bad,null,dup,skip,high
        batch=[]
        for d in extract(coll,q,cfg['batch']):
            n+=1
            try:
                sid=raw(d['_id'])
                payload=raw(d)
                if d['_id'] is None:
                    null+=1
                    raise ValueError()
                if field:
                    v=d[field]
                    if not isinstance(v,datetime):
                        raise ValueError()
                    if v.tzinfo:
                        v=v.astimezone(timezone.utc).replace(tzinfo=None)
                    high=max(v,high) if high else v
            except (ValueError,KeyError,TypeError,OverflowError):
                bad+=1
                rescue=root/'quarantine'/name/rid
                rescue.mkdir(parents=True,exist_ok=True)
                (rescue/f'{n}.bson').write_bytes(BSON.encode(d))
                continue
            if sid in seen:
                dup+=1
                continue
            seen.add(sid)
            digest=hashlib.sha256(payload.encode()).hexdigest()
            if (sid,digest) in old:
                skip+=1
                continue
            batch.append(dict(_source_id=sid,document=payload,hash=digest,
                _ingestion_id=rid,_ingestion_timestamp=utc(),_source_path=f'mongodb_atlas/{db.name}/{name}',
                _load_type=mode,_ingestion_date=start.date()))
            if len(batch)>=cfg['batch']:
                yield batch
                batch=[]
        if batch:
            yield batch
    try:
        for p in folder.glob('*/*.parquet'):
            old.update(keys(p))
        total=coll.count_documents({})
        expected=coll.count_documents(q)
        append(path,batches())
        new=set()
        if path.exists():
            for pair in keys(path):
                wrote+=1
                new.add(pair)
        dest=len({k for k,h in old|new})
        diff=abs(expected-n)+abs(n-skip-wrote)+abs(total-dest)+abs(wrote-len(new))
        status='PARTIAL' if diff>cfg['limiar'] or bad or dup or null else 'SUCCESS'
        if status=='PARTIAL':
            err='Verificar contagens, chaves e quarentena'
    except Exception as e:
        err=type(e).__name__
    end=utc()
    vals=(rid,name,mode,low and low.isoformat(),high and high.isoformat(),n,wrote,
          start.isoformat(),end.isoformat(),(end-start).total_seconds(),status,err,
          total,dest,100*null/max(n,1),dup,skip,bad,diff)
    with con:
        con.execute('INSERT INTO control_ingestion_log VALUES ('+','.join('?' for _ in vals)+')',vals)
    row=dict(con.execute('SELECT * FROM control_ingestion_log WHERE _ingestion_id=? AND collection=?',(rid,name)).fetchone())
    con.close()
    return row
