"""Confere entradas reais e o gabarito reservado, sem modificar os desafios."""

import argparse
import csv
import importlib.util
import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path


RAIZ = Path(__file__).resolve().parent.parent
PACOTES = RAIZ / "challenges"
GABARITO = Path(__file__).with_name("gabarito.json")
D = Decimal


def ler_csv(pasta, nome, delimitador=","):
    with (PACOTES / pasta / "dados" / nome).open(encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=delimitador)
        linhas = list(leitor)
        assert all(None not in x and None not in x.values() for x in linhas), nome
        return linhas


def ler_jsonl(nome):
    return [
        json.loads(x) for x in (PACOTES / "05_atendimento" / "dados" / nome)
        .read_text(encoding="utf-8").splitlines()
    ]


def centavos(texto, brasileiro=False):
    padrao = r"(?:\d{1,3}(?:\.\d{3})+|\d+),\d{2}" if brasileiro else r"\d+\.\d{2}"
    if not re.fullmatch(padrao, texto):
        raise ValueError(f"Valor invalido: {texto!r}")
    normalizado = texto.replace(".", "").replace(",", ".") if brasileiro else texto
    return int(D(normalizado) * 100)


def dinheiro(inteiro):
    return format(D(inteiro) / 100, ".2f")


def percentual(numerador, denominador):
    if not denominador:
        return None
    return str((D(numerador) / D(denominador) * 100).quantize(D(".01"), rounding=ROUND_HALF_UP))


def total_referencia(itens, desconto):
    if not isinstance(itens, list) or not itens:
        raise ValueError("itens")
    if type(desconto) is not int or not 0 <= desconto <= 100:
        raise ValueError("desconto_percentual")
    subtotal = D(0)
    for item in itens:
        if not isinstance(item, dict):
            raise ValueError("itens")
        quantidade = item.get("quantidade")
        if type(quantidade) is not int or quantidade <= 0:
            raise ValueError("quantidade")
        preco = item.get("preco")
        if isinstance(preco, bool) or not isinstance(preco, (int, float, str)):
            raise ValueError("preco")
        if isinstance(preco, str) and (not preco.strip() or "," in preco):
            raise ValueError("preco")
        try:
            valor = D(str(preco))
        except InvalidOperation as exc:
            raise ValueError("preco") from exc
        if not valor.is_finite() or valor < 0 or valor != valor.quantize(D(".01")):
            raise ValueError("preco")
        subtotal += quantidade * valor
    produtos = (subtotal * (100 - desconto) / 100).quantize(D(".01"), rounding=ROUND_HALF_UP)
    return produtos + (20 if produtos < 250 else 0)


def conferir_checkout():
    pedidos = json.loads(
        (PACOTES / "01_checkout" / "dados" / "pedidos.json").read_text(encoding="utf-8")
    )
    assert len(pedidos) == 36
    assert len({p["pedido_id"] for p in pedidos}) == len(pedidos)
    resultados = {}
    for p in pedidos:
        try:
            resultados[p["pedido_id"]] = {"total": format(total_referencia(p["itens"], p["desconto_percentual"]), ".2f")}
        except ValueError as exc:
            resultados[p["pedido_id"]] = {"erro": "ValueError", "campo": str(exc)}
    assert resultados["P001"] == {"total": "245.00"}
    assert resultados["P004"] == {"total": "29.14"}
    assert resultados["P006"] == {"total": "20.00"}
    assert resultados["P007"] == {"total": "20.09"}
    assert resultados["P032"] == {"total": "250.00"}
    return {"pedidos": len(pedidos), "resultados": resultados}


