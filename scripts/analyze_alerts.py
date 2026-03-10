import csv
import re
import os
from collections import defaultdict

def extract_miles(cost_str):
    if not cost_str:
        return None
    # Extract just the miles/points part
    # format: "± 75.200 milhas + R$ 83,04 taxas" or "90.000 milhas + US$ 12,00 taxas"
    match = re.search(r'(?:±\s*)?([\d\.]+)\s*(?:milhas|pontos|Avios)', cost_str, re.IGNORECASE)
    if match:
        val_str = match.group(1).replace('.', '')
        try:
            return int(val_str)
        except ValueError:
            return None
    return None

def analyze_data(filepath):
    # Dicts to store lists of costs for averaging
    # prog -> rota -> cabine -> [cost1, cost2, ...]
    data_map = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))

    total_alertas = 0
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            p = row.get('programa', '').strip()
            r = row.get('rota', '').strip()
            # simplify cabine string "Executiva + Primeira" to "Executiva" to keep it simpler
            cb = row.get('cabine', '').strip()

            ida = extract_miles(row.get('custo_ida', ''))
            volta = extract_miles(row.get('custo_volta', ''))

            if ida:
                data_map[p][r][cb].append(ida)
                total_alertas += 1
            if volta:
                data_map[p][r][cb].append(volta)
                total_alertas += 1

    # Gen report
    report_file = os.path.join(os.path.dirname(__file__), '..', 'insights', 'analises', 'insights_detalhados.md')
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("# Análise Detalhada por Programa de Fidelidade\n\n")
        f.write(f"Considerando {total_alertas} trechos isolados (ida ou volta) extraídos dos alertas.\n\n")

        # Sort programs by number of routes available in them
        programs_sorted = sorted(data_map.keys(), key=lambda k: sum(len(cbs) for routes in data_map[k].values() for cbs in routes.values()), reverse=True)

        for prog in programs_sorted:
            if not prog:
                continue
            f.write(f"## {prog}\n")

            # Sort routes alphabetically
            routes_sorted = sorted(data_map[prog].keys())

            has_data = False
            for rota in routes_sorted:
                for cabine, costs in sorted(data_map[prog][rota].items()):
                    if costs:
                        has_data = True
                        avg_cost = sum(costs) // len(costs)
                        min_cost = min(costs)
                        max_cost = max(costs)
                        f.write(f"- **{rota}** | *{cabine}*\n")
                        f.write(f"  - Média: **{avg_cost:,.0f}** milhas/pontos\n".replace(',', '.'))
                        if min_cost != max_cost:
                            f.write(f"  - Variação: {min_cost:,.0f} a {max_cost:,.0f} milhas/pontos\n".replace(',', '.'))

            if not has_data:
                f.write("*Nenhum dado de custo extraído com sucesso.*\n")
            f.write("\n")

    print(f"Detailed report written to {report_file}")

if __name__ == '__main__':
    analyze_data(os.path.join(os.path.dirname(__file__), '..', 'sources', 'alerts_parsed.csv'))
