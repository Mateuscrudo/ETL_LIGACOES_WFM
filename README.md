# ETL de Obras / WFM

[Série de Engenharia de Dados](https://mateuscrudo.github.io/#serie) · 01 e 02 · [Arquitetura e exemplos](https://mateuscrudo.github.io/cases/obras.html)

**Como localizar uma matrícula quando os controles divergem?** O Python consolida as abas de campo e de controle, registra a origem e procura evidências para recuperar matrículas. Casos ambíguos ficam para conferência. O Excel permite revisar os dados gravados em SQLite.

**Resultado documentado com dados fictícios** — 126 testes aprovados. A amostra gerou 3 registros com matrícula, hidrômetro e data de execução. [Relatório da execução local](VALIDACAO.md). A [publicação sobre o problema](https://lnkd.in/p/d-g9KxBN) descreve a rotina original. A amostra não mede o tempo economizado pela equipe.

Projeto de portfólio em Python que consolida planilhas de campo e de controle em uma base que pode ser consultada por matrícula. As saídas são um arquivo Excel para conferência e um banco SQLite para consultas.

**Esta é uma demonstração.** As planilhas de entrada são exemplos fictícios, criados pelo script `gerar_demo.py`. Esta versão não depende de acesso a sistemas internos para rodar.

## Por que existe

Quando os dados estão espalhados em planilhas por bairro, encontrar uma matrícula pode exigir abrir vários arquivos e navegar por várias abas. Mesmo depois disso, ainda podem sobrar campos em branco ou divergências entre fontes. O ETL faz a consolidação antes da consulta e mantém a origem dos registros para facilitar a conferência.

## Como funciona

1. Lê as planilhas de entrada e registra o arquivo e a aba de origem.
2. Normaliza diferenças de formato e remove apenas linhas vazias nos campos originais.
3. Para matrículas ausentes, busca correspondências nas fontes de apoio, usando primeiro a ordem de serviço e, quando necessário, endereço e notas. Uma correspondência ambígua não é escolhida automaticamente.
4. Consolida as informações de hidrômetro preservando a origem e exporta a base para Excel e SQLite.

Os cruzamentos não devem multiplicar linhas. Duplicatas que já existiam na origem são preservadas para conferência.

## Entradas e rastreabilidade

- `ENTRADA/WFM/` contém os exemplos de relatórios de campo em Excel. Cada linha consolidada recebe o arquivo e a aba de origem (`ARQUIVO` e `ABA`).
- `ENTRADA/SHAREPOINT/` contém exemplos locais das planilhas de controle. A demo não acessa um SharePoint real. Os controles apoiam as buscas por ordem de serviço (OS), endereço e hidrômetro.
- A leitura dos controles procura a última linha com dados de cadastro. Ela não termina na primeira lacuna nem usa um limite fixo de linhas.

## Regras de tratamento

### Linhas vazias e endereços

- Remove somente linhas vazias nos campos originais. Metadados de origem não contam como conteúdo; `0` e `False` contam.
- Valores equivalentes como `123`, `123.0` e `"123.0"` geram a mesma chave numérica de endereço. Complementos, intervalos e sufixos não são descartados automaticamente.
- Os cruzamentos preservam as linhas remanescentes, inclusive duplicatas que já existiam na fonte.

### Matrícula

A busca é feita em ordem. Uma etapa de recuperação atua somente quando a matrícula ainda não foi preenchida:

| Etapa | Regra |
| --- | --- |
| 1. Dados de campo | Procura a identificação explícita nas Notas de Acatamento e aplica o reconhecimento no campo Complemento. |
| 2. Ordem de serviço | Consulta os controles pela OS. Se várias linhas apontarem para uma só matrícula válida, ela pode ser usada. Se apontarem para matrículas diferentes, essa etapa não escolhe nenhuma. |
| 3. Endereço | Usado quando a OS não resolve. Só preenche com correspondência única e válida. |
| 4. Texto das notas | Para os casos restantes, aplica o reconhecimento adicional nas Notas de Acatamento e só consulta a Nota de Execução/Não Execução se a fonte anterior não trouxer candidato. Ambiguidade na primeira nota bloqueia a escolha pela segunda. |

Os formatos-base são duas ou três letras seguidas de quatro a seis dígitos, ou quatro dígitos seguidos de hífen e duas ou três letras. A normalização de apresentação não remove zeros à esquerda, hífens significativos ou sufixos válidos. Se a busca não fornecer evidência suficiente, a matrícula fica em branco.

### Hidrômetro (HD)

- A ordem de prioridade é **WFM → Comercial → Social → Cliente**. Uma fonte inferior não substitui um código válido de uma fonte superior. A fonte Cliente é consultada pela matrícula exata. A OS ajuda a recuperar a matrícula; não é fonte de HD.
- Um código válido começa com `A` ou `Y`, seguido por dois dígitos de ano, uma série opcional dentre as aceitas pelo código e a numeração. Valores fora do formato não são ajustados à força.
- Dentro da fonte aplicável, prevalece o maior ano indicado no código. Códigos distintos empatados no maior ano são registrados como `CONFLITO`, sem escolha automática.
- Os campos `HD_WFM`, `HD` e `ORIGEM_HD` mantêm o valor original de campo, o valor consolidado e a origem da decisão.

### Data de execução

`DATA_EXECUCAO` é preenchida a partir de `Data Fim Execução`. Se a coluna de origem não existir, o valor fica ausente; nenhuma outra data é usada como substituta.

## Como rodar a demonstração

Na raiz do repositório, no PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:EXECUCAO_AGENTE = "1"
.\.venv\Scripts\python.exe -X utf8 main.py
```

As entradas fictícias já estão incluídas. A variável `EXECUCAO_AGENTE` dispensa a confirmação interativa da etapa SQLite. Ao final, confira `saida/base_obra.xlsx`, `saida/base_obra.db` e o log da execução em `logs/`. Se alguma saída não for atualizada, consulte os avisos do log.


### Como conferir a execução

O fluxo exporta o Excel primeiro e depois grava a tabela `adesoes` no SQLite. O Excel contém a base tratada completa; o SQLite recebe as colunas configuradas para consulta. Os arquivos não são atualizados como uma operação única.

O log registra arquivos lidos, etapas, registros tratados, conflitos, avisos e erros. `STATUS=SUCESSO` por si só não garante que todas as entradas foram lidas nem que o SQLite foi atualizado. Confira os avisos, verifique `sqlite_atualizado=True` e, para validar o conteúdo, compare as contagens e os campos comuns nos dois arquivos.

## Testes

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s testes -t . -p "test_*.py"
```

Os testes exercitam regras de tratamento, correspondências ambíguas, registro de logs e exportação com dados fictícios. O [relatório da demonstração](VALIDACAO.md) documenta a execução registrada.

**Autor:** Mateus Crudo de Barros.
