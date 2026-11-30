"""Infraestrutura local de PDF e recuperacao. O agente continua no Claude Code."""
import hashlib
import json
import os
import re
import sqlite3
import tempfile
import unicodedata
from contextlib import closing
from pathlib import Path

BASE = Path(__file__).resolve().parent
LAB = BASE.parent
DOCUMENTOS = {"base": "manual_aurora.pdf", "extenso": "manual_aurora_extenso.pdf"}
VERSAO = "aurora-fts5-v1"
LIMITE_COMPLETO = 45000
STOPWORDS = set("a o as os de da do das dos e em no na nos nas um uma para por com sem que qual quais quando como onde se ou ao voce voces tem ter meu minha eu isso esse essa este esta mais muito pode posso quem sobre preciso saber gostaria sao seria tenho ha".split())


def caminho_pdf(documento="base"):
    if not isinstance(documento, str) or documento not in DOCUMENTOS:
        raise ValueError("Documento invalido. Use base ou extenso.")
    return LAB / "dados" / DOCUMENTOS[documento]


def assinatura(documento="base"):
    return hashlib.sha256(caminho_pdf(documento).read_bytes()).hexdigest()


def extrair_paginas(documento="base"):
    from pypdf import PdfReader
    path = caminho_pdf(documento)
    with path.open("rb") as stream:
        reader = PdfReader(stream)
        if reader.is_encrypted or not 1 <= len(reader.pages) <= 500:
            raise ValueError("Use PDF sem senha com ate 500 paginas.")
        paginas = [{"pagina": i, "texto": page.extract_text().strip()}
                   for i, page in enumerate(reader.pages, 1)]
    if any(not p["texto"] for p in paginas):
        raise ValueError("Ha pagina sem texto extraivel. PDF escaneado exige OCR; este lab usa texto selecionavel.")
    return paginas


