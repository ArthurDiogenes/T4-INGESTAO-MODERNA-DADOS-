# Ingestão de sample_mflix

Trabalho individual de Ingestão Moderna de Dados. [Decisões e limitações](docs/ARQUITETURA.md)

```mermaid
flowchart LR
 A[Atlas] --> B[PyMongo]
 B --> C[Parquet Bronze]
 C --> D[Controle SQLite]
 D --> B
```

## Execução

1. Use Python 3.11 ou 3.12 de 64 bits no Windows. Extraia a pasta inteira. No Atlas, autorize seu IP atual e use um usuário do banco com leitura de sample_mflix e inserção em comments para o teste.
2. Abra executar.cmd. Ele prepara .venv e chama python -m jobs.ingestion_job. Em outros sistemas instale requirements.txt em ambiente virtual e execute esse módulo na raiz.
3. Informe apenas o host que termina em .mongodb.net, o usuário e a senha no prompt oculto. O processo usa variáveis de ambiente temporárias. Nunca salve credenciais no Git.
4. Confira a carga inicial e a segunda execução sem novidades. Para autorizar a inserção de um comentário sintético persistente, digite INSERIR. O job lê somente esse comentário na etapa final. Cada autorização cria um novo comentário.
5. Confira os três JSON em docs/evidencias. São exportações do control_ingestion_log em data/bronze/sample_mflix/control.sqlite. Publique apenas código, documentação e evidências revisadas. Mantenha data/ privada, inclusive os dados da coleção users.
6. Consulte as execuções em docs/evidencias e o registro em CONTRIBUICOES.md.

O arquivo config/pipeline_config.yaml usa sintaxe JSON compatível com YAML. O mapa collections.json associa cada coleção ao campo incremental ou a null para leitura completa. O modo inicial é sempre full.

## Teste isolado

Instale mongomock no ambiente de desenvolvimento e rode python -m unittest tests.test_demo. O teste usa diretório temporário e não exporta evidências.

## Resultados de 20/12/2026

A carga inicial gravou 67.661 documentos nas seis coleções. A segunda execução manteve a marca de 13/09/2017 às 00h37min11s UTC. Após a inserção de um comentário de teste, a terceira gravou apenas esse documento e avançou a marca para 20/12/2026 às 18h12min02,714s UTC. As contagens de origem e destino coincidiram nos oito registros de controle.

| Etapa | Coleção | Lidos | Gravados | Total na Bronze por coleção | Status |
|---|---|---:|---:|---:|---|
| 1 | movies | 21349 | 21349 | 21349 | SUCCESS |
| 1 | comments | 41079 | 41079 | 41079 | SUCCESS |
| 1 | users | 185 | 185 | 185 | SUCCESS |
| 1 | sessions | 1 | 1 | 1 | SUCCESS |
| 1 | theaters | 1564 | 1564 | 1564 | SUCCESS |
| 1 | embedded_movies | 3483 | 3483 | 3483 | SUCCESS |
| 2 | comments | 0 | 0 | 41079 | SUCCESS |
| 3 | comments | 1 | 1 | 41080 | SUCCESS |

[Logs originais](docs/evidencias/)
