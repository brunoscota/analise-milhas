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

def analyze_japan(filepath):
    # prog -> [(rota, cabine, orig, dest), [costs]]
    possibilidades = []

    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rota = row.get('rota', '').strip()
            cabine = row.get('cabine', '').strip()
            programa = row.get('programa', '').strip()

            # Filtro por japão: Tokyo, Haneda, Narita, Osaka e apenas cabine Executiva (ou mistas com executiva)
            if 'Tóquio' in rota or 'Tokyo' in rota or 'Osaka' in rota or 'Japão' in rota:
                if 'Executiva' in cabine or 'Primeira' in cabine:  # Puxarei primeira pois costuma ser atrativo tb

                    ida = extract_miles(row.get('custo_ida', ''))
                    volta = extract_miles(row.get('custo_volta', ''))

                    if ida: possibilidades.append((programa, rota, cabine, ida))
                    if volta: possibilidades.append((programa, rota, cabine, volta))

    # unique combinations with min/max
    summary = defaultdict(list)
    for p, r, c, cost in possibilidades:
        summary[(p, r, c)].append(cost)

    output_file = os.path.join(os.path.dirname(__file__), '..', 'insights', 'roteiros', 'roteiro_japao_executiva.md')
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Oportunidades de Voos para o Japão (Executiva e Primeira Classe)\n\n")
        f.write("Abaixo estão todas as rotas que terminam, passam ou iniciam no Japão, extraídas dos alertas, focando em **Cabines Premium**.\n\n")

        # separate by origination (Brazil vs. Others)
        br_routes = []
        intl_routes = []

        for (prog, rota, cab), costs in summary.items():
            avg_cost = sum(costs) // len(costs)
            min_cost = min(costs)

            orig = rota.split('>')[0].strip()
            is_br = orig in ['São Paulo', 'Rio de Janeiro', 'Brasília', 'Campinas', 'Belo Horizonte', 'Salvador', 'Fortaleza', 'Recife', 'Porto Alegre', 'Manaus', 'Belém']

            if is_br:
                br_routes.append((prog, rota, cab, min_cost))
            else:
                intl_routes.append((prog, rota, cab, min_cost))

        # sort by min cost
        br_routes.sort(key=lambda x: x[3])
        intl_routes.sort(key=lambda x: x[3])

        f.write("## 🇧🇷 Saindo do Brasil\n")
        f.write("*Essas rotas originam no Brasil (nota: algumas podem ser para classe Econômica em parte do trecho, dependendo de como a emissão foi composta)*\n\n")
        for prog, rota, cab, cost in br_routes:
            f.write(f"- **{rota}** | *{cab}* via **{prog}**\n")
            f.write(f"  - Custo mínimo: **{cost:,.0f}** milhas/pontos o trecho\n".replace(',', '.'))
        f.write("\n")

        f.write("## 🌍 Com emissão a partir de outro país (Positioning Flight)\n")
        f.write("*Muitas emissões baratas para a Ásia exigem um voo de posicionamento (ex: você chega até a Europa, EUA ou Doha, e emite o bloco para o Japão separadamente).* \n\n")
        for prog, rota, cab, cost in intl_routes:
            f.write(f"- **{rota}** | *{cab}* via **{prog}**\n")
            f.write(f"  - Custo mínimo a partir de: **{cost:,.0f}** milhas/pontos o trecho\n".replace(',', '.'))

    print(f"Japão report generated at: {output_file}")

if __name__ == '__main__':
    analyze_japan(os.path.join(os.path.dirname(__file__), '..', 'sources', 'alerts_parsed.csv'))
