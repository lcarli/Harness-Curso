"""Copie para trabalho/servidor_mcp.py e registre as ferramentas do exercicio."""
from mcp.server.fastmcp import FastMCP

servidor = FastMCP("Manual Aurora - exercicio")

# Tarefa 2: importe documento_completo e exponha ler_manual_completo.
# Tarefa 3: importe buscar e exponha buscar_no_manual.

if __name__ == "__main__":
    servidor.run(transport="stdio")
