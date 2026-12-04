"""Testes locais: python -m unittest discover -s aula4 -p test_painel.py -v"""
import importlib.util
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import patch

import busca_manual
from motor_painel import Config, PanelError, Provider, Run, mcp_operation, read_web, redact
from painel import make_server


def finish(run):
    for _ in range(24):
        result = run.step()
        if result["status"] in ("concluido", "erro"):
            return result
    raise AssertionError("Execução não terminou")


class RetrievalTests(unittest.TestCase):
    def test_selected_chunks_are_positive_and_bounded(self):
        result = busca_manual.inspecionar_busca("antecedência sinal encomendas trocas", 2)
        self.assertEqual(len(result["selecionados"]), 2)
        self.assertTrue(all(t["pontos"] > 0 for t in result["selecionados"]))
        self.assertTrue(any(t["secao"] == "Encomendas" for t in result["selecionados"]))
        old_style = busca_manual.buscar_trechos("antecedência sinal encomendas trocas", 2)
        self.assertEqual([t["texto"] for _, t in old_style], [t["texto"] for t in result["selecionados"]])

    def test_missing_query_returns_no_evidence(self):
        result = busca_manual.inspecionar_busca("Quem desenhou o logotipo?", 3)
        self.assertEqual(result["selecionados"], [])

    def test_manual_is_read_again_not_cached(self):
        with tempfile.TemporaryDirectory() as directory:
            manual = Path(directory) / "manual.md"
            with patch.object(busca_manual, "MANUAL", manual):
                manual.write_text("## Horários\nAbrimos às 8h.", encoding="utf-8")
                self.assertIn("8h", busca_manual.buscar_trechos("horários")[0][1]["texto"])
                manual.write_text("## Horários\nAbrimos às 9h.", encoding="utf-8")
                self.assertIn("9h", busca_manual.buscar_trechos("horários")[0][1]["texto"])


class SimulationTests(unittest.TestCase):
    def test_all_scenarios_finish_without_network_or_provider(self):
        with patch("motor_painel.urllib.request.urlopen", side_effect=AssertionError("network")), \
             patch("motor_painel.read_web", side_effect=AssertionError("network")), \
             patch("motor_painel.mcp_operation", side_effect=AssertionError("MCP process")):
            for scenario in ("sem-fonte", "web", "mcp", "rag", "automatico"):
                with self.subTest(scenario=scenario):
                    result = finish(Run(Config(), None, "Estoque para 30 pessoas e regra de encomenda no manual", scenario))
                    self.assertEqual(result["status"], "concluido", result["erro"])
                    self.assertTrue(all(c["estimado"] for c in result["chamadas"]))
                    self.assertTrue(result["resposta"])

    def test_mcp_mock_and_local_rag_are_labeled_separately(self):
        result = finish(Run(Config(), None, "Estoque para 60 pessoas e regra de encomenda", "automatico"))
        self.assertEqual({s["origem"] for s in result["fontes"]}, {"simulado", "local real"})
        self.assertIn("faltam 42", result["resposta"])
        self.assertTrue(any(e["tipo"] == "contexto" for e in result["eventos"]))

    def test_rag_only_selected_text_is_sent_to_model(self):
        result = finish(Run(Config(), None, "Qual a regra de encomendas?", "rag", k=1))
        source = result["fontes"][0]["dados"]
        self.assertEqual(len(source["trechos"]), 1)
        context = next(e for e in result["eventos"] if e["tipo"] == "contexto")
        tool = next(m for m in context["detalhes"]["messages"] if m["role"] == "tool")
        self.assertNotIn("candidatos", tool["content"])
        self.assertNotIn("Senha", tool["content"])

    def test_no_source_does_not_invent_and_has_context_pause(self):
        run = Run(Config(), None, "Quantos pães de queijo temos?", "sem-fonte")
        first = run.step()
        self.assertEqual(first["chamadas"], [])
        self.assertEqual(first["eventos"][-1]["tipo"], "contexto")
        result = finish(run)
        self.assertEqual(result["fontes"], [])
        self.assertIn("Não tenho evidências", result["resposta"])

    def test_unknown_answer_and_zero_results(self):
        result = finish(Run(Config(), None, "Quem desenhou o logotipo?", "rag"))
        self.assertIn("Não encontrei isso no manual", result["resposta"])

    def test_runs_do_not_share_history(self):
        first = Run(Config(), None, "Meu nome é Ana", "sem-fonte")
        finish(first)
        second = Run(Config(), None, "Qual é meu nome?", "sem-fonte")
        self.assertNotIn("Ana", json.dumps(second.messages))


