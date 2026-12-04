# AGRONEXO

Cadeia curta da agricultura familiar e alimentação escolar (PNAE) em Rio Claro-SP.

## Pergunta de pesquisa

É possível integrar dados públicos, registros produtivos e informações operacionais para melhorar a estimativa de disponibilidade de alimentos da agricultura familiar destinados à alimentação escolar em Rio Claro?

## Status

Este repositório contém um **estudo preliminar, anterior ao início das aulas**. O trabalho oficial da disciplina terá repositório próprio, com histórico a partir do início das aulas. Aqui só entram dados públicos e código; nada de dados pessoais.

## Princípios

- Dado observado, dado informado e dado inferido nunca se misturam.
- Todo dado tem fonte, data de coleta, responsável, método e nível de confiança.
- O dado bruto (`data/bronze`) nunca é alterado: cada arquivo baixado ganha um `.procedencia.json` ao lado, com fonte, data, método e hash.
- Dados simulados, quando usados para testar código, ficam em `data/simulado` e são sempre rotulados como simulados.
- Grupos com poucos produtores não são publicados, porque identificariam pessoas.

## Camadas de dados

`data/bronze` (bruto, intocado), `data/silver` (limpo e padronizado), `data/gold` (indicadores e variáveis derivadas). Os dados ficam só no computador (não vão para o GitHub); o repositório guarda o código.

## Como baixar os dados públicos

Precisa apenas de Python 3.9 ou mais novo. Na pasta do projeto:

```
python baixar.py ibge      # município de Rio Claro e consultas do SIDRA
python baixar.py conab     # preços e volumes do Prohort (Ceasas)
python baixar.py inmet     # clima: estações do INMET num raio de 80 km de Rio Claro
python baixar.py tudo      # os três
python baixar.py importar CAMINHO_DO_ARQUIVO --fonte fnde_pnae_af
```

| Fonte | Como entra | Situação |
|---|---|---|
| INMET (clima) | automático, ZIP anual | endereço dos ZIPs conferido na página do INMET; formato do CSV a confirmar no primeiro download real |
| IBGE (município, SIDRA) | automático, API | município conferido; códigos das tabelas do SIDRA a confirmar |
| Conab/Prohort (preços, volumes) | automático, a partir da página de arquivos | links lidos da página; formato dos arquivos a confirmar |
| FNDE, PNAE e agricultura familiar | manual (`importar`) | a página oficial só oferece um painel interativo, sem arquivo para baixar |
| CEAGESP | manual (`importar`) | ainda sem fonte automática verificada |

## Testes

```
python -m pip install -e ".[test]"
python -m pytest -q
```

Os testes de download usam respostas falsas e não acessam a internet.
