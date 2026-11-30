"""Cria a configuracao de projeto com caminhos absolutos desta maquina."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    python = ROOT / ".venv" / ("Scripts" if os.name == "nt" else "bin") / ("python.exe" if os.name == "nt" else "python")
    server = ROOT / "trabalho" / "servidor_mcp.py"
    if not python.is_file() or not server.is_file():
        raise SystemExit("Execute preparar.py e crie trabalho/servidor_mcp.py antes de conectar.")
    dest = ROOT / ".mcp.json"
    data = json.loads(dest.read_text(encoding="utf-8-sig")) if dest.exists() else {}
    data.setdefault("mcpServers", {})["manual_aurora"] = {
        "type": "stdio", "command": str(python), "args": [str(server)],
        "env": {"PYTHONIOENCODING": "utf-8"}}
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(".mcp.json criado/atualizado. Reabra o Claude Code e aprove o servidor de projeto manual_aurora.")


if __name__ == "__main__":
    main()
