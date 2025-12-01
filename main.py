import os
import sys
import importlib
import traceback
from datetime import datetime

PIPELINE_STAGES = [
    "extract",
    "transform",
    "load"
]

def run_stage(stage):
    try:

        module = importlib.import_module(stage)

        if not hasattr(module, 'main'):
            print(f"❌ O módulo '{stage}' não possui função main().")
            return False

        module.main()
        print(f"✅ Etapa '{stage}' concluída com sucesso.")
        return True
    
    except Exception as e:
        print('Aconteceu o seguinte erro: {e}')
        traceback.print_exc()
        return False


def main():
    print("=" * 70)
    print("🏗️  Iniciando pipeline ETL")
    print(f"🕒 Início: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    success_count = 0
    total_stages = len(PIPELINE_STAGES)
    # Adiciona os módulos extract, transform, e load para o ambiente global (PATH).

    base_dir = os.path.dirname(os.path.abspath(__file__))

    sys.path.append(os.path.join(base_dir, 'src'))

    for stage in PIPELINE_STAGES:
        resultado = run_stage(stage)
        if resultado:
            success_count += 1
        else:
            print(f"\n\n🛑 FLUXO INTERROMPIDO. Falha na etapa: {stage}. {success_count}/{total_stages} etapas executadas.")
            print(f"🕒 Fim: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            sys.exit(1) # Encerra com código de erro
    print("\n" + "=" * 70)
    print(f"🎉 Pipeline ETL Concluída com Sucesso! {success_count}/{total_stages} etapas executadas.")
    print(f"🕒 Fim: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    # Saída bem-sucedida (código 0)
    sys.exit(0)

if __name__ == "__main__":
    main()