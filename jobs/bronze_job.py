import pyarrow as pa
import pyarrow.parquet as pq

def append(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    writer = None
    try:
        for batch in rows:
            table = pa.Table.from_pylist(batch)
            if writer is None:
                writer = pq.ParquetWriter(tmp, table.schema, compression='snappy')
            writer.write_table(table)
    finally:
        if writer:
            writer.close()
    if writer:
        tmp.replace(path)

def keys(path):
    for batch in pq.ParquetFile(path).iter_batches(columns=['_source_id','hash']):
        yield from zip(batch.column(0).to_pylist(),batch.column(1).to_pylist())
