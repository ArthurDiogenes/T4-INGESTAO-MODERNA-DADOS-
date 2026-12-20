from src.pipeline import run
from pathlib import Path
from datetime import datetime,timedelta,timezone
from getpass import getpass
from urllib.parse import urlsplit
from pymongo import MongoClient
import os,json,uuid

def demo(db,cfg):
    fields=json.loads(Path('config/collections.json').read_text())
    out=Path('docs/evidencias')
    out.mkdir(parents=True,exist_ok=True)
    def stage(label,names):
        rid=str(uuid.uuid4())
        print(label,rid)
        rows=[]
        for name in names:
            row=run(db,name,fields[name],cfg,rid,label.startswith('01'))
            rows.append(row)
            print(name,row['status'],'lidos',row['qtd_lida_origem'],'gravados',row['qtd_gravada_destino'],row['mensagem_erro'])
        (out/f'{label}_{rid}.json').write_text(json.dumps(rows,indent=2))
        if any(r['status']!='SUCCESS' for r in rows):
            raise RuntimeError('Verifique o log em docs/evidencias')
        return rows
    first=stage('01_full_load',fields)
    if not next(r for r in first if r['collection']=='comments')['watermark_final']:
        raise RuntimeError('comments sem data')
    second=stage('02_incremental_sem_novidades',['comments'])[0]
    if second['qtd_lida_origem']:
        raise RuntimeError('Origem mudou durante a demonstracao')
    print('Para a terceira prova, inserir 1 comentario sintetico em sample_mflix.comments.')
    if input('Digite INSERIR para autorizar ou Enter para sair: ').strip()!='INSERIR':
        return
    date=max(datetime.now(timezone.utc).replace(tzinfo=None),datetime.fromisoformat(second['watermark_final'])+timedelta(seconds=1))
    db.comments.insert_one(dict(name='Teste T4',email='teste@example.invalid',text='Validacao incremental T4',
                                movie_id=db.movies.find_one({}, {'_id':1})['_id'],date=date))
    third=stage('03_incremental_com_dados',['comments'])[0]
    if (third['qtd_lida_origem'],third['qtd_gravada_destino'])!=(1,1):
        raise RuntimeError('Confira a terceira carga')
    print('Concluido. Evidencias em docs/evidencias.')

def main():
    cfg=json.loads(Path('config/pipeline_config.yaml').read_text())
    host=input('Cole o host do Atlas ou a URI com <db_password> (sem senha real): ').strip()
    if '://' in host:
        host=urlsplit(host).hostname
    if not host or not host.endswith('.mongodb.net'):
        raise ValueError('Host invalido')
    os.environ['T4_USER']=input('Usuario do BANCO no Atlas: ').strip()
    os.environ['T4_PASS']=getpass('Senha do banco (oculta): ')
    with MongoClient('mongodb+srv://'+host+'/',username=os.environ['T4_USER'],
                     password=os.environ.pop('T4_PASS'),serverSelectionTimeoutMS=12000) as client:
        client.admin.command('ping')
        db=client[cfg['database']]
        missing=set(json.loads(Path('config/collections.json').read_text()))-set(db.list_collection_names())
        if missing:
            print('Faltam colecoes:',missing)
            return
        demo(db,cfg)

if __name__=='__main__':
    try:
        main()
    except RuntimeError as e:
        print(e)
        raise SystemExit(1)
    except Exception as e:
        print(type(e).__name__,'Confira o IP em Network Access, host, usuario do banco e permissoes.')
        raise SystemExit(1)
