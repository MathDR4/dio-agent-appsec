"""Testes estruturais. Não inferem a qualidade de uma resposta do modelo."""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ROTEIRO = "skills/vulnerability-analysis/SKILL.md"
BASE = "agent/knowledge/security-basics.md"


def ler(nome):
    return (RAIZ / nome).read_text(encoding="utf-8")


class Integracao(unittest.TestCase):
    def test_cabecalho_da_habilidade(self):
        _, meta, corpo = ler(ROTEIRO).split("---", 2)
        campos = dict(linha.split(": ", 1) for linha in meta.strip().splitlines())
        self.assertEqual(campos["name"], Path(ROTEIRO).parent.name)
        self.assertTrue(campos["description"].strip())
        self.assertTrue(corpo.strip())

    def test_duas_tabelas(self):
        for nome, secao in [("AGENTS.md", "## Skills"),
                            ("README.md", "## Habilidades disponíveis")]:
            tabela = ler(nome).split(secao + "\n", 1)[1].split("\n## ", 1)[0]
            linhas = [l for l in tabela.splitlines() if l.startswith("|") and ROTEIRO in l]
            self.assertEqual(len(linhas), 1, nome)

    def test_persona_e_base(self):
        self.assertIn(ROTEIRO, ler("agent/persona.md"))
        self.assertIn(BASE, ler("AGENTS.md"))
        self.assertIn(BASE, ler(ROTEIRO))
        self.assertIn("uma pergunta por vez", ler(ROTEIRO))

    def test_campos_do_parecer(self):
        exigidos = ["Contexto", "Evidência", "Impacto", "Probabilidade", "Severidade",
                    "Correção", "Validação", "Risco residual"]
        encontrados = re.findall(r"^\d+\. \*\*([^*]+)\*\*", ler(ROTEIRO), re.M)
        self.assertEqual(encontrados, exigidos)

    def test_todos_os_roteiros_registrados_existem(self):
        caminhos = re.findall(r"`(skills/[^\s`]+/SKILL.md)`", ler("AGENTS.md"))
        self.assertIn(ROTEIRO, caminhos)
        for caminho in caminhos:
            self.assertTrue(ler(caminho).strip(), caminho)

    def test_links_internos_do_projeto(self):
        for doc in ("README.md", "skills/vulnerability-analysis/README.md",
                    "evidencias/revisao.md", "evidencias/contexto.md"):
            for alvo in re.findall(r"\]\(([^)]+)\)", ler(doc)):
                if alvo.startswith(("https://", "http://", "#")):
                    continue
                arquivo = (RAIZ / doc).parent / alvo.split("#")[0]
                self.assertTrue(arquivo.is_file(), str(arquivo))
                self.assertGreater(arquivo.stat().st_size, 0)
