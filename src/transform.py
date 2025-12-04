import pandas as pd
import os
import sys
from pathlib import Path

DATA_DIR = os.path.join("data", "data_bronze")
FILE_PATH = os.path.join(DATA_DIR, "produtos_bronze.jsonl")
OUTPUT_DIR = os.path.join("data", "data_silver")


def main():

    print(f"⚙️ Iniciando transformação do arquivo principal: {os.path.basename(FILE_PATH)}")

    # Criar diretório de saída se não existir
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Limpar arquivos Parquet antigos no diretório de saída
    for f in os.listdir(OUTPUT_DIR):
        if f.endswith(".parquet"):
            os.remove(os.path.join(OUTPUT_DIR, f))

    # Verificar se o arquivo de entrada existe
    if not os.path.exists(FILE_PATH):
        print(f"❌ Erro: Arquivo entrada {FILE_PATH} não encontrado.")
        sys.exit(1)

    # Leitura do arquivo JSONL em chunks
    try:
        df = pd.read_json(FILE_PATH, lines=True, chunksize=5)
    except Exception as e:
        print(f"❌ Erro ao ler o arquivo {FILE_PATH}: {e}")
        sys.exit(1)

    # Processamento de cada chunk
    for i, chunk in enumerate(df):

        print(f"🔄 Processando chunk {i}...")

        # Transformações específicas
        df_rating = chunk['rating'].apply(pd.Series)
        chunk = pd.concat([chunk.drop(columns=['rating']), df_rating], axis=1)
        chunk['category'] = chunk['category'].str.upper()
        
        # Gera um nome único para cada pedaço: part_0.parquet, part_1.parquet...
        nome_arquivo = f"produtos_part_{i}.parquet"
        caminho_completo = os.path.join(OUTPUT_DIR, nome_arquivo)
        
        # Salvando o chunk transformado em formato Parquet
        chunk.to_parquet(caminho_completo, index=False)
        
        print(f"✅ Lote {i} salvo: {nome_arquivo}")

if __name__ == "__main__":
    main()