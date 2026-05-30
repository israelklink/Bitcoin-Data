# Coletor de Dados de Blocos Bitcoin

Script em Python que coleta dados de blocos da rede Bitcoin usando a API pública do [mempool.space](https://mempool.space) e salva o resultado em planilhas `.csv` e `.xlsx`.

Para cada bloco em um intervalo definido, o script registra a taxa total paga em BTC e em USD, a data/hora de mineração e o pool que minerou o bloco.

## Funcionalidades

- Coleta de dados de blocos por intervalo de altura (block height).
- Conversão automática das taxas de BTC para USD usando o preço histórico no momento de cada bloco.
- **Retomada automática:** se a execução for interrompida, o script continua de onde parou ao ser reiniciado, sem recoletar blocos já processados.
- Backup incremental em CSV a cada 50 blocos.
- Exportação final em CSV (rápido, com encoding `utf-8-sig`) e Excel (`.xlsx`, formatado).

## Dados coletados

Para cada bloco, são registradas as seguintes colunas:

| Coluna | Descrição |
|---|---|
| `Bloco` | Altura do bloco (block height) |
| `Taxa em BTC` | Soma das taxas do bloco, em BTC |
| `Taxa em USD` | Soma das taxas convertida para dólares |
| `Data e horario` | Data e hora da mineração (`AAAA-MM-DD HH:MM:SS`) |
| `Minerador` | Nome do pool que minerou o bloco |

## Requisitos

- Python 3.8 ou superior
- Bibliotecas:
  - `requests`
  - `pandas`
  - `openpyxl` (necessária para gerar o arquivo `.xlsx`)

Instale as dependências com:

```bash
pip install requests pandas openpyxl
```

## Configuração

Antes de executar, ajuste as variáveis no início do script:

```python
bloco_inicial = 879930          # Altura do primeiro bloco a coletar
bloco_final   = 931000          # Altura do último bloco a coletar
output_file   = r'CAMINHO\dados_blocos.xlsx'   # Arquivo Excel de saída
csv_backup    = r'CAMINHO\dados_blocos.csv'    # Arquivo CSV de backup/saída
```

Substitua `CAMINHO` pelo diretório onde os arquivos devem ser salvos.

## Como usar

```bash
python coletor_blocos.py
```

Durante a execução, o progresso é exibido no terminal, bloco a bloco. Ao final, os dados completos são salvos nos arquivos CSV e Excel configurados.

Se o script for interrompido (por erro de rede, fechamento etc.), basta executá-lo novamente: ele lê o CSV de backup e retoma a coleta a partir do último bloco salvo.

## Como funciona

1. Verifica se já existe um CSV de backup. Em caso positivo, carrega os blocos já coletados para não repetir o trabalho.
2. Para cada bloco do intervalo:
   - Obtém o *hash* do bloco a partir da sua altura.
   - Busca as informações detalhadas do bloco.
   - Consulta o preço histórico do BTC no *timestamp* do bloco.
   - Calcula as taxas em BTC e em USD e identifica o pool minerador.
3. Salva um backup parcial em CSV a cada 50 blocos.
4. Aguarda 0,2 segundo entre as requisições para não sobrecarregar a API.
5. Em caso de erro em um bloco específico, registra a linha com valores nulos e continua.
6. Ao final, ordena os dados por bloco e exporta para CSV e Excel.

## Observações

- O script usa a API pública e gratuita do mempool.space. Evite reduzir demais o intervalo de espera (`sleep`) para não ser bloqueado por excesso de requisições.
- A coleta de intervalos grandes pode levar bastante tempo, já que cada bloco gera múltiplas requisições à API.
- O encoding `utf-8-sig` garante que nomes de pools com caracteres especiais sejam exibidos corretamente no Excel.

## Licença

Defina aqui a licença do projeto (por exemplo, MIT) caso pretenda compartilhá-lo.