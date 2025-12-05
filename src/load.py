import duckdb
import os
import time

DATA_DIR = os.path.join("data", "data_silver")
FILE_DIR = os.path.join(DATA_DIR, "produtos_part_*.parquet")
OUTPUT_DIR = os.path.join("data", "data_gold")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "vendas.db")
table_name = "produtos_analytics"


def main():

    print(f"🔁 Iniciando etapa LOAD -> duckdb (destino: {OUTPUT_FILE})")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"📁 Diretório garantido: {OUTPUT_DIR}")

    # Limpeza para teste
    if os.path.exists(OUTPUT_FILE):
        try:
            os.remove(OUTPUT_FILE)
            print(f"🧹 Arquivo antigo removido: {OUTPUT_FILE}")
        except Exception as e:
            print(f"⚠️ Falha ao remover {OUTPUT_FILE}: {e}")
            return

    # PASSO 1: Conectar ao Banco de Dados Persistente
    try:
        print(f"🔌 Conectando ao DuckDB em: {OUTPUT_FILE} ...")
        con = duckdb.connect(database=OUTPUT_FILE)
        print("✅ Conexão estabelecida.")
    except Exception as e:
        print(f"❌ Erro ao conectar ao banco de dados {OUTPUT_FILE}: {e}")
        return

    # PASSO 2: Inserção dos dados
    query = f"""
    CREATE OR REPLACE TABLE {table_name} AS 
    SELECT * FROM '{FILE_DIR}'
    """
    try:
        print(f"📥 Importando arquivos Parquet ({FILE_DIR}) para a tabela {table_name}...")
        t0 = time.time()
        con.execute(query)
        t1 = time.time()
        print(f"✅ Importação concluída em {t1 - t0:.2f}s.")
        try:
            total = con.execute(f"SELECT count(*) FROM {table_name}").fetchone()[0] # type: ignore
            print(f"📊 Total de registros carregados: {total}")
        except Exception as e:
            print(f"⚠️ Não foi possível obter contagem de registros: {e}")
    except Exception as e:
        print(f"❌ Erro ao executar a query de inserção: {e}")
        try:
            con.close()
        except Exception:
            pass
        return

    try:
        con.close()
        print("🔒 Conexão encerrada. Etapa LOAD finalizada com sucesso!")
    except Exception as e:
        print(f"⚠️ Erro ao fechar conexão: {e}")

if __name__ == '__main__':
    main()