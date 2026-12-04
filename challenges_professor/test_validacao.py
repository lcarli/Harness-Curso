import csv
import importlib.util
import sqlite3
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import validar_pacotes as validar


class TestPacotes(unittest.TestCase):
    def test_bi_por_sql_independente(self):
        con = sqlite3.connect(":memory:")
        self.addCleanup(con.close)
        con.executescript("""
            CREATE TABLE pedidos (pedido TEXT, versao INTEGER, data TEXT, status TEXT, canal TEXT);
            CREATE TABLE itens (item TEXT, pedido TEXT, produto TEXT, qtd INTEGER, preco INTEGER, desconto INTEGER);
            CREATE TABLE produtos (produto TEXT PRIMARY KEY);
            CREATE TABLE devolucoes (evento TEXT, item TEXT, data TEXT, status TEXT, qtd INTEGER, valor INTEGER);
        """)
        base = validar.PACOTES / "03_indicadores" / "dados"

        def ler(nome):
            with (base / nome).open(encoding="utf-8", newline="") as arquivo:
                return list(csv.DictReader(arquivo))

        def cents(texto):
            return round(float(texto) * 100)

        con.executemany("INSERT INTO pedidos VALUES (?,?,?,?,?)", [
            (x["pedido_id"], int(x["versao"]), x["data_pedido"], x["status"], x["canal_id"])
            for x in ler("pedidos.csv")
        ])
        con.executemany("INSERT INTO itens VALUES (?,?,?,?,?,?)", [
            (x["item_id"], x["pedido_id"], x["produto_id"], int(x["quantidade"]),
             cents(x["preco_unitario"]), cents(x["desconto_item"]))
            for x in ler("itens.csv")
        ])
        con.executemany("INSERT INTO produtos VALUES (?)", [
            (x["produto_id"],) for x in ler("produtos.csv")
        ])
        con.executemany("INSERT INTO devolucoes VALUES (?,?,?,?,?,?)", [
            (x["devolucao_id"], x["item_id"], x["data_efetivacao"], x["status"],
             int(x["quantidade"]), cents(x["valor_reembolsado"]))
            for x in ler("devolucoes.csv")
        ])
        con.executescript("""
            CREATE VIEW selecionados AS
            SELECT p.pedido, p.data, p.status, p.canal
            FROM pedidos p
            JOIN (SELECT pedido, MAX(versao) AS versao FROM pedidos GROUP BY pedido) m
              ON p.pedido=m.pedido AND p.versao=m.versao
            GROUP BY p.pedido
            HAVING COUNT(DISTINCT p.data || '|' || p.status || '|' || p.canal)=1;

            CREATE VIEW elegiveis AS
            SELECT DISTINCT i.*, p.data, p.canal
            FROM itens i
            JOIN selecionados p ON i.pedido=p.pedido
            JOIN produtos pr ON i.produto=pr.produto
            WHERE p.status='concluido';

            CREATE VIEW candidatas AS
            SELECT DISTINCT d.* FROM devolucoes d
            JOIN elegiveis i ON d.item=i.item
            WHERE d.status='aprovada';

            CREATE VIEW efetivas AS
            SELECT d.* FROM candidatas d
            WHERE d.item IN (
                SELECT c.item FROM candidatas c
                JOIN elegiveis i ON c.item=i.item
                GROUP BY c.item HAVING SUM(c.qtd)<=MAX(i.qtd)
            );
        """)
        meses = con.execute("""
            WITH vendas AS (
                SELECT substr(data,1,7) mes, SUM(qtd*preco-desconto) receita,
                       COUNT(DISTINCT pedido) pedidos
                FROM elegiveis GROUP BY substr(data,1,7)
            ), reembolsos AS (
                SELECT substr(data,1,7) mes, SUM(valor) valor
                FROM efetivas GROUP BY substr(data,1,7)
            )
            SELECT v.mes, v.receita, COALESCE(r.valor,0), v.pedidos
            FROM vendas v LEFT JOIN reembolsos r ON v.mes=r.mes
            ORDER BY v.mes
        """).fetchall()
        self.assertEqual(meses, [
            ("2026-10", 5146025, 0, 206),
            ("2026-11", 6248710, 84840, 255),
        ])
        self.assertEqual(con.execute("""
            SELECT SUM(qtd*preco-desconto) FROM elegiveis WHERE pedido='V00001'
        """).fetchone()[0], 12700)
        self.assertEqual(con.execute("""
            SELECT COUNT(*) FROM efetivas d
            JOIN elegiveis i ON d.item=i.item
            WHERE substr(i.data,1,7)='2026-10' AND substr(d.data,1,7)='2026-11'
        """).fetchone()[0], 15)

    def test_financeiro_chaves_e_saldos(self):
        resultado = validar.conferir_financeiro()
        self.assertEqual(resultado["devido"], "149589.90")
        self.assertEqual(resultado["recebido_liquido"], "79048.08")
        self.assertEqual(resultado["em_aberto_bruto"], "71241.82")
        self.assertEqual(resultado["pago_a_maior_bruto"], "700.00")
        self.assertEqual(resultado["conciliacao"]["00010"]["recebido_liquido"], "100.00")
        self.assertEqual(resultado["conciliacao"]["00006"]["revisao"], "sim")
        self.assertEqual(resultado["conciliacao"]["00004"]["revisao"], "nao")

    def test_historico_e_prazos_do_atendimento(self):
        chamados = validar.ler_jsonl("chamados.jsonl")
        self.assertEqual(len({x["mensagem"] for x in chamados}), 36)
        fila = validar.conferir_suporte()["fila_e_reteste"]
        self.assertEqual(fila["S002"]["prazo_primeira_resposta"], "2026-12-04T08:00:00-03:00")
        self.assertEqual(fila["S019"]["prioridade"], "normal")
        self.assertEqual(fila["S033"]["equipe"], "suporte")
        self.assertEqual(fila["R007"]["prioridade"], "normal")

    def test_auditoria_rejeita_fallback_zero(self):
        esperado = validar.conferir_checkout()["resultados"]
        spec = SimpleNamespace(loader=SimpleNamespace(exec_module=lambda modulo: None))
        modulo = SimpleNamespace(calcular_total=lambda itens, desconto: 0.0)
        with patch.object(importlib.util, "spec_from_file_location", return_value=spec):
            with patch.object(importlib.util, "module_from_spec", return_value=modulo):
                falhas = validar.avaliar_checkout(Path("checkout_falso.py"), esperado)
        self.assertEqual(len(falhas), 36)

    def test_auditoria_aceita_contrato_e_detecta_mutacao(self):
        esperado = validar.conferir_checkout()["resultados"]
        spec = SimpleNamespace(loader=SimpleNamespace(exec_module=lambda modulo: None))

        def correto(itens, desconto):
            return float(validar.total_referencia(itens, desconto))

        modulo = SimpleNamespace(calcular_total=correto)
        with patch.object(importlib.util, "spec_from_file_location", return_value=spec):
            with patch.object(importlib.util, "module_from_spec", return_value=modulo):
                self.assertEqual(validar.avaliar_checkout(Path("checkout_falso.py"), esperado), [])

                def altera_entrada(itens, desconto):
                    total = correto(itens, desconto)
                    itens[0]["campo_injetado"] = True
                    return total

                modulo.calcular_total = altera_entrada
                falhas = validar.avaliar_checkout(Path("checkout_falso.py"), esperado)
        self.assertTrue(falhas)
        self.assertTrue(all("entrada modificada" in x for x in falhas))


if __name__ == "__main__":
    unittest.main()
