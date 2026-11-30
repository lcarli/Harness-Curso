from mcp.server.fastmcp import FastMCP
from biblioteca import documento_completo

servidor = FastMCP("Manual Aurora - leitura integral")


@servidor.tool()
def ler_manual_completo(documento: str = "base") -> dict:
    """Leia o PDF inteiro: base ou extenso. Documentos acima do limite retornam erro, nao texto truncado."""
    return documento_completo(documento)


if __name__ == "__main__":
    servidor.run(transport="stdio")