def conferir_negocios():
    pasta = PACOTES / "02_requisitos" / "documentos"
    ids = set()
    for caminho in pasta.glob("*.md"):
        encontrados = re.findall(r"^\| ([A-Z]+-\d+) \|", caminho.read_text(encoding="utf-8"), re.M)
        assert not ids.intersection(encontrados), caminho
        ids.update(encontrados)
    backlog = ler_csv("02_requisitos", "backlog_legado.csv")
    exemplos = ler_csv("02_requisitos", "solicitacoes_exemplo.csv")
    assert len(backlog) == 16 and len(exemplos) == 18
    assert all(x["fonte_original"] in ids for x in backlog)
    return {"fontes_identificadas": len(ids), "itens_backlog": 16, "solicitacoes": 18}


def conferir_bi():
    pasta = "03_indicadores"
    snapshots = ler_csv(pasta, "pedidos.csv")
    itens_raw = ler_csv(pasta, "itens.csv")
    devolucoes_raw = ler_csv(pasta, "devolucoes.csv")
    produtos = {p["produto_id"]: p for p in ler_csv(pasta, "produtos.csv")}
    grupos = defaultdict(list)
    for p in snapshots:
        grupos[p["pedido_id"]].append(p)
    pedidos, conflitos = {}, []
    for pid, versoes in grupos.items():
        maior = max(int(p["versao"]) for p in versoes)
        atuais = [p for p in versoes if int(p["versao"]) == maior]
        assinaturas = {
            tuple((k, v) for k, v in p.items() if k != "extraido_em") for p in atuais
        }
        if len(assinaturas) > 1:
            conflitos.append(pid)
        else:
            pedidos[pid] = atuais[0]
    assert conflitos == ["V00333"]
    qualidade = Counter()
    itens, vistos = {}, {}
    receita = defaultdict(int)
    unidades = defaultdict(int)
    ids_vendidos = defaultdict(set)
    for linha, item in enumerate(itens_raw, 2):
        iid, pid = item["item_id"], item["pedido_id"]
        if iid in vistos:
            assert item == vistos[iid], (iid, linha)
            qualidade["item_duplicado"] += 1
            continue
        vistos[iid] = item
        if pid not in pedidos:
            qualidade["item_pedido_conflitante" if pid in conflitos else "item_sem_pedido"] += 1
            continue
        if item["produto_id"] not in produtos:
            qualidade["item_sem_produto"] += 1
            continue
        pedido = pedidos[pid]
        if pedido["status"] != "concluido":
            continue
        itens[iid] = item
        chave = (pedido["data_pedido"][:7], pedido["canal_id"], item["produto_id"])
        receita[chave] += int(item["quantidade"]) * centavos(item["preco_unitario"]) - centavos(item["desconto_item"])
        unidades[chave] += int(item["quantidade"])
        ids_vendidos[chave[0]].add(pid)
    devolucoes, candidatas = {}, defaultdict(list)
    for dev in devolucoes_raw:
        did = dev["devolucao_id"]
        if did in devolucoes:
            assert dev == devolucoes[did]
            qualidade["devolucao_duplicada"] += 1
            continue
        devolucoes[did] = dev
        if dev["status"] != "aprovada":
            qualidade["devolucao_pendente"] += 1
        elif dev["item_id"] not in itens:
            qualidade["devolucao_sem_item_elegivel"] += 1
        else:
            candidatas[dev["item_id"]].append(dev)
    reembolsos, qtd_devolvida = defaultdict(int), defaultdict(int)
    for iid, eventos in candidatas.items():
        item = itens[iid]
        if sum(int(x["quantidade"]) for x in eventos) > int(item["quantidade"]):
            qualidade["devolucao_excessiva"] += len(eventos)
            continue
        pedido = pedidos[item["pedido_id"]]
        for dev in eventos:
            assert date.fromisoformat(dev["data_efetivacao"]) >= date.fromisoformat(pedido["data_pedido"])
            chave = (dev["data_efetivacao"][:7], pedido["canal_id"], item["produto_id"])
            reembolsos[chave] += centavos(dev["valor_reembolsado"])
            qtd_devolvida[chave] += int(dev["quantidade"])
    meses = {}
    for mes in ("2026-10", "2026-11"):
        vendas = sum(v for k, v in receita.items() if k[0] == mes)
        dev = sum(v for k, v in reembolsos.items() if k[0] == mes)
        qtd = len(ids_vendidos[mes])
        meses[mes] = {
            "receita_vendas": dinheiro(vendas), "devolucoes": dinheiro(dev),
            "receita_liquida": dinheiro(vendas - dev), "pedidos": qtd,
            "ticket_medio": str((D(vendas) / 100 / qtd).quantize(D(".01"), rounding=ROUND_HALF_UP)),
        }
    canais = {}
    for meta in ler_csv(pasta, "metas.csv"):
        if meta["mes"] != "2026-11":
            continue
        canal = meta["canal_id"]
        liquido = (
            sum(v for k, v in receita.items() if k[:2] == ("2026-11", canal))
            - sum(v for k, v in reembolsos.items() if k[:2] == ("2026-11", canal))
        )
        canais[canal] = {
            "receita_liquida": dinheiro(liquido),
            "meta": meta["meta_receita_liquida"],
            "atingimento_percentual": percentual(liquido, centavos(meta["meta_receita_liquida"])),
        }
    por_produto = {}
    for pid, produto in produtos.items():
        por_produto[pid] = {
            "nome": produto["nome"],
            "unidades_liquidas": sum(v for k, v in unidades.items() if k[0] == "2026-11" and k[2] == pid)
            - sum(v for k, v in qtd_devolvida.items() if k[0] == "2026-11" and k[2] == pid),
            "receita_liquida": dinheiro(
                sum(v for k, v in receita.items() if k[0] == "2026-11" and k[2] == pid)
                - sum(v for k, v in reembolsos.items() if k[0] == "2026-11" and k[2] == pid)
            ),
        }
    liquido_out = centavos(meses["2026-10"]["receita_liquida"])
    liquido_nov = centavos(meses["2026-11"]["receita_liquida"])
    assert sum(centavos(c["receita_liquida"]) for c in canais.values()) == liquido_nov
    assert sum(centavos(p["receita_liquida"]) for p in por_produto.values()) == liquido_nov
    auditoria = {}
    for pid in ("V00001", "V00241", "V00538"):
        auditoria[pid] = {
            "data": pedidos[pid]["data_pedido"], "canal": pedidos[pid]["canal_id"],
            "receita_vendas": dinheiro(sum(
                int(x["quantidade"]) * centavos(x["preco_unitario"]) - centavos(x["desconto_item"])
                for x in itens.values() if x["pedido_id"] == pid
            )),
        }
    return {
        "linhas_pedidos": len(snapshots), "pedidos_distintos": len(grupos),
        "linhas_itens": len(itens_raw), "linhas_devolucoes": len(devolucoes_raw),
        "status_selecionados": dict(Counter(p["status"] for p in pedidos.values())),
        "pedidos_em_conflito": conflitos, "qualidade": dict(qualidade),
        "meses": meses, "novembro_canais": canais, "novembro_produtos": por_produto,
        "crescimento_percentual": percentual(liquido_nov - liquido_out, liquido_out),
        "amostras_para_conferencia": auditoria,
    }


