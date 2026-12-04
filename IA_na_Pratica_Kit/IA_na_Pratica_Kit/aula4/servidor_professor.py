"""Publica as mesmas ferramentas da solucao dos alunos, apenas em HTTP local."""
import argparse
import sys
from pathlib import Path


def criar_servidor(porta=8767):
    sys.path.insert(0, str(Path(__file__).resolve().parent / "laboratorio" / "solucoes"))
    from servidor_mcp_rag import servidor

    servidor.settings.host = "127.0.0.1"
    servidor.settings.port = porta
    servidor.settings.stateless_http = True
    servidor.settings.json_response = True
    return servidor


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--porta", type=int, default=8767)
    args = parser.parse_args()
    if not 1024 <= args.porta <= 65535:
        parser.error("Use uma porta entre 1024 e 65535.")
    criar_servidor(args.porta).run(transport="streamable-http")
