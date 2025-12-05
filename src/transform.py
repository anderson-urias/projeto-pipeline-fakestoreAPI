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
    print(f"📁 Diretório de saída garantido: {OUTPUT_DIR}")

    # Limpar arquivos Parquet antigos no diretório de saída
    for f in os.listdir(OUTPUT_DIR):
        if f.endswith(".parquet"):
            caminho = os.path.join(OUTPUT_DIR, f)
            try:
                os.remove(caminho)
                print(f"🧹 Removido arquivo antigo: {f}")
            except Exception as e:
                print(f"⚠️ Falha ao remover {f}: {e}")

    # Verificar se o arquivo de entrada existe
    if not os.path.exists(FILE_PATH):
        print(f"❌ Erro: Arquivo entrada {FILE_PATH} não encontrado.")
        sys.exit(1)

    # Leitura do arquivo JSONL em chunks
    try:
        print(f"📥 Lendo JSONL em modo chunk (lines=True, chunksize=5): {FILE_PATH}")
        df = pd.read_json(FILE_PATH, lines=True, chunksize=5)
        print("✅ Iterador de chunks criado com sucesso.")
    except Exception as e:
        print(f"❌ Erro ao ler o arquivo {FILE_PATH}: {e}")
        sys.exit(1)

    # Processamento de cada chunk
    for i, chunk in enumerate(df):

        print(f"🔄 Processando chunk {i} (linhas: {len(chunk)})...")

        # Transformações específicas
        print("🔧 Expandindo coluna 'rating' para colunas separadas...")
        df_rating = chunk['rating'].apply(pd.Series)
        chunk = pd.concat([chunk.drop(columns=['rating']), df_rating], axis=1)
        print(f"🔧 Colunas após expansão: {chunk.columns.tolist()}")

        chunk['category'] = chunk['category'].str.upper()
        print("🔤 Campo 'category' convertido para maiúsculas.")
        
        # Gera um nome único para cada pedaço: part_0.parquet, part_1.parquet...
        nome_arquivo = f"produtos_part_{i}.parquet"
        caminho_completo = os.path.join(OUTPUT_DIR, nome_arquivo)
        
        # Salvando o chunk transformado em formato Parquet
        print(f"💾 Salvando chunk {i} para {caminho_completo} (linhas: {len(chunk)})...")
        chunk.to_parquet(caminho_completo, index=False)
        
        print(f"✅ Lote {i} salvo: {nome_arquivo}")

    print("🎉 Transformação concluída. Etapa TRANSFORM finalizada com sucesso!")
if __name__ == "__main__":
    main()