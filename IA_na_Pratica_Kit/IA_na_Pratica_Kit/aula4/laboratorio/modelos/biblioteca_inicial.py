"""Copie para trabalho/biblioteca.py e implemente com ajuda do Claude Code."""


def extrair_paginas(documento="base"):
    raise NotImplementedError("Tarefa 2: extrair o PDF com pypdf, preservando a pagina de cada texto.")


def documento_completo(documento="base"):
    raise NotImplementedError("Tarefa 2: retornar arquivo, paginas, paginas_total e caracteres; limite explicito de 45000.")


def dividir_trechos(paginas, tamanho=1200, sobreposicao=180):
    raise NotImplementedError("Tarefa 3: dividir por pagina, preservando id e sobreposicao.")


def indexar(documento="base", tamanho=1200, sobreposicao=180):
    raise NotImplementedError("Tarefa 3: persistir SQLite FTS5, metadados e hash do PDF.")


def buscar(pergunta, documento="base", k=3):
    raise NotImplementedError("Tarefa 3: consultar BM25 e devolver somente os trechos selecionados.")
