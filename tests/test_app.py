"""Compara a composição do SQL e testa o login apenas no SQLite em memória."""

import sqlite3
import unittest
from unittest.mock import Mock

import app
from evidencias.antes import montar_texto


class ContratoSQL(unittest.TestCase):
    def test_antes_o_nome_mudava_a_instrucao(self):
        self.assertNotEqual(montar_texto("Lia"), montar_texto("D'Ávila"))
        self.assertIn("D'Ávila", montar_texto("D'Ávila"))

    def test_depois_o_nome_viaja_separado(self):
        banco = Mock()
        banco.execute.return_value.fetchone.return_value = None
        for nome in ("Lia", "D'Ávila", "João Pedro", ""):
            with self.subTest(nome=nome):
                banco.reset_mock()
                app.autenticar(banco, nome, "dado-ficticio")
                banco.execute.assert_called_once_with(
                    "SELECT sal, resumo FROM usuarios WHERE nome = ?", (nome,)
                )


class LoginLocal(unittest.TestCase):
    def setUp(self):
        self.banco = sqlite3.connect(":memory:")
        self.addCleanup(self.banco.close)
        self.nome = "D'Ávila"
        self.senha = "dado-ficticio-de-teste"
        app.preparar(self.banco, self.nome, self.senha)

    def test_nome_legitimo_com_apostrofo(self):
        self.assertTrue(app.autenticar(self.banco, self.nome, self.senha))

    def test_senha_errada(self):
        self.assertFalse(app.autenticar(self.banco, self.nome, "outra"))

    def test_conta_desconhecida(self):
        self.assertFalse(app.autenticar(self.banco, "Lia", self.senha))

    def test_nome_vazio(self):
        self.assertFalse(app.autenticar(self.banco, "", self.senha))

    def test_leitura_nao_altera_o_cadastro(self):
        mudancas = self.banco.total_changes
        app.autenticar(self.banco, self.nome, self.senha)
        self.assertEqual(self.banco.total_changes, mudancas)

    def test_cadastro_guarda_sal_e_resumo(self):
        sal, resumo = self.banco.execute("SELECT sal, resumo FROM usuarios").fetchone()
        self.assertEqual(len(sal), 16)
        self.assertEqual(len(resumo), 32)
        self.assertNotEqual(resumo, self.senha.encode())
