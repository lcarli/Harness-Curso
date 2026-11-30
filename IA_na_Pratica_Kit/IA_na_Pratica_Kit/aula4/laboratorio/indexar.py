import argparse
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def carregar(referencia=False):
    arquivo = ROOT / ("solucoes" if referencia else "trabalho") / "biblioteca.py"
    if not arquivo.is_file():
        raise SystemExit("Crie trabalho/biblioteca.py ou use usar_solucao.py --etapa rag.")
    spec = importlib.util.spec_from_file_location("biblioteca_do_lab", arquivo)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--documento", choices=("base", "extenso", "todos"), default="base")
    parser.add_argument("--referencia", action="store_true", help="Prepara os indices das solucoes, nao do aluno.")
    args = parser.parse_args()
    lib = carregar(args.referencia)
    for documento in (("base", "extenso") if args.documento == "todos" else (args.documento,)):
        print(json.dumps(lib.indexar(documento), ensure_ascii=False))