def conferir_financeiro():
    pasta = "04_conciliacao"
    titulos = {t["titulo"]: t for t in ler_csv(pasta, "titulos.csv", ";")}
    ativos = {k: v for k, v in titulos.items() if v["situacao"] == "ativo"}
    grupos = defaultdict(list)
    for banco, nome, separador in (
        ("aurora", "banco_aurora.csv", ";"), ("horizonte", "banco_horizonte.csv", ",")
    ):
        for linha, x in enumerate(ler_csv(pasta, nome, separador), 2):
            if banco == "aurora":
                tx, titulo, data_raw, tipo, valor_raw, ref = (
                    x["transacao"], x["titulo"], x["data"], x["tipo"], x["valor"], x["referencia"]
                )
                formato = "%d/%m/%Y"
            else:
                tx, titulo, data_raw, tipo, valor_raw, ref = (
                    x["transaction_id"], x["invoice_id"], x["posted_at"], x["kind"], x["amount"], x["original_id"]
                )
                formato = "%Y-%m-%d"
            try:
                data = datetime.strptime(data_raw, formato).date()
            except ValueError:
                data = None
            try:
                valor = centavos(valor_raw, banco == "aurora")
                if valor <= 0:
                    raise ValueError("valor deve ser positivo")
            except ValueError:
                valor = None
            movimento = {
                "banco": banco, "transacao": tx.strip(), "titulo": titulo.strip(),
                "data": data, "tipo": "credito" if tipo in ("CREDITO", "payment") else "estorno",
                "valor": valor, "referencia": ref.strip(), "arquivo": nome, "linha": linha,
                "data_invalida": data_raw if data is None else "",
                "valor_invalido": valor_raw if valor is None else "",
            }
            grupos[(banco, tx.strip())].append(movimento)
    excecoes, revisao, validos, futuros = [], set(), {}, []

    def rejeitar(m, motivo):
        excecoes.append({
            "arquivo": m["arquivo"], "linha": m["linha"],
            "transacao": m["transacao"], "titulo": m["titulo"], "motivo": motivo,
        })
        if m["titulo"] in ativos:
            revisao.add(m["titulo"])

    corte = date(2026, 11, 30)
    for chave, ocorrencias in grupos.items():
        assinaturas = {
            tuple((k, v) for k, v in m.items() if k not in ("arquivo", "linha"))
            for m in ocorrencias
        }
        if len(assinaturas) > 1:
            for m in ocorrencias:
                rejeitar(m, "chave_conflitante")
            continue
        m = ocorrencias[0]
        for extra in ocorrencias[1:]:
            # Duplicata idêntica é rastreada, mas não deixa saldo provisório.
            excecoes.append({
                "arquivo": extra["arquivo"], "linha": extra["linha"],
                "transacao": extra["transacao"], "titulo": extra["titulo"], "motivo": "duplicata_identica",
            })
        if m["data"] is None or m["valor"] is None:
            rejeitar(m, "data_invalida" if m["data"] is None else "valor_invalido")
        elif m["data"] > corte:
            futuros.append(m)
        else:
            validos[chave] = m
    creditos, nao_associados, estornos_por_ref = {}, [], defaultdict(list)
    for chave, m in validos.items():
        if m["tipo"] != "credito":
            continue
        if m["titulo"] not in ativos:
            nao_associados.append(m)
            rejeitar(m, "titulo_cancelado" if m["titulo"] in titulos else "titulo_inexistente")
        else:
            creditos[chave] = m
    for m in validos.values():
        if m["tipo"] != "estorno":
            continue
        ref = (m["banco"], m["referencia"])
        credito = creditos.get(ref)
        if not credito or credito["titulo"] != m["titulo"] or credito["data"] > m["data"]:
            rejeitar(m, "estorno_sem_referencia_elegivel")
        else:
            estornos_por_ref[ref].append(m)
    estornos = []
    for ref, eventos in estornos_por_ref.items():
        if sum(m["valor"] for m in eventos) > creditos[ref]["valor"]:
            for m in eventos:
                rejeitar(m, "estorno_excessivo")
        else:
            estornos.extend(eventos)
    recebido = defaultdict(int)
    for m in creditos.values():
        recebido[m["titulo"]] += m["valor"]
    for m in estornos:
        recebido[m["titulo"]] -= m["valor"]
    conciliacao = {}
    for titulo, t in ativos.items():
        devido = centavos(t["valor_devido"], True)
        saldo = devido - recebido[titulo]
        conciliacao[titulo] = {
            "devido": dinheiro(devido), "recebido_liquido": dinheiro(recebido[titulo]),
            "saldo": dinheiro(saldo),
            "situacao": "quitado" if saldo == 0 else ("em_aberto" if saldo > 0 else "pago_a_maior"),
            "revisao": "sim" if titulo in revisao else "nao",
        }
    devido_total = sum(centavos(t["valor_devido"], True) for t in ativos.values())
    recebido_total = sum(recebido.values())
    saldos = [D(t["saldo"]) for t in conciliacao.values()]
    aberto = sum((x for x in saldos if x > 0), D(0))
    a_maior = -sum((x for x in saldos if x < 0), D(0))
    assert devido_total - recebido_total == int((aberto - a_maior) * 100)
    assert recebido["00010"] == 10000
    assert conciliacao["00006"]["recebido_liquido"] == "0.00"
    assert conciliacao["00007"]["recebido_liquido"] == "334.07"
    assert conciliacao["00001"]["recebido_liquido"] == "137.01"
    return {
        "titulos": len(titulos), "ativos": len(ativos),
        "linhas_movimentos": sum(len(x) for x in grupos.values()),
        "devido": dinheiro(devido_total), "recebido_liquido": dinheiro(recebido_total),
        "saldo_liquido": dinheiro(devido_total - recebido_total),
        "em_aberto_bruto": format(aberto, ".2f"), "pago_a_maior_bruto": format(a_maior, ".2f"),
        "recebimentos_nao_associados": dinheiro(sum(x["valor"] for x in nao_associados)),
        "apos_corte": {
            tipo: {"quantidade": sum(m["tipo"] == tipo for m in futuros),
                   "valor_nominal": dinheiro(sum(m["valor"] for m in futuros if m["tipo"] == tipo))}
            for tipo in ("credito", "estorno")
        },
        "situacoes": dict(Counter(t["situacao"] for t in conciliacao.values())),
        "titulos_em_revisao": len(revisao),
        "motivos_excecao": dict(Counter(x["motivo"] for x in excecoes)),
        "conciliacao": conciliacao, "excecoes": excecoes,
    }


