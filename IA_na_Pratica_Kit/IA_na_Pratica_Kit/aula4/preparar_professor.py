"""Prepara somente o workspace GitHub Copilot do professor e os indices compartilhados."""
import argparse
import json
import socket
import sqlite3
from pathlib import Path

from pdf_lab import reference

WORKSPACE = Path(__file__).resolve().parent / "professor"


def preparar(porta=8767, workspace=WORKSPACE):
    if not 1024 <= porta <= 65535:
        raise ValueError("Use uma porta entre 1024 e 65535.")
    with socket.socket() as sock:
        try:
            sock.bind(("127.0.0.1", porta))
        except OSError as error:
            raise ValueError(f"Porta {porta} indisponivel. Use iniciar-professor.ps1 -Porta OUTRA_PORTA.") from error
    lib = reference()
    for documento in ("base", "extenso"):
        try:
            meta = lib.metadados(documento)
        except (ValueError, sqlite3.DatabaseError):
            meta = lib.indexar(documento)
        print(f"RAG {documento}: {meta['paginas_total']} paginas, indice atualizado.")
    workspace.mkdir(parents=True, exist_ok=True)
    destino = workspace / ".mcp.json"
    config = json.loads(destino.read_text(encoding="utf-8-sig")) if destino.exists() else {}
    url = f"http://127.0.0.1:{porta}/mcp"
    config.setdefault("mcpServers", {})["manualAurora"] = {"type": "http", "url": url, "tools": ["*"]}
    text = json.dumps(config, ensure_ascii=False, indent=2) + "\n"
    if not destino.exists() or destino.read_text(encoding="utf-8-sig") != text:
        destino.write_text(text, encoding="utf-8")
    print(f"GitHub Copilot: professor\\.mcp.json configurado para {url}")
    return destino


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--porta", type=int, default=8767)
    args = parser.parse_args()
    try:
        preparar(args.porta)
    except Exception as error:
        raise SystemExit("Preparacao incompleta: " + str(error))
