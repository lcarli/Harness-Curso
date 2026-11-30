"""Atalho de contingencia. Preserva arquivos diferentes em backups individuais."""
import argparse
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def copiar(origem, destino):
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists() and destino.read_bytes() != origem.read_bytes():
        backup = destino.with_name(destino.name + "." + datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".bak")
        shutil.copy2(destino, backup)
        print("Backup:", backup.relative_to(ROOT))
    shutil.copy2(origem, destino)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--etapa", choices=("mcp", "rag"), required=True)
    args = parser.parse_args()
    copiar(ROOT / "solucoes" / "biblioteca.py", ROOT / "trabalho" / "biblioteca.py")
    nome = "servidor_mcp_completo.py" if args.etapa == "mcp" else "servidor_mcp_rag.py"
    copiar(ROOT / "solucoes" / nome, ROOT / "trabalho" / "servidor_mcp.py")
    copiar(ROOT / "modelos" / f"aurora-{args.etapa}.md", ROOT / ".claude" / "agents" / "aurora.md")
    if args.etapa == "rag":
        from indexar import carregar
        lib = carregar()
        for doc in ("base", "extenso"):
            try:
                lib.metadados(doc)
            except (ValueError, OSError):
                pronto = ROOT / "solucoes" / "indices" / f"{doc}.sqlite3"
                if pronto.is_file():
                    copiar(pronto, lib.caminho_indice(doc))
                try:
                    lib.metadados(doc)
                except (ValueError, OSError):
                    lib.indexar(doc)
    from conectar_mcp import main
    main()
    print("Solucao aplicada. Abra uma conversa nova; se necessario, recarregue o VS Code.")