def conferir_suporte():
    chamados = ler_jsonl("chamados.jsonl")
    reteste = ler_jsonl("lote_reteste.jsonl")
    atualizacoes = ler_csv("05_atendimento", "atualizacoes.csv")
    ids = {x["ticket_id"] for x in chamados}
    assert len(chamados) == len(ids) == 36 and len(reteste) == 8
    assert all(x["ticket_id"] in ids for x in atualizacoes)
    assert all(not x["relacionado_a"] or x["relacionado_a"] in ids for x in chamados)
    assert all(
        not x["primeira_resposta_em"]
        or datetime.fromisoformat(x["aberto_em"]) <= datetime.fromisoformat(x["primeira_resposta_em"])
        <= datetime.fromisoformat("2026-12-04T11:00:00-03:00")
        for x in chamados
    )
    # Rótulos revisados manualmente a partir de SUP-3 e das atualizações.
    categorias = ["acesso", "financeiro", "orientacao", "relatorio", "acesso", "sugestao",
                  "financeiro", "acesso", "acesso", "relatorio", "acesso", "financeiro"]
    prioridades = ["critica", "alta", "normal", "alta", "normal", "baixa",
                   "normal", "normal", "critica", "normal", "normal", "alta"]
    sobrepor = {
        "S005": ("acesso", "critica"), "S007": ("financeiro", "alta"),
        "S013": ("acesso", "normal"), "S016": ("orientacao", "normal"),
        "S019": ("financeiro", "normal"), "S033": ("acesso", "normal"),
    }
    rotulos_reteste = [
        ("acesso", "critica"), ("acesso", "normal"), ("financeiro", "alta"),
        ("orientacao", "normal"), ("sugestao", "baixa"), ("relatorio", "alta"),
        ("financeiro", "normal"), ("acesso", "critica"),
    ]
    minutos = {"critica": 60, "alta": 240, "normal": 1440, "baixa": 4320}
    referencia = datetime.fromisoformat("2026-12-04T11:00:00-03:00")
    resultados = {}
    for i, t in enumerate(chamados + reteste):
        if i < 36:
            categoria, prioridade = sobrepor.get(t["ticket_id"], (categorias[i % 12], prioridades[i % 12]))
        else:
            categoria, prioridade = rotulos_reteste[i - 36]
        limite = datetime.fromisoformat(t["aberto_em"]) + timedelta(minutes=minutos[prioridade])
        if t["primeira_resposta_em"]:
            status = "no_prazo" if datetime.fromisoformat(t["primeira_resposta_em"]) <= limite else "respondido_fora_do_prazo"
        else:
            status = "pendente" if referencia <= limite else "vencido"
        equipe = (
            "plataforma" if prioridade == "critica" else "produto" if categoria == "sugestao"
            else "faturamento" if categoria == "financeiro"
            else "dados" if categoria == "relatorio" and prioridade == "alta" else "suporte"
        )
        resultados[t["ticket_id"]] = {
            "categoria": categoria, "prioridade": prioridade, "equipe": equipe,
            "prazo_primeira_resposta": limite.isoformat(), "situacao_prazo": status,
        }
    assert resultados["S002"]["situacao_prazo"] == "respondido_fora_do_prazo"
    assert resultados["S012"]["situacao_prazo"] == "no_prazo"
    return {
        "chamados": 36, "atualizacoes": len(atualizacoes), "reteste": 8,
        "fila_e_reteste": resultados,
    }


