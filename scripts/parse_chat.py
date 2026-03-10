import re
import csv
import json
import os

def parse_chat(filepath):
    messages = []
    current_msg = ""
    current_date = ""
    current_sender = ""

    # regex to match start of message
    # e.g. [21/01/26, 16:01:33] ~ Passageiro de Primeira:
    msg_start_re = re.compile(r'^[\s\u200e]*\[(\d{2}/\d{2}/\d{2}, \d{2}:\d{2}:\d{2})\]\s+(.*?):\s+(.*)', re.DOTALL)

    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            match = msg_start_re.match(line)
            if match:
                if current_msg:
                    messages.append({'datetime': current_date, 'sender': current_sender, 'text': current_msg.strip()})
                current_date = match.group(1)
                current_sender = match.group(2)
                current_msg = match.group(3) + "\n"
            else:
                current_msg += line

    if current_msg:
        messages.append({'datetime': current_date, 'sender': current_sender, 'text': current_msg.strip()})

    return messages

def extract_alerts(messages):
    alerts = []

    for msg in messages:
        text = msg['text']
        if 'Dados do alerta' in text:
            lines = [l.strip() for l in text.split('\n')]

            rota, companhia, cabine, itinerario = "", "", "", ""

            # extract basic info
            for line in lines:
                if line.startswith('- Rota:'): rota = line.partition(':')[2].strip()
                elif line.startswith('- Companhia:'): companhia = line.partition(':')[2].strip()
                elif line.startswith('- Cabine:'): cabine = line.partition(':')[2].strip()
                elif line.startswith('- Itinerário:'): itinerario = line.partition(':')[2].strip()

            # find program costs
            # after "Dados do alerta", programs appear.
            # a program name usually has no "-" at the start and is followed by "- Custo ida" etc

            programs = []
            current_program = None
            current_ida = ""
            current_volta = ""
            current_emissao = ""

            in_alert_data = False
            for line in lines:
                if 'Dados do alerta' in line:
                    in_alert_data = True
                    continue

                if in_alert_data:
                    if line == 'Pontos de atenção' or line == 'Links úteis':
                        # save last program if exists
                        if current_program:
                            programs.append({
                                'programa': current_program,
                                'custo_ida': current_ida,
                                'custo_volta': current_volta,
                                'emissao': current_emissao
                            })
                            current_program = None
                        break

                    if line and not line.startswith('-'):
                        # might be a new program (e.g. AAdvantage, LATAM Pass)
                        if current_program:
                            programs.append({
                                'programa': current_program,
                                'custo_ida': current_ida,
                                'custo_volta': current_volta,
                                'emissao': current_emissao
                            })
                        current_program = line
                        current_ida = ""
                        current_volta = ""
                        current_emissao = ""
                    elif line.startswith('- Custo ida:'):
                        current_ida = line.partition(':')[2].strip()
                    elif line.startswith('- Custo volta:'):
                        current_volta = line.partition(':')[2].strip()
                    elif line.startswith('- Emissão:'):
                        current_emissao = line.partition(':')[2].strip()

            for p in programs:
                alerts.append({
                    'datetime': msg['datetime'],
                    'rota': rota,
                    'companhia': companhia,
                    'cabine': cabine,
                    'itinerario': itinerario,
                    'programa': p['programa'],
                    'custo_ida': p['custo_ida'],
                    'custo_volta': p['custo_volta'],
                    # 'emissao': p['emissao']
                })

    return alerts

base_dir = os.path.join(os.path.dirname(__file__), '..', 'sources')
filepath = os.path.join(base_dir, '_chat.txt')
msgs = parse_chat(filepath)
print(f"Total messages parsed: {len(msgs)}")

alerts = extract_alerts(msgs)
print(f"Total alert options extracted: {len(alerts)}")

if alerts:
    csv_file = os.path.join(base_dir, 'alerts_parsed.csv')
    keys = alerts[0].keys()
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        dict_writer = csv.DictWriter(f, keys)
        dict_writer.writeheader()
        dict_writer.writerows(alerts)
    print(f"Data written to {csv_file}")
