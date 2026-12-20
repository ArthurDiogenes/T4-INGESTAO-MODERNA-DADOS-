# Arquitetura local

```mermaid
flowchart TD
 A[MongoDB Atlas] --> B[Cursor PyMongo]
 B --> C[Extended JSON e hash]
 C --> D[Bronze Parquet]
 C --> Q[Quarentena BSON]
 D --> E[Reconciliação]
 A --> E
 E --> F[SQLite control_ingestion_log]
 F --> G[Evidências JSON]
 F --> B
```

O job percorre as coleções em série e reutiliza um MongoClient com pool. O filtro de data roda no Atlas. O cursor e o gravador trabalham em lotes de 500 para limitar a memória dos documentos largos. Apenas pares de chave e hash de versões anteriores ficam em memória para deduplicação. A leitura dessas duas colunas usa projeção no Parquet. Um arquivo Snappy por coleção com novidades e execução evita arquivos por documento. Uma execução vazia gera somente log. O arquivo temporário é publicado após fechamento. Executar apenas uma instância de cada vez.

Parquet oferece compressão, leitura colunar e execução local sem cluster. Para o volume da amostra, um único escritor permite dispensar transações distribuídas. O SQLite registra as execuções localmente. Não há atomicidade conjunta entre SQLite e Parquet. Reexecutar após interrupção reaproveita as versões já publicadas.

Cada linha em data/bronze/sample_mflix/<coleção>/_ingestion_date=AAAA-MM-DD contém o documento em Extended JSON canônico, chave original serializada, hash SHA-256, UUID, horário UTC, caminho da fonte, modo e data UTC. Ler o arquivo com ParquetFile ou desativar a inferência de partição Hive, pois a data também existe no arquivo. Campos opcionais e tipos heterogêneos permanecem no documento. Uma futura Silver deve interpretar os tipos BSON e escolher a última versão por chave. Erros de conversão vão para quarantine em BSON.

A primeira etapa lê tudo. As seguintes consultam comments.date estritamente maior que a última marca bem-sucedida. O par chave e hash impede repetir versões idênticas. A ordem dos campos influencia o hash. Não há captura de exclusões, eventos atrasados ou alterações com data igual à marca. Uma nova leitura completa pode recuperar atrasos. A comparação acumulada usa chaves distintas na Bronze e contagem atual da origem. Por lote, comparam-se contagem do filtro, leitura, versões repetidas e gravações relidas. O limiar é zero. Diferença, chave nula, duplicidade ou quarentena gera PARTIAL, exceção gera FAILED. Apenas SUCCESS avança a marca.
