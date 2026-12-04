"""Adaptador do painel para o mesmo servidor/indice entregue aos alunos."""
import copy
import importlib.util
from functools import lru_cache
from pathlib import Path

LAB = Path(__file__).resolve().parent / "laboratorio"
SERVER = LAB / "solucoes" / "servidor_mcp_rag.py"
PDF_TOOLS = {"pdf-completo": "ler_manual_completo", "pdf-rag": "buscar_no_manual"}
CATALOG = [{"type": "function", "function": {"name": "ler_manual_completo",
    "description": "Leia o PDF inteiro, respeitando o limite explicito de tamanho.",
    "parameters": {"type": "object", "properties": {"documento": {"type": "string", "default": "base"}}}}},
    {"type": "function", "function": {"name": "buscar_no_manual",
    "description": "Recupere somente trechos relevantes do PDF, com paginas e identificadores.",
    "parameters": {"type": "object", "properties": {"pergunta": {"type": "string"},
    "documento": {"type": "string", "default": "base"}, "k": {"type": "integer", "default": 3}}, "required": ["pergunta"]}}}]


@lru_cache(maxsize=1)
def reference():
    spec = importlib.util.spec_from_file_location("aurora_pdf_reference", LAB / "solucoes" / "biblioteca.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def constrain_catalog(catalog, document, k):
    result = copy.deepcopy(catalog)
    for tool in result:
        props = tool["function"]["parameters"].setdefault("properties", {})
        props["documento"] = {"type": "string", "enum": [document], "default": document}
        if tool["function"]["name"] == "buscar_no_manual":
            props["k"] = {"type": "integer", "enum": [k], "default": k}
    return result


def local_call(name, args):
    if name == "ler_manual_completo":
        return reference().documento_completo(args["documento"])
    if name == "buscar_no_manual":
        return reference().buscar(args["pergunta"], args["documento"], args["k"])
    raise ValueError("Ferramenta PDF desconhecida.")
