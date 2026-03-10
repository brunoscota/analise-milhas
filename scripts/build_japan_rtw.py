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

def build_itinerary(filepath):
    # Dicionários de Hubs
    # Origens no br
    BR_CITIES = ['São Paulo', 'Rio de Janeiro', 'Brasília', 'Belo Horizonte', 'Campinas', 'Salvador']

    # Hub IDAS (Europa, Oriente Medio, Africa) => sentido leste
    IDA_HUBS = ['Doha', 'Dubai', 'Istambul', 'Londres', 'Paris', 'Madri', 'Frankfurt', 'Amsterdam', 'Joanesburgo', 'Cidade do Cabo']

    # Hub VOLTAS (EUA/Canada) => sentido oeste
    VOLTA_HUBS = ['Miami', 'Nova York', 'Orlando', 'Los Angeles', 'Chicago', 'Dallas', 'Boston', 'Houston', 'Toronto', 'Montreal', 'São Francisco', 'Honolulu']

    # Hub ASIA (Hubs próximos para intra-ásia)
    ASIA_HUBS = ['Singapura', 'Hong Kong', 'Seul', 'Xangai', 'Pequim', 'Melborne', 'Sydney'] # oceania allowed too

    costs = []

    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rota = row.get('rota', '').strip()
            cabine = row.get('cabine', '').strip()
            programa = row.get('programa', '').strip()

            ida = extract_miles(row.get('custo_ida', ''))
            volta = extract_miles(row.get('custo_volta', ''))

            # Se for ida e volta no mesmo trecho
            trechos = []
            if ida: trechos.append(ida)
            if volta: trechos.append(volta)
            if not trechos: continue
            custo_minimo = min(trechos)

            orig = rota.split('>')[0].strip()
            dest = rota.split('>')[-1].strip()

            costs.append({
                'orig': orig,
                'dest': dest,
                'cabine': cabine,
                'programa': programa,
                'custo': custo_minimo,
                'full_route': rota
            })

    # Construindo blocos:
    # 1. BR_CITY -> IDA_HUB
    br_to_ida = [c for c in costs if c['orig'] in BR_CITIES and c['dest'] in IDA_HUBS]
    # Filtra as melhores propostas (econômica ou executiva, mas manteremos só melhores por cabine pra não poluir)

    # 2. IDA_HUB -> TOKYO
    ida_to_jp = [c for c in costs if c['orig'] in IDA_HUBS and ('Tóquio' in c['dest'] or 'Tokyo' in c['dest'] or 'Japão' in c['dest']) and ('Executiva' in c['cabine'] or 'Primeira' in c['cabine'])]

    # 3. TOKYO -> VOLTA_HUB ou ASIA_HUB -> VOLTA_HUB (depois TOKYO->ASIA)
    jp_to_us = [c for c in costs if ('Tóquio' in c['orig'] or 'Tokyo' in c['orig']) and c['dest'] in VOLTA_HUBS and ('Executiva' in c['cabine'] or 'Primeira' in c['cabine'])]
    jp_to_asia = [c for c in costs if ('Tóquio' in c['orig'] or 'Tokyo' in c['orig']) and c['dest'] in ASIA_HUBS and ('Executiva' in c['cabine'] or 'Primeira' in c['cabine'])]

    # 4. VOLTA_HUB -> BR_CITY
    us_to_br = [c for c in costs if c['orig'] in VOLTA_HUBS and c['dest'] in BR_CITIES]
    # Adicionar também as em que o user pode pegar BR->US e inverter, como o preço da volta = ida
    us_to_br_inv = [(c['dest'], c['orig'], c['cabine'], c['programa'], c['custo'], c['full_route']) for c in costs if c['orig'] in BR_CITIES and c['dest'] in VOLTA_HUBS]

    output_file = os.path.join(os.path.dirname(__file__), '..', 'insights', 'roteiros', 'roteiro_japao_volta_ao_mundo.md')
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Plano de Emissão: Japão - Roteiro 'Volta ao Mundo'\n\n")
        f.write("Construímos um roteiro completo unindo trechos das promoções, focando na premissa: **Ida via Oriente Médio/Europa** e **Volta via Estados Unidos/Pacífico** (ou vice-versa).\n\n")
        f.write("Atenção: Para os voos de posicionamento do Brasil para os Hubs, incluímos opções Econômicas e Executivas. Valores referem-se ao custo médio *por trecho* mapeado no chat.\n\n")

        f.write("## 🛫 ETAPA 1: O Caminho para o Japão (Sentido Leste)\n\n")

        f.write("### 1.1 Voo de Posicionamento: Brasil ➡️ Doha / Europa\n")
        # Mostrar melhores BR -> Doha
        doha = sorted([c for c in br_to_ida if 'Doha' in c['dest']], key=lambda x: x['custo'])[:5]
        for d in doha:
            f.write(f"- {d['full_route']} | *{d['cabine']}* via {d['programa']}: **{d['custo']:,.0f}**\n".replace(',', '.'))
        madri = sorted([c for c in br_to_ida if 'Madri' in c['dest']], key=lambda x: x['custo'])[:5]
        f.write("\n*E se quiser fazer stop-over na Europa?*\n")
        for m in madri:
            f.write(f"- {m['full_route']} | *{m['cabine']}* via {m['programa']}: **{m['custo']:,.0f}**\n".replace(',', '.'))

        f.write("\n### 1.2 O Voo Premium: Hub ➡️ Japão\n")
        ida_jp_sorted = sorted(ida_to_jp, key=lambda x: x['custo'])
        for d in ida_jp_sorted:
            f.write(f"- {d['full_route']} | *{d['cabine']}* via {d['programa']}: **{d['custo']:,.0f}**\n".replace(',', '.'))

        f.write("\n---\n## 🛬 ETAPA 2: O Retorno (Sentido Oeste - Via Pacífico/EUA)\n\n")

        f.write("### 2.1 O Voo Premium: Japão ➡️ Estados Unidos / Ásia\n")
        # JP to US
        jp_us_sorted = sorted(jp_to_us, key=lambda x: x['custo'])
        if jp_us_sorted:
            for d in jp_us_sorted:
                f.write(f"- {d['full_route']} | *{d['cabine']}* via {d['programa']}: **{d['custo']:,.0f}**\n".replace(',', '.'))
        else:
            f.write("*Não encontramos rotas diretas premium de Tóquio aos EUA nos dados. Analisando as tabelas da AAdvantage e MileagePlus em geral, esse trecho no limite inferior gira em torno de 60.000 a 80.000 milhas.* \n\n")

        # JP to ASIA (para ir pros EUA depois)
        f.write("\n*Alternativa: Posicionamento no Pacífico (Tóquio ➡️ Singapura por ex.)*\n")
        jp_asia_sorted = sorted(jp_to_asia, key=lambda x: x['custo'])
        for d in jp_asia_sorted:
            f.write(f"- {d['full_route']} | *{d['cabine']}* via {d['programa']}: **{d['custo']:,.0f}**\n".replace(',', '.'))

        f.write("\n### 2.2 Voo de Regresso: EUA ➡️ Brasil\n")
        # Mostrar melhores US -> BR baseado nos inverts (já que ida=volta)
        f.write("*Dica: Diversas emissões saindo de Nova York e Miami para o Brasil são imbatíveis via AAdvantage*\n")
        br_us_sorted = sorted(us_to_br_inv, key=lambda x: x[4])
        # pega os top 5 executiva
        us_br_exec = [c for c in br_us_sorted if 'Executiva' in c[2]][:3]
        us_br_eco = [c for c in br_us_sorted if 'Econômica' in c[2]][:4]

        for u in us_br_eco:
            f.write(f"- {u[1]} > {u[0]} (ou inverso: {u[5]}) | *{u[2]}* via {u[3]}: **{u[4]:,.0f}**\n".replace(',', '.'))

        for u in us_br_exec:
            f.write(f"- {u[1]} > {u[0]} (ou inverso: {u[5]}) | *{u[2]}* via {u[3]}: **{u[4]:,.0f}**\n".replace(',', '.'))

        f.write("\n---\n## 🏆 Simulador de Roteiro Campeão (Estimativa)\n")

        f.write("**Roteiro: SP > Doha > Tóquio > Singapura > SP**\n")
        f.write("1. SP > Doha (Iberia/Qatar - Executiva): ~70.000 Avios\n")
        f.write("2. Doha > Tóquio (AAdvantage - Executiva): 40.000 milhas\n")
        f.write("3. Tóquio > Singapura (AAdvantage - Primeira): 40.000 milhas\n")
        f.write("4. *Faltou um voo da Ásia ou EUA final no mapeamento, mas você poderia cruzar com Sweet spots de tabelas fixas (ex: TAP 130k Ásia-BR ou AA 20k EUA-BR).*\n")

        f.write("\n**Roteiro: SP > Miami > Tóquio > Doha > SP**\n")
        f.write("1. SP > Miami (AAdvantage - Econ): ~16.000 milhas\n")
        f.write("2. EUA > Tóquio (Tabela Fixa de mercado não no log, aprox 60-80k AA/United)\n")
        f.write("3. Tóquio > Doha (AAdvantage - Executiva): 40.000 milhas\n")
        f.write("4. Doha > SP (Iberia/Qatar - Executiva): ~70.000 Avios\n")

    print(f"Roteiro Volta ao Mundo gerado em {output_file}")


if __name__ == '__main__':
    build_itinerary(os.path.join(os.path.dirname(__file__), '..', 'sources', 'alerts_parsed.csv'))
