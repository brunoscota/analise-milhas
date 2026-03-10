# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Data analysis project in Python for parsing airline loyalty program alerts from WhatsApp/Telegram chats and generating strategic travel insights — primarily focused on premium-cabin itineraries to Japan.

## Running Scripts

All scripts use only Python standard library (no external dependencies). Run with:

```bash
python3 scripts/parse_chat.py                # Parse raw chat → CSV
python3 scripts/analyze_alerts.py            # Generate analysis reports
python3 scripts/hunt_japan.py                # Find Japan flight opportunities
python3 scripts/build_japan_rtw.py           # Build round-the-world Japan itineraries
python3 scripts/build_japan_rtw_rigoroso.py  # Strict variant with duration rules
```

## Architecture — Data Pipeline

```
sources/_chat.txt  (raw WhatsApp/Telegram messages)
       │
  [parse_chat.py]  ── regex extraction of "Dados do alerta" blocks
       │
sources/alerts_parsed.csv  (structured: rota, companhia, cabine, programa, custo_ida, custo_volta)
       │
       ├── [analyze_alerts.py]           → insights/analises/
       ├── [analyze_alerts_separated.py] → insights/programas/
       ├── [hunt_japan.py]               → insights/roteiros/
       └── [build_japan_rtw*.py]         → insights/roteiros/
```

**Pipeline order matters:** `parse_chat.py` must run first to generate `alerts_parsed.csv`, which all other scripts consume.

## Key Conventions

- **Cost strings** use Brazilian format: `"40.000 milhas + R$ 272,13 taxas"` — dots as thousands separators, commas for decimals.
- **Hub-based routing:** RTW itinerary scripts define geographic hub groups (Brazil, Middle East/Europe, USA, Asia) and build 4-leg routes through them.
- The `extract_miles()` utility handles multiple unit keywords: "milhas", "pontos", "Avios".
- All generated reports are in Portuguese (pt-BR).

## Directory Layout

- `scripts/` — Python processing scripts (the code)
- `sources/` — Input data (chat exports, parsed CSV)
- `insights/analises/` — General analysis and cross-program comparison reports
- `insights/roteiros/` — Japan itinerary and round-the-world route plans
- `insights/programas/` — Per-loyalty-program deep-dive reports (auto-generated)
