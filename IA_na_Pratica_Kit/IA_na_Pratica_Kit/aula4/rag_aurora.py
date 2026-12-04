"""Demo 2 - Mini-RAG without embeddings: search, join, answer (works with any provider)."""
import os, sys

from dotenv import load_dotenv
from openai import OpenAI
from busca_manual import MANUAL, STOPWORDS, buscar_trechos, carregar_trechos, normalizar, termos

# ---------- PHASE 3: ANSWER (prompt with the retrieved pieces) ----------
def montar_prompt(pergunta: str, achados: list) -> str:
    contexto = "\n\n".join(f"[Seção: {t['secao']}]\n{t['texto']}" for _, t in achados)
    return ("Responda SOMENTE com base nos trechos abaixo; cite a seção usada. "
            "Se a resposta não estiver nos trechos, diga 'Não encontrei isso no manual'.\n\n"
            f"TRECHOS:\n{contexto or '(nenhum trecho encontrado)'}\n\nPERGUNTA: {pergunta}")

def responder(pergunta: str) -> str:
    load_dotenv()
    client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
    r = client.chat.completions.create(model=os.getenv("MODEL"), temperature=0, messages=[
        {"role": "system", "content": "Você é a Aurora, do Café Aurora. Responda em português, em até 3 frases."},
        {"role": "user", "content": montar_prompt(pergunta, buscar_trechos(pergunta))}])
    return r.choices[0].message.content

# ---------- OPTIONAL: search by meaning (embeddings) ----------
# Some providers offer an embeddings endpoint (client.embeddings.create); others don't.
# Check your provider's docs for availability and the embedding model name.
# def buscar_por_embeddings(pergunta, trechos, modelo_embeddings="NOME_DO_MODELO"):
#     client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
#     textos = [pergunta] + [t["texto"] for t in trechos]
#     vetores = [d.embedding for d in client.embeddings.create(model=modelo_embeddings, input=textos).data]
#     similar = lambda a, b: sum(x * y for x, y in zip(a, b))  # dot product = closeness of meaning
#     notas = [similar(vetores[0], v) for v in vetores[1:]]
#     return sorted(zip(notas, trechos), key=lambda p: p[0], reverse=True)[:3]

if __name__ == "__main__":
    pergunta = " ".join(sys.argv[1:]) or input("Pergunta para o manual: ")
    achados = buscar_trechos(pergunta)
    print("\n=== Trechos recuperados ===")
    for nota, t in achados:
        print(f"\n[pontos: {nota}] Seção: {t['secao']}\n{t['texto']}")
    if not achados:
        print("(nenhum trecho com palavras em comum)")
    print("\n=== Resposta da Aurora ===")
    print(responder(pergunta))