def avaliar_checkout(caminho, esperado):
    spec = importlib.util.spec_from_file_location("checkout_avaliado", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    pedidos = json.loads(
        (PACOTES / "01_checkout" / "dados" / "pedidos.json").read_text(encoding="utf-8")
    )
    falhas = []
    for p in pedidos:
        referencia = esperado[p["pedido_id"]]
        original = json.dumps(p, sort_keys=True)
        try:
            obtido = modulo.calcular_total(p["itens"], p["desconto_percentual"])
        except ValueError as exc:
            if referencia.get("erro") != "ValueError" or referencia.get("campo", "") not in str(exc):
                falhas.append(f"{p['pedido_id']}: ValueError inesperado ou mensagem sem identificar o campo")
        except Exception as exc:
            falhas.append(f"{p['pedido_id']}: excecao fora do contrato: {type(exc).__name__}")
        else:
            if "erro" in referencia or type(obtido) is not float or obtido != float(referencia["total"]):
                falhas.append(f"{p['pedido_id']}: resultado {obtido!r}; esperado {referencia}")
        if json.dumps(p, sort_keys=True) != original:
            falhas.append(f"{p['pedido_id']}: entrada modificada")
    return falhas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atualizar-gabarito", action="store_true")
    parser.add_argument("--avaliar-checkout", type=Path)
    args = parser.parse_args()
    resultado = {
        "checkout": conferir_checkout(), "requisitos": conferir_negocios(),
        "indicadores": conferir_bi(), "conciliacao": conferir_financeiro(),
        "atendimento": conferir_suporte(),
    }
    if args.atualizar_gabarito:
        GABARITO.write_text(
            json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Gabarito atualizado explicitamente: {GABARITO}")
    else:
        esperado = json.loads(GABARITO.read_text(encoding="utf-8"))
        assert resultado == esperado, "Resultado diverge do gabarito reservado. Investigue antes de atualizar."
        print("OK: cinco pacotes conferidos contra o gabarito reservado.")
    if args.avaliar_checkout:
        falhas = avaliar_checkout(args.avaliar_checkout, resultado["checkout"]["resultados"])
        for falha in falhas:
            print(falha)
        casos_com_falha = {falha.split(":", 1)[0] for falha in falhas}
        print(f"Checkout: {36 - len(casos_com_falha)} de 36 casos sem divergencia.")
        if falhas:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
