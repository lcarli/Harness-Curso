import asyncio
import importlib.util
import json
import socket
import tempfile
import threading
import time
import unittest
from pathlib import Path

from preparar_professor import preparar


@unittest.skipUnless(importlib.util.find_spec("mcp") and importlib.util.find_spec("pypdf"), "Instale requirements-painel.txt")
class ProfessorTests(unittest.TestCase):
    def test_workspace_config_preserves_other_servers_and_rejects_busy_port(self):
        with tempfile.TemporaryDirectory() as directory, socket.socket() as sock:
            root = Path(directory)
            path = root / ".mcp.json"
            other = {"type": "http", "url": "https://example.invalid/mcp"}
            path.write_text(json.dumps({"mcpServers": {"existente": other}}))
            sock.bind(("127.0.0.1", 0))
            sock.listen()
            port = sock.getsockname()[1]
            with self.assertRaisesRegex(ValueError, "indisponivel"):
                preparar(port, root)
            self.assertNotIn("manualAurora", json.loads(path.read_text())["mcpServers"])
            sock.close()
            preparar(port, root)
            first = path.read_text()
            preparar(port, root)
            self.assertEqual(first, path.read_text())
            data = json.loads(first)["mcpServers"]
            self.assertEqual(data["existente"], other)
            self.assertEqual(data["manualAurora"]["url"], f"http://127.0.0.1:{port}/mcp")

    def test_actual_http_mcp_serves_full_document_and_rag(self):
        import uvicorn
        from mcp import ClientSession
        from mcp.client.streamable_http import streamablehttp_client
        from servidor_professor import criar_servidor

        async def check(url):
            async with streamablehttp_client(url) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    full = await session.call_tool("ler_manual_completo", {"documento": "base"})
                    rag = await session.call_tool("buscar_no_manual", {"pergunta": "antecedencia e sinal para encomendas", "documento": "extenso", "k": 1})
                    missing = await session.call_tool("buscar_no_manual", {"pergunta": "Quem desenhou o logotipo?"})
            return tools, full, rag, missing

        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
            server = uvicorn.Server(uvicorn.Config(criar_servidor(port).streamable_http_app(), log_level="error"))
            thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
            thread.start()
            try:
                deadline = time.monotonic() + 10
                while not server.started and thread.is_alive() and time.monotonic() < deadline:
                    time.sleep(0.05)
                self.assertTrue(server.started, "Servidor HTTP nao iniciou.")
                tools, full, rag, missing = asyncio.run(asyncio.wait_for(check(f"http://127.0.0.1:{port}/mcp"), 30))
                self.assertEqual({t.name for t in tools.tools}, {"ler_manual_completo", "buscar_no_manual"})
                self.assertFalse(full.isError)
                self.assertFalse(rag.isError)
                self.assertFalse(missing.isError)
                def data(result):
                    return result.structuredContent or json.loads("\n".join(c.text for c in result.content if c.type == "text"))
                self.assertEqual(len(data(full)["paginas"]), 24)
                self.assertEqual(data(rag)["paginas_total"], 120)
                self.assertEqual(data(rag)["paginas_enviadas"], [17])
                self.assertEqual(len(data(rag)["trechos"]), 1)
                self.assertEqual(data(missing)["trechos"], [])
            finally:
                server.should_exit = True
                thread.join(timeout=10)
                self.assertFalse(thread.is_alive(), "Servidor de teste nao encerrou.")
