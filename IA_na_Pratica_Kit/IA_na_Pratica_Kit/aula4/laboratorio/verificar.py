"""Verifica o servidor via MCP real, sem chamar modelo ou usar uma chave de API."""
import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent
PERGUNTA = "Qual a antecedência e o sinal para encomendas acima de 50 unidades?"


async def verificar(etapa="rag", referencia=False):
    nome = "servidor_mcp_completo.py" if etapa == "mcp" else "servidor_mcp_rag.py"
    server = ROOT / "solucoes" / nome if referencia else ROOT / "trabalho" / "servidor_mcp.py"
    if not server.is_file():
        raise ValueError("Servidor ausente. Crie trabalho/servidor_mcp.py ou aplique a solucao.")
    params = StdioServerParameters(command=sys.executable, args=[str(server)],
                                  env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    with open(os.devnull, "w") as errors:
        async with stdio_client(params, errlog=errors) as (read, write):
            async with ClientSession(read, write) as session:
                hello = await session.initialize()
                catalog = await session.list_tools()
                names = {t.name for t in catalog.tools}
                required = {"ler_manual_completo"} | ({"buscar_no_manual"} if etapa == "rag" else set())
                name = "buscar_no_manual" if etapa == "rag" else "ler_manual_completo"
                args = {"documento": "base"}
                if etapa == "rag":
                    args.update(pergunta=PERGUNTA, k=3)
                result = await session.call_tool(name, args) if required <= names else None
    if not required <= names:
        raise ValueError("Ferramentas esperadas ausentes: " + ", ".join(sorted(required - names)))
    if result.isError:
        raise ValueError("A ferramenta retornou erro: " + " ".join(c.text for c in result.content if c.type == "text"))
    data = result.structuredContent
    if data is None:
        data = json.loads("\n".join(c.text for c in result.content if c.type == "text"))
    if not isinstance(data, dict):
        raise ValueError("A ferramenta deve retornar um objeto estruturado.")
    partes = data.get("trechos" if etapa == "rag" else "paginas", [])
    if etapa == "rag":
        if not 1 <= len(partes) <= 3 or 17 not in data.get("paginas_enviadas", []):
            raise ValueError("A busca deve recuperar de 1 a 3 trechos, incluindo a evidencia da pagina 17.")
    elif [p.get("pagina") for p in partes] != list(range(1, 25)) or data.get("truncado") is not False:
        raise ValueError("A leitura completa deve retornar as 24 paginas numeradas, sem truncar.")
    evidencia = " ".join(p.get("texto", "") for p in partes if p.get("pagina") == 17)
    if "24 horas" not in evidencia or "30%" not in evidencia:
        raise ValueError("O texto retornado nao contem a regra de controle na pagina 17.")
    if not all(p.get("texto", "").strip() for p in partes):
        raise ValueError("O resultado contem pagina ou trecho sem texto.")
    print(json.dumps({"status": "OK", "protocolo": hello.protocolVersion,
                      "ferramentas": sorted(names), "paginas_total": data.get("paginas_total"),
                      "paginas_enviadas": len(data.get("paginas_enviadas", [])),
                      "pagina_17_presente": True, "caracteres_retornados": data.get("caracteres")}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--etapa", choices=("mcp", "rag"), required=True)
    parser.add_argument("--referencia", action="store_true")
    args = parser.parse_args()
    try:
        asyncio.run(asyncio.wait_for(verificar(args.etapa, args.referencia), timeout=40))
    except Exception as error:
        print("FALHA:", str(error), file=sys.stderr)
        raise SystemExit(1)