def dividir_trechos(paginas, tamanho=1200, sobreposicao=180):
    if not 200 <= tamanho <= 4000 or not 0 <= sobreposicao < tamanho // 2:
        raise ValueError("Use tamanho entre 200 e 4000 e sobreposicao menor que metade do tamanho.")
    result = []
    for pagina in paginas:
        texto, inicio, numero = pagina["texto"], 0, 1
        while inicio < len(texto):
            fim = min(len(texto), inicio + tamanho)
            if fim < len(texto):
                quebra = texto.rfind(" ", inicio + tamanho // 2, fim)
                if quebra > inicio:
                    fim = quebra
            trecho = texto[inicio:fim].strip()
            if trecho:
                result.append({"id": f"P{pagina['pagina']:03d}-T{numero:02d}",
                               "pagina": pagina["pagina"], "texto": trecho})
            if fim == len(texto):
                break
            inicio = max(inicio + 1, fim - sobreposicao)
            numero += 1
    return result


def caminho_indice(documento):
    caminho_pdf(documento)
    return BASE / "indices" / f"{documento}.sqlite3"


def indexar(documento="base", tamanho=1200, sobreposicao=180):
    source_hash = assinatura(documento)
    paginas = extrair_paginas(documento)
    chunks = dividir_trechos(paginas, tamanho, sobreposicao)
    if assinatura(documento) != source_hash:
        raise ValueError("O PDF mudou durante a extracao. Salve o arquivo e repita a indexacao.")
    destino = caminho_indice(documento)
    destino.parent.mkdir(parents=True, exist_ok=True)
    meta = {"versao": VERSAO, "sha256": source_hash, "arquivo": DOCUMENTOS[documento],
            "paginas_total": len(paginas), "trechos_total": len(chunks),
            "tamanho": tamanho, "sobreposicao": sobreposicao}
    descriptor, temporario = tempfile.mkstemp(suffix=".sqlite3", dir=destino.parent)
    os.close(descriptor)
    try:
        with closing(sqlite3.connect(temporario)) as db:
            db.execute("CREATE TABLE metadados (chave TEXT PRIMARY KEY, valor TEXT NOT NULL)")
            db.executemany("INSERT INTO metadados VALUES (?, ?)", [(k, json.dumps(v)) for k, v in meta.items()])
            db.execute("CREATE VIRTUAL TABLE trechos USING fts5(id UNINDEXED, pagina UNINDEXED, texto, tokenize='unicode61 remove_diacritics 2')")
            db.executemany("INSERT INTO trechos (id,pagina,texto) VALUES (?,?,?)",
                           [(c["id"], c["pagina"], c["texto"]) for c in chunks])
            db.commit()
        os.replace(temporario, destino)
    finally:
        Path(temporario).unlink(missing_ok=True)
    return meta


def metadados(documento="base"):
    indice = caminho_indice(documento)
    if not indice.is_file():
        raise ValueError("Indice ausente. Execute indexar.py antes da busca.")
    with closing(sqlite3.connect(indice.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        meta = {k: json.loads(v) for k, v in db.execute("SELECT chave,valor FROM metadados")}
    if meta.get("versao") != VERSAO or meta.get("sha256") != assinatura(documento):
        raise ValueError("PDF alterado ou indice antigo. Execute indexar.py novamente; dados antigos nao foram utilizados.")
    return meta


def termos_busca(pergunta):
    if not isinstance(pergunta, str) or not pergunta.strip() or len(pergunta) > 4000:
        raise ValueError("Digite uma pergunta com ate 4000 caracteres.")
    simples = unicodedata.normalize("NFKD", pergunta).encode("ascii", "ignore").decode().lower()
    return sorted({p[:5] if len(p) > 5 else p for p in re.findall(r"[a-z0-9]+", simples)
                   if p not in STOPWORDS and (len(p) > 2 or p.isdigit())})


def documento_completo(documento="base"):
    paginas = extrair_paginas(documento)
    quantidade = sum(len(p["texto"]) for p in paginas)
    if quantidade > LIMITE_COMPLETO:
        raise ValueError(f"O documento tem {quantidade} caracteres e excede o limite didatico de {LIMITE_COMPLETO}. Nada foi enviado parcialmente. Use base para comparar ou RAG para pesquisar o documento extenso.")
    return {"arquivo": DOCUMENTOS[documento], "sha256": assinatura(documento),
            "estrategia": "documento completo", "paginas_total": len(paginas),
            "paginas_enviadas": [p["pagina"] for p in paginas], "caracteres": quantidade,
            "truncado": False, "paginas": paginas}


def buscar(pergunta, documento="base", k=3):
    if not isinstance(k, int) or isinstance(k, bool) or not 1 <= k <= 5:
        raise ValueError("k deve estar entre 1 e 5.")
    termos = termos_busca(pergunta)
    meta = metadados(documento)
    query = " OR ".join(f'"{t}"*' for t in termos)
    encontrados = []
    if query:
        with closing(sqlite3.connect(caminho_indice(documento).resolve().as_uri() + "?mode=ro", uri=True)) as db:
            rows = db.execute("SELECT id,pagina,texto,bm25(trechos) AS peso FROM trechos WHERE trechos MATCH ? ORDER BY peso, rowid LIMIT ?", (query, k))
            encontrados = [{"id": ident, "pagina": pagina, "texto": texto, "score": -peso}
                           for ident, pagina, texto, peso in rows]
    return {"arquivo": DOCUMENTOS[documento], "sha256": meta["sha256"], "estrategia": "RAG lexical SQLite FTS5 / BM25",
            "pergunta": pergunta, "termos": termos, "paginas_total": meta["paginas_total"],
            "trechos_total": meta["trechos_total"], "k": k,
            "paginas_enviadas": sorted({c["pagina"] for c in encontrados}),
            "caracteres": sum(len(c["texto"]) for c in encontrados), "trechos": encontrados,
            "nota": "Score lexical, nao probabilidade. Somente estes trechos seguem para o modelo; sem embeddings."}
