"""Gera o ZIP de distribuicao a partir de uma lista explicita, nunca do repositorio inteiro."""
import hashlib
import json
import zipfile
from pathlib import Path

from pdf_lab import LAB, reference

DESTINO = Path(__file__).resolve().parent / "downloads" / "aurora-lab-aula4.zip"
ARQUIVOS = [Path(name) for name in (
    "README.md", "LABORATORIO.md", "INSTRUTOR.md", "requirements.txt", ".gitignore",
    "preparar.py", "preparar.ps1", "conectar_mcp.py", "indexar.py", "usar_solucao.py", "verificar.py")]
ARQUIVOS += [Path(*parts) for parts in (
    (".claude", "agents", "aurora.md"), (".claude", "skills", "consultar-manual", "SKILL.md"),
    ("modelos", "aurora-mcp.md"), ("modelos", "aurora-rag.md"),
    ("modelos", "biblioteca_inicial.py"), ("modelos", "servidor_inicial.py"),
    ("solucoes", "biblioteca.py"), ("solucoes", "servidor_mcp_completo.py"),
    ("solucoes", "servidor_mcp_rag.py"), ("solucoes", "indices", "base.sqlite3"),
    ("solucoes", "indices", "extenso.sqlite3"), ("dados", "manual_aurora.pdf"),
    ("dados", "manual_aurora_extenso.pdf"), ("trabalho", ".gitkeep"))]


def empacotar():
    for doc in ("base", "extenso"):
        reference().metadados(doc)
    manifesto = {"formato": 1, "arquivos": {}}
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    temporario = DESTINO.with_suffix(".zip.tmp")
    try:
        with zipfile.ZipFile(temporario, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as pacote:
            for relativo in ARQUIVOS:
                raw = (LAB / relativo).read_bytes()
                nome = "aurora-lab-aula4/" + relativo.as_posix()
                pacote.writestr(nome, raw)
                manifesto["arquivos"][relativo.as_posix()] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
            pacote.writestr("aurora-lab-aula4/manifesto.json", json.dumps(manifesto, ensure_ascii=False, indent=2))
        temporario.replace(DESTINO)
    finally:
        temporario.unlink(missing_ok=True)
    return DESTINO


if __name__ == "__main__":
    destino = empacotar()
    print(f"Pronto: {destino.name} ({destino.stat().st_size:,} bytes). Sem .env, .venv ou configuracao MCP pessoal.")
