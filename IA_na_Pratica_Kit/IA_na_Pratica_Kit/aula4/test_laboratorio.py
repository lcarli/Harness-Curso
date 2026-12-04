import hashlib
import importlib.util
import json
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

from motor_painel import Config, PanelError, Run, mcp_operation
from pdf_lab import LAB, reference
from test_painel import finish


@unittest.skipUnless(importlib.util.find_spec("pypdf"), "Instale requirements-painel.txt")
class PdfLabTests(unittest.TestCase):
    def test_real_pdf_sizes_and_bounded_retrieval(self):
        lib = reference()
        full = lib.documento_completo()
        rag = lib.buscar("Qual a antecedência e o sinal para encomendas acima de 50 unidades?")
        self.assertEqual(full["paginas_total"], 24)
        self.assertEqual(lib.metadados("extenso")["paginas_total"], 120)
        self.assertEqual(full["sha256"], rag["sha256"])
        self.assertLess(rag["caracteres"], full["caracteres"])
        self.assertIn(17, rag["paginas_enviadas"])
        self.assertLessEqual(len(rag["trechos"]), 3)
        self.assertTrue(all(len(c["texto"]) <= 1200 for c in rag["trechos"]))
        text = full["paginas"][16]["texto"]
        self.assertIn("24 horas", text)
        self.assertIn("30%", text)
        self.assertFalse(full["truncado"])

    def test_missing_question_and_full_document_limit(self):
        self.assertEqual(reference().buscar("Quem desenhou o logotipo?")["trechos"], [])
        with self.assertRaisesRegex(ValueError, "excede"):
            reference().documento_completo("extenso")
        with self.assertRaises(ValueError):
            reference().buscar("regras", "..")
        with self.assertRaises(ValueError):
            reference().buscar("regras", k=True)
        reference().buscar("' OR DROP TABLE trechos --")
        self.assertTrue(reference().buscar("antecedência sinal encomendas")["trechos"])

    def test_index_replacement_and_changed_pdf_are_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "dados").mkdir()
            (root / "solucoes").mkdir()
            shutil.copy2(LAB / "dados" / "manual_aurora.pdf", root / "dados" / "manual_aurora.pdf")
            code = root / "solucoes" / "biblioteca.py"
            shutil.copy2(LAB / "solucoes" / "biblioteca.py", code)
            spec = importlib.util.spec_from_file_location("temp_pdf_library", code)
            lib = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(lib)
            first = lib.indexar()
            lib.indexar()
            self.assertEqual(first, lib.metadados())
            self.assertEqual(list((root / "solucoes" / "indices").glob("tmp*")), [])
            pdf = root / "dados" / "manual_aurora.pdf"
            with pdf.open("ab") as stream:
                stream.write(b"\n% changed test source\n")
            with self.assertRaisesRegex(ValueError, "alterado"):
                lib.buscar("antecedência")
            lib.indexar()
            self.assertNotEqual(first["sha256"], lib.metadados()["sha256"])

    def test_comparison_has_same_question_catalog_and_document(self):
        question = "Qual a antecedência e o sinal para encomendas acima de 50 unidades?"
        full = finish(Run(Config(), None, question, "pdf-completo"))
        rag = finish(Run(Config(), None, question, "pdf-rag"))
        self.assertEqual(full["status"], "concluido", full["erro"])
        self.assertEqual(rag["status"], "concluido", rag["erro"])
        self.assertEqual(full["chamadas"][0]["pedido"], rag["chamadas"][0]["pedido"])
        self.assertEqual(full["fontes"][0]["dados"]["sha256"], rag["fontes"][0]["dados"]["sha256"])
        self.assertGreater(sum(c["entrada"] for c in full["chamadas"]), sum(c["entrada"] for c in rag["chamadas"]))

    def test_large_pdf_failure_is_not_a_silent_fallback(self):
        full = finish(Run(Config(), None, "Qual a antecedência?", "pdf-completo", document="extenso"))
        rag = finish(Run(Config(), None, "Qual a antecedência?", "pdf-rag", document="extenso"))
        self.assertEqual(full["status"], "erro")
        self.assertIn("excede", full["erro"])
        self.assertEqual(full["fontes"], [])
        self.assertEqual(rag["status"], "concluido", rag["erro"])

    @unittest.skipUnless(importlib.util.find_spec("mcp"), "SDK MCP ausente")
    def test_pdf_over_actual_mcp(self):
        catalog = mcp_operation(server="pdf")
        self.assertEqual({t["name"] for t in catalog["ferramentas"]}, {"ler_manual_completo", "buscar_no_manual"})
        result = mcp_operation("buscar_no_manual", {"pergunta": "antecedência e sinal de encomendas", "documento": "extenso", "k": 2}, server="pdf")
        self.assertIn(17, result["dados"]["paginas_enviadas"])
        self.assertEqual(result["dados"]["paginas_total"], 120)
        self.assertEqual(result["protocolo"][-1]["metodo"], "tools/call")
        with self.assertRaisesRegex(PanelError, "excede"):
            mcp_operation("ler_manual_completo", {"documento": "extenso"}, server="pdf")


class PackageTests(unittest.TestCase):
    def test_distribution_contains_only_portable_lab_files(self):
        from empacotar_laboratorio import DESTINO
        with zipfile.ZipFile(DESTINO) as archive:
            names = archive.namelist()
            self.assertTrue(any(n.endswith("LABORATORIO.md") for n in names))
            self.assertTrue(any(n.endswith("solucoes/indices/base.sqlite3") for n in names))
            self.assertFalse(any(Path(n).name in (".env", ".mcp.json") or ".venv/" in n or "__pycache__" in n for n in names))
            manifest = json.loads(archive.read("aurora-lab-aula4/manifesto.json"))
            for name, metadata in manifest["arquivos"].items():
                raw = archive.read("aurora-lab-aula4/" + name)
                self.assertEqual(hashlib.sha256(raw).hexdigest(), metadata["sha256"])
                self.assertNotIn(b"lramoscostah", raw)
                self.assertNotIn(b"agenttestlucas", raw)
            agent = archive.read("aurora-lab-aula4/.claude/agents/aurora.md").decode()
            self.assertIn("tools: Glob", agent)
