import csv
import re
import os
from collections import defaultdict

def extract_miles(cost_str):
    if not cost_str:
        return None
    match = re.search(r'(?:±\s*)?([\d\.]+)\s*(?:milhas|pontos|Avios)', cost_str, re.IGNORECASE)
    if match:
        val_str = match.group(1).replace('.', '')
        try:
            return int(val_str)
        except ValueError:
            return None
    return None

def analyze_data(filepath):
    data_map = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))

    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            p = row.get('programa', '').strip()
            # replace slash or other problematic chars from program name if any
            if p:
                p = p.replace('/', '_').replace(' ', '_')

            r = row.get('rota', '').strip()
            cb = row.get('cabine', '').strip()

            ida = extract_miles(row.get('custo_ida', ''))
            volta = extract_miles(row.get('custo_volta', ''))

            if ida:
                data_map[p][r][cb].append(ida)
            if volta:
                data_map[p][r][cb].append(volta)

    output_dir = os.path.join(os.path.dirname(__file__), '..', 'insights', 'programas')
    os.makedirs(output_dir, exist_ok=True)

    for prog, routes in data_map.items():
        if not prog:
            continue

        report_file = os.path.join(output_dir, f'{prog}.md')
        total_trechos = sum(len(cbs) for cbs in routes.values())

        with open(report_file, 'w', encoding='utf-8') as f:
            # Revert formatting for display
            display_prog = prog.replace('_', ' ')
            f.write(f"# Análise Detalhada: {display_prog}\n\n")

            routes_sorted = sorted(routes.keys())

            has_data = False
            for rota in routes_sorted:
                for cabine, costs in sorted(routes[rota].items()):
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

    print(f"Generated {len(data_map)} files in {output_dir}")

if __name__ == '__main__':
    analyze_data(os.path.join(os.path.dirname(__file__), '..', 'sources', 'alerts_parsed.csv'))
