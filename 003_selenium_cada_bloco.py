import requests
import pandas as pd
from datetime import datetime
from time import sleep
import os

bloco_inicial = 879930
bloco_final = 931000


output_file = r'********\dados_blocos.xlsx'
csv_backup = r'*********\dados_blocos.csv'

# RETOMAR DE ONDE PAROU: se o CSV já existe, lê o que já foi coletado
dados = []
blocos_ja_feitos = set()
if os.path.exists(csv_backup):
    df_existente = pd.read_csv(csv_backup)
    dados = df_existente.to_dict('records')
    blocos_ja_feitos = set(df_existente['Bloco'].tolist())
    print(f"Retomando: {len(blocos_ja_feitos)} blocos já coletados.")

for bloco in range(bloco_inicial, bloco_final + 1):
    if bloco in blocos_ja_feitos:
        continue  # pula blocos já coletados

    try:
        hash_url = f'https://mempool.space/api/block-height/{bloco}'
        block_hash = requests.get(hash_url, timeout=15).text.strip()

        block_url = f'https://mempool.space/api/v1/block/{block_hash}'
        info = requests.get(block_url, timeout=15).json()

        extras = info.get('extras', {})
        timestamp = info.get('timestamp')

        usd_price = None
        if timestamp:
            price_url = f'https://mempool.space/api/v1/historical-price?timestamp={timestamp}'
            price_data = requests.get(price_url, timeout=15).json()
            if price_data.get('prices'):
                usd_price = price_data['prices'][0].get('USD')

        taxa_btc = extras.get('totalFees', 0) / 1e8
        taxa_usd = taxa_btc * usd_price if usd_price else None
        pool_nome = extras.get('pool', {}).get('name')

        dados.append({
            'Bloco': bloco,
            'Taxa em BTC': taxa_btc,
            'Taxa em USD': taxa_usd,
            'Data e horario': datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S') if timestamp else None,
            'Minerador': pool_nome
        })
        print(f"Bloco {bloco} OK - {pool_nome} - {taxa_btc} BTC")

        # Salvar CSV a cada 50 blocos (mais rápido que Excel, e funciona como backup)
        if bloco % 50 == 0:
            pd.DataFrame(dados).to_csv(csv_backup, index=False, encoding='utf-8-sig')

        sleep(0.2)

    except Exception as e:
        print(f"Erro no bloco {bloco}: {e}")
        dados.append({
            'Bloco': bloco, 'Taxa em BTC': None, 'Taxa em USD': None,
            'Data e horario': None, 'Minerador': None
        })

# Salva tudo no final: CSV (rápido) e Excel (formatado)
df_final = pd.DataFrame(dados).sort_values('Bloco').reset_index(drop=True)
df_final.to_csv(csv_backup, index=False, encoding='utf-8-sig')
df_final.to_excel(output_file, index=False)
print(f"\nConcluído! {len(df_final)} blocos salvos em:")
print(f"  - {output_file}")
print(f"  - {csv_backup}")