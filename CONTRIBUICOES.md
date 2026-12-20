# Registro de contribuições

## Grupo individual

| Membro | Matrícula | Contribuições principais |
|---|---|---|
| Arthur Diógenes Furtado Leite | 2653507 | Criação do fork, configuração do MongoDB Atlas, execução da pipeline em ambiente local, inserção do comentário de teste e coleta das três evidências. |

O desenvolvimento do código, os testes simulados, a documentação e a preparação da entrega tiveram assistência do ChatGPT.

## Detalhamento por commit

Histórico do fork de ArthurDiogenes até a documentação da arquitetura.

```text
074814a Revise architecture documentation for local ingestion
b6c03cc Add incremental data ingestion JSON file
ec4dff5 Add incremental data evidence JSON file
c71b553 Add full load ingestion details JSON file
67bae3e Create README.md with ingestion instructions
6e392f8 Add controle.ipynb for control ingestion log analysis
97533be Identificar o pacote de testes
e63d28f Create unit tests for demo ingestion job
cb5cf9b Add initial pipeline configuration file
2070f94 Add initial collections configuration file
ef85196 Add batch script to set up virtual environment
2e63cb3 Declarar dependências Python
96caa34 Orquestrar as três execuções de demonstração
b78fccd Persistir a Bronze em Parquet com Snappy
868f656 Implementar ingestão, watermark e reconciliação
b7f4d6b Excluir dados locais e ambientes do versionamento
```
