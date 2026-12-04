"""Preflight do professor: arquivos, indices, SDK e servidor; nao chama um modelo."""
import argparse
import importlib.util

from motor_painel import PanelError, Provider, load_config, mcp_operation
from pdf_lab import reference


def verificar(autenticar=False):
    for name in ("pypdf", "mcp"):
        if not importlib.util.find_spec(name):
            raise PanelError("Dependencia ausente. Instale requirements-painel.txt no Python da aula 4.")
    lib = reference()
    for documento in ("base", "extenso"):
        meta = lib.metadados(documento)
        print(f"PDF {documento}: {meta['paginas_total']} paginas, indice atualizado.")
    catalog = mcp_operation(server="pdf")
    if {t["name"] for t in catalog["ferramentas"]} != {"ler_manual_completo", "buscar_no_manual"}:
        raise PanelError("Servidor PDF nao anunciou as duas ferramentas.")
    print("MCP local: initialize e tools/list OK.")
    from empacotar_laboratorio import DESTINO, empacotar
    if not DESTINO.is_file():
        empacotar()
    print("ZIP para os alunos disponivel.")
    if autenticar:
        Provider(load_config(simulated=False, azure_cli=True)).credential()
        print("Azure CLI: token obtido em memoria. Nenhuma chamada de modelo foi feita pelo preflight.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--autenticar", action="store_true")
    args = parser.parse_args()
    try:
        verificar(args.autenticar)
    except Exception as error:
        raise SystemExit("Preparacao incompleta: " + str(error))