class RealFlowTests(unittest.TestCase):
    def test_provider_failure_never_falls_back_to_simulation(self):
        class Failing:
            def complete(self, *args):
                raise PanelError("Chave teste-segredo recusada")
        run = Run(Config(simulated=False, api_key="teste-segredo"), Failing(), "regras", "rag")
        result = finish(run)
        self.assertEqual(result["status"], "erro")
        self.assertEqual(result["resposta"], "")
        self.assertNotIn("teste-segredo", json.dumps(result))

    def test_unavailable_tool_is_not_executed(self):
        class WrongTool:
            def complete(self, *args):
                return {"role": "assistant", "tool_calls": [{"id": "1", "function": {"name": "apagar_arquivo", "arguments": "{}"}}]}, {}
        result = finish(Run(Config(simulated=False), WrongTool(), "regras", "rag"))
        self.assertEqual(result["status"], "erro")
        self.assertEqual(result["fontes"], [])

    def test_credentials_are_redacted_even_from_provider_echo(self):
        secret = "segredo-do-teste"
        class Response:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                pass
            def read(self, limit):
                return json.dumps({"choices": [{"message": {"role": "assistant", "content": secret}}],
                                   "usage": {"prompt_tokens": 5, "completion_tokens": 2}}).encode()
        provider = Provider(Config(False, "https://example.com/v1", "modelo", secret))
        with patch("motor_painel.urllib.request.urlopen", return_value=Response()):
            message, record = provider.complete([{"role": "user", "content": "oi"}])
        self.assertNotIn(secret, json.dumps([message, record]))
        self.assertEqual(record["entrada"], 5)

    def test_web_does_not_fetch_private_or_unapproved_urls(self):
        for url in ("http://127.0.0.1/", "https://example.com/", "https://docs.python.org.evil.invalid/", "https://user:pass@docs.python.org/"):
            with self.subTest(url=url), self.assertRaises(PanelError):
                read_web(url)

    @unittest.skipUnless(importlib.util.find_spec("mcp"), "SDK MCP não instalado neste interpretador")
    def test_actual_mcp_protocol_and_csv(self):
        discovery = mcp_operation()
        self.assertEqual(discovery["transporte"], "stdio")
        self.assertTrue(any(t["name"] == "consultar_estoque" for t in discovery["ferramentas"]))
        result = mcp_operation("consultar_estoque", {"produto": "pão de queijo"})
        self.assertEqual(result["dados"]["produtos"][0]["produto"], "pão de queijo")
        self.assertIsInstance(result["dados"]["produtos"][0]["quantidade"], int)
        self.assertEqual(result["protocolo"][-1]["metodo"], "tools/call")
        missing = mcp_operation("consultar_estoque", {"produto": "produto inexistente"})
        self.assertFalse(missing["dados"]["encontrado"])


class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(Config(api_key="nao-vazar"), 0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)

    def request(self, path, body=None, headers=None):
        req = urllib.request.Request(self.url + path, data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Content-Type": "application/json", **(headers or {})})
        with urllib.request.urlopen(req, timeout=5) as response:
            return json.load(response)

    def test_public_config_and_step_endpoint(self):
        config = self.request("/api/config")
        self.assertNotIn("nao-vazar", json.dumps(config))
        result = self.request("/api/start", {"pergunta": "Quem desenhou o logotipo?", "cenario": "rag"})
        for _ in range(10):
            result = self.request("/api/step", {"id": result["id"]})
            if result["status"] == "concluido":
                break
        self.assertEqual(result["status"], "concluido")
        self.assertIn("Não encontrei", result["resposta"])

    def test_foreign_origin_and_invalid_requests_are_refused(self):
        for data, headers in (({"pergunta": "oi"}, {"Origin": "https://evil.invalid"}),
                              ({"pergunta": ""}, {}), ({"pergunta": "oi", "k": 100}, {}),
                              ({"pergunta": "oi", "cenario": "invalido"}, {})):
            with self.subTest(data=data), self.assertRaises(urllib.error.HTTPError) as ctx:
                self.request("/api/start", data, headers)
            self.assertIn(ctx.exception.code, (400, 403))


if __name__ == "__main__":
    unittest.main()
