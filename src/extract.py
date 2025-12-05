# --- BLOCO 1: IMPORTS E CONFIGURAÇÃO ---
import os
from datetime import datetime
from pathlib import Path
import json
import requests
import time
import dotenv

dotenv.load_dotenv(dotenv_path=Path(__file__).parent.parent / '.env')

DATA_DIR = os.path.join("data", "data_bronze")
os.makedirs(DATA_DIR, exist_ok=True)

OUTPUT_FILE = os.path.join(DATA_DIR, "produtos_bronze.jsonl")

URL_BASE = os.getenv('API_URL')
MAX_RETRIES = 3
BUFFER_SIZE = 10
REQUEST_TIMEOUT = 10
PAUSE_BETWEEN_REQUESTS = 0.3


# --- BLOCO 2: CLIENTE HTTP RESILIENTE ---

# Função para fazer requisições HTTP com retries e backoff exponencial
def fazer_requisicao_com_retry(url: str) -> list[dict] | None:
    print(f"🔎 iniciar request resiliente -> url: {url} | timeout: {REQUEST_TIMEOUT}s | max_retries: {MAX_RETRIES}")
    for attempt in range(1, MAX_RETRIES + 1):
        print(f"🔁 tentativa {attempt}/{MAX_RETRIES} para {url}")
        try:
            resp = requests.get(url, timeout=REQUEST_TIMEOUT)
            if not resp.ok:
                print(f"⚠️  Erro HTTP {resp.status_code} em {url} (tentativa {attempt}/{MAX_RETRIES})")
            else:
                try:
                    data = resp.json()
                    print(f"✅ Requisição bem-sucedida em tentativa {attempt} -> {url}")
                    return data
                except ValueError:
                    print(f"⚠️  Resposta inválida (não é JSON): {url}")
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Erro de rede em {url}: {e} (tentativa {attempt}/{MAX_RETRIES})")

        backoff = 1 * (2 ** (attempt - 1))
        print(f"⏳ Aguardando backoff {backoff}s antes da próxima tentativa...")
        time.sleep(backoff)
    print(f"❌ Falha após {MAX_RETRIES} tentativas: {url}")
    return None


# --- BLOCO 3: GERADOR DE DADOS (YIELD) ---

# Função geradora para extrair produtos da API
def extrair_produtos_api():
    url = URL_BASE
    print(f"📥 Iniciando coleta da lista completa de Produtos... (URL: {url})")
    if not url:
        print("❌ URL da API não configurada. Verifique API_URL no .env")
        return

    data = fazer_requisicao_com_retry(url)  # type: ignore
    if data:
        try:
            total = len(data) if hasattr(data, "__len__") else "desconhecido"
            print(f"ℹ️ Recebidos {total} itens da API — iniciando yield por produto")
        except Exception:
            print("ℹ️ Dados recebidos — iniciando yield por produto")
        for produto in data:
            yield produto
            # pequeno pause para evitar sobrecarregar a API (configurável)
            time.sleep(PAUSE_BETWEEN_REQUESTS)
    else:
        print("⚠️ Nenhum dado retornado da API.")


# --- BLOCO 4: PERSISTÊNCIA (SALVAR) ---

# Função para salvar dados em arquivo JSONL
def salvar_no_disco(dados, caminho_arquivo):
    """
    Recebe uma lista de dados (buffer).
    Transforma em string JSON.
    Salva no arquivo (Append).
    """
    print(f"💾 Gravando {len(dados)} itens em {caminho_arquivo} (modo append)...")
    with open(caminho_arquivo, "a", encoding='utf-8') as f:
        for item in dados:
            linha_json = json.dumps(item, ensure_ascii=False)
            f.write(linha_json + "\n")
    print(f"✅ Salvamento concluído: {len(dados)} itens adicionados em {caminho_arquivo}")


# --- BLOCO 5: ORQUESTRADOR (MAIN) ---

# Função principal para orquestrar a extração e salvamento dos dados
def main():
    print(f"▶️ Iniciando etapa EXTRACT -> arquivo destino: {OUTPUT_FILE}")

    # Limpa arquivo antigo, se existir
    if os.path.exists(OUTPUT_FILE):
        try:
            os.remove(OUTPUT_FILE)
            print("🧹 Arquivo antigo removido para evitar duplicatas.")
        except Exception as e:
            print(f"⚠️ Falha ao remover arquivo antigo {OUTPUT_FILE}: {e}")
            return

    buffer = []
    total_processados = 0

    # Coleta dados em buffer e salva em lote
    for item in extrair_produtos_api():
        buffer.append(item)
        total_processados += 1
        if len(buffer) >= BUFFER_SIZE:
            print(f"🔄 Buffer atingiu {BUFFER_SIZE} itens — salvando lote (total processados: {total_processados})")
            salvar_no_disco(buffer, OUTPUT_FILE)
            buffer.clear()
    if buffer:
        print(f"🔄 Salvando último lote restante ({len(buffer)} itens) — total processados: {total_processados}")
        salvar_no_disco(buffer, OUTPUT_FILE)

    print(f"🎉 Extração concluída. Total de itens processados: {total_processados}. Etapa EXTRACT finalizada com sucesso!")
    
if __name__ == "__main__":
    main()