from mcp.server.fastmcp import FastMCP
from biblioteca import documento_completo, buscar

servidor = FastMCP("Manual Aurora - completo e RAG")


@servidor.tool()
def ler_manual_completo(documento: str = "base") -> dict:
    """Leia o PDF inteiro: base ou extenso. Acima do limite didatico, retorna erro sem truncar."""
    return documento_completo(documento)


@servidor.tool()
def buscar_no_manual(pergunta: str, documento: str = "base", k: int = 3) -> dict:
    """Recupere ate k trechos do PDF base ou extenso, com arquivo, pagina e id. Requer indice atualizado."""
    return buscar(pergunta, documento, k)


if __name__ == "__main__":
    servidor.run(transport="stdio")
