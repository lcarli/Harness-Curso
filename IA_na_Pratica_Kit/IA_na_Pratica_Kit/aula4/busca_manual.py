"""Recuperacao lexical local, independente de modelo e de credenciais."""
import re
import unicodedata
from pathlib import Path

MANUAL = Path(__file__).parent / "docs" / "manual_aurora.md"
STOPWORDS = set("a o as os de da do das dos e é em no na nos nas um uma para por com sem que "
                "qual quais quando como onde se ou ao à vocês voce voces tem ter meu minha "
                "eu me isso esse essa este esta mais muito pode posso".split())


def normalizar(texto):
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()


def termos(texto):
    palavras = re.findall(r"[a-z0-9]+", normalizar(texto))
    return {p[:5] for p in palavras if p not in STOPWORDS and len(p) > 2}


def carregar_trechos(tamanho=500, sobra=80, caminho=None):
    texto = Path(caminho or MANUAL).read_text(encoding="utf-8")
    trechos = []
    for bloco in re.split(r"\n(?=## )", texto):
        linhas = bloco.strip().splitlines()
        if not linhas:
            continue
        secao, corpo = linhas[0].lstrip("# ").strip(), "\n".join(linhas[1:])
        atual = ""
        for paragrafo in [p.strip() for p in corpo.split("\n\n") if p.strip()]:
            if atual and len(atual) + len(paragrafo) > tamanho:
                trechos.append({"secao": secao, "texto": atual})
                atual = "..." + atual[-sobra:]
            atual = (atual + "\n" + paragrafo).strip()
        if atual:
            trechos.append({"secao": secao, "texto": atual})
    return trechos


def buscar_trechos(pergunta, k=3):
    procurados = termos(pergunta)
    pontuados = [(len(procurados & termos(t["secao"] + " " + t["texto"])), t)
                 for t in carregar_trechos()]
    return sorted((p for p in pontuados if p[0] > 0), key=lambda p: p[0], reverse=True)[:k]


def inspecionar_busca(pergunta, k=3):
    procurados = termos(pergunta)
    candidatos = []
    for i, trecho in enumerate(carregar_trechos(), 1):
        comuns = sorted(procurados & termos(trecho["secao"] + " " + trecho["texto"]))
        candidatos.append({"id": f"T{i:02d}", **trecho, "pontos": len(comuns), "termos": comuns})
    candidatos.sort(key=lambda t: t["pontos"], reverse=True)
    selecionados = [t for t in candidatos if t["pontos"] > 0][:k]
    return {"arquivo": "docs/manual_aurora.md", "metodo": "Palavras-chave (prefixos de 5 letras), sem embeddings",
            "termos_consulta": sorted(procurados), "k": k,
            "candidatos": candidatos, "selecionados": selecionados}
