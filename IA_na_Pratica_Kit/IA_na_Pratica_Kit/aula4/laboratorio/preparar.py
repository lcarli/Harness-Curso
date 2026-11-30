"""Execute uma vez com Python 3.10+; nao configura MCP nem acessa um modelo."""
import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    if sys.version_info < (3, 10):
        raise SystemExit("Use Python 3.10 ou superior; recomendamos 3.12 x64 no Windows.")
    env = ROOT / ".venv"
    python = env / ("Scripts" if os.name == "nt" else "bin") / ("python.exe" if os.name == "nt" else "python")
    if not python.exists():
        venv.EnvBuilder(with_pip=True).create(env)
    result = subprocess.run([str(python), "-m", "pip", "install", "--only-binary=:all:", "-r", str(ROOT / "requirements.txt")])
    if result.returncode:
        raise SystemExit("Instalacao interrompida. No Windows ARM, tente Python 3.12 x64. Nenhum compilador ou pacote global foi instalado por este script.")
    print("Ambiente pronto. Continue na Tarefa 1 do LABORATORIO.md. O MCP ainda nao foi conectado.")


if __name__ == "__main__":
    main()
