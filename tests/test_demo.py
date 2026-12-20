import unittest,tempfile,json,uuid
from unittest.mock import patch
from pathlib import Path
from datetime import datetime
import mongomock
from jobs.ingestion_job import demo,run

class Demo(unittest.TestCase):
    def test_pipeline(self):
        db=mongomock.MongoClient().sample_mflix
        for c in json.loads(Path('config/collections.json').read_text()):
            if c!='sessions':
                db[c].insert_one({'date':datetime(2020,1,1),'nested':[1,'x']})
        with tempfile.TemporaryDirectory() as t,patch('builtins.input',return_value='INSERIR'),patch.object(Path,'write_text') as save:
            cfg=dict(destino=t,batch=1,limiar=0)
            demo(db,cfg)
            self.assertEqual(len(save.call_args_list),3)
            def load():
                return run(db,'comments','date',cfg,str(uuid.uuid4()),True)
            self.assertEqual(load()['qtd_gravada_destino'],0)
            db.comments.insert_one({'date':'erro'})
            self.assertEqual(load()['status'],'PARTIAL')
