# Voos — Análise de Alertas de Milhas Aéreas

Projeto de análise de dados para extrair, processar e gerar insights estratégicos a partir de alertas de passagens aéreas com milhas, recebidos via WhatsApp/Telegram.

O foco principal é identificar oportunidades que ocorreram para apromorar o foco em acúmulo de milhas e programas selecionados com foco em emissões futuras.

## O que este projeto faz

1. **Extrai** alertas estruturados de exportações de chat (WhatsApp/Telegram)
2. **Analisa** custos por programa de fidelidade, rota, companhia e cabine
3. **Gera relatórios** comparativos entre programas nacionais e internacionais

## Pipeline de Dados

```
sources/_chat.txt               Exportação bruta do chat
        │
   parse_chat.py                Extração via regex dos blocos "Dados do alerta"
        │
sources/alerts_parsed.csv        CSV estruturado (rota, companhia, cabine, programa, custos)
        │
        ├── analyze_alerts.py             → insights/analises/
        ├── analyze_alerts_separated.py  → insights/programas/
```

## Como usar

**Pré-requisito:** Python 3 (usa apenas bibliotecas padrão — sem dependências externas).

### 1. Parsear o chat

Coloque a exportação do chat em `sources/_chat.txt` e execute:

```bash
python3 scripts/parse_chat.py
```

Gera o arquivo `sources/alerts_parsed.csv` com os alertas estruturados.

### 2. Gerar análises

```bash
python3 scripts/analyze_alerts.py
```

Produz os relatórios em `insights/analises/` e os detalhamentos por programa em `insights/programas/`.

## Estrutura do Projeto

```
scripts/                        Scripts de processamento
  parse_chat.py                 Extrator de alertas do chat
  analyze_alerts.py             Gerador de análises e relatórios
  analyze_alerts_separated.py   Gerador de análises por programa

sources/                         Dados de entrada
  _chat.txt                     Exportação bruta do chat
  alerts_parsed.csv             Alertas extraídos em CSV

insights/                       Relatórios gerados
  analises/                     Análises e comparativos
  programas/                    Análise individual por programa (19 programas)
```

## Relatórios Gerados

### Análises

- [Resumo executivo](insights/analises/insights.md)
- [Análise detalhada por programa](insights/analises/insights_detalhados.md)
- [Comparativo — Programas nacionais](insights/analises/analise_cruzada_programas_nacionais.md)
- [Comparativo — Programas internacionais](insights/analises/analise_cruzada_programas_internacionais.md)

### Por programa

| Programa | Programa | Programa |
|----------|----------|----------|
| [AAdvantage](insights/programas/AAdvantage.md) | [Flying Blue](insights/programas/Flying_Blue.md) | [Miles & More](insights/programas/Miles_&_More.md) |
| [Aeroplan](insights/programas/Aeroplan.md) | [Flying Club](insights/programas/Flying_Club.md) | [Privilege Club](insights/programas/Privilege_Club.md) |
| [Alaska Atmos Rewards](insights/programas/Alaska_Atmos_Rewards.md) | [Iberia Club](insights/programas/Iberia_Club.md) | [Qantas Frequent Flyer](insights/programas/Qantas_Frequent_Flyer.md) |
| [Azul Fidelidade](insights/programas/Azul_Fidelidade.md) | [LATAM Pass](insights/programas/LATAM_Pass.md) | [Smiles](insights/programas/Smiles.md) |
| [British Airways Club](insights/programas/British_Airways_Club.md) | [Lifemiles](insights/programas/lifemiles.md) | [SUMA](insights/programas/SUMA.md) |
| [ConnectMiles](insights/programas/ConnectMiles.md) | [MileagePlus](insights/programas/MileagePlus.md) | [TAP Miles&Go](insights/programas/TAP_Miles&Go.md) |
| [Finnair Plus](insights/programas/Finnair_Plus.md) | | |

## Dados Analisados (snapshot)

- **1.859** opções de emissão extraídas
- **19** programas de fidelidade
- **10+** companhias aéreas
- Cabines: Executiva (51%), Econômica (41%), Primeira Classe (5%), Premium Economy (1%)
- Rotas mais frequentes: São Paulo → Miami, Buenos Aires, Joanesburgo, Cidade do Cabo, Nova York
