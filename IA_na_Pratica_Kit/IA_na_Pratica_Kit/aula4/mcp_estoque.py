"""Servidor MCP real, local e somente de leitura. Transport: stdio."""
import csv
from pathlib import Path

from busca_manual import normalizar

ESTOQUE = Path(__file__).parent.parent / "aula3" / "dados" / "estoque.csv"


def ler_estoque(produto=""):
    with ESTOQUE.open(encoding="utf-8-sig", newline="") as arquivo:
        produtos = [{**linha, "quantidade": int(linha["quantidade"])} for linha in csv.DictReader(arquivo)]
    if produto.strip():
        produtos = [p for p in produtos if normalizar(p["produto"]) == normalizar(produto.strip())]
    return {"fonte": "aula3/dados/estoque.csv", "dados_ficticios": True,
            "produtos": produtos, "encontrado": bool(produtos)}


def main():
    from mcp.server.fastmcp import FastMCP
    servidor = FastMCP("Estoque do Cafe Aurora")

    @servidor.tool()
    def consultar_estoque(produto: str = "") -> dict:
        """Leia o estoque atual. Produto vazio lista todos. Nao registra compras nem altera dados."""
        return ler_estoque(produto)

    servidor.run(transport="stdio")


if __name__ == "__main__":
    main()
