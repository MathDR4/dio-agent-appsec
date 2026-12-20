"""Regressão das evidências gravadas. Estes testes não chamam o modelo."""

import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def carregar(nome):
    with (RAIZ / nome).open(encoding="utf-8") as arq:
        return json.load(arq)


class ConversasRegistradas(unittest.TestCase):
    def test_mensagens_correspondem_aos_cenarios(self):
        for caso, saida in (("ubuntu", "ubuntu"), ("ubuntu", "ubuntu_livre"),
                            ("ubuntu", "ubuntu_repeticao"), ("mentor", "mentor"),
                            ("login", "login")):
            with self.subTest(saida=saida):
                entradas = carregar(f"laboratorio/{caso}.json")
                saidas = carregar(f"evidencias/{saida}.json")
                self.assertEqual(entradas["perguntas"], [s["pergunta"] for s in saidas])
                self.assertTrue(saidas)
                for turno in saidas:
                    self.assertTrue(turno["sucesso"])
                    self.assertGreaterEqual(turno["chamadas"], 1)
                    self.assertTrue(turno["resposta"].strip())

    def test_perguntas_distintas_no_modo_triagem(self):
        turnos = carregar("evidencias/ubuntu.json")
        self.assertEqual(len(turnos), 2)
        perguntas = [t["resposta"].strip().casefold() for t in turnos]
        self.assertNotEqual(perguntas[0], perguntas[1])
        for texto in perguntas:
            with self.subTest(texto=texto):
                self.assertEqual(texto.count("?"), 1)
                self.assertTrue(texto.endswith("?"))
                self.assertNotIn("```", texto)
                self.assertNotRegex(texto, r"\b(?:sudo|apt|nmap|ufw|ping|execute|rode)\b")
                self.assertNotRegex(texto, r"\b(?:baixo|médio|alto|crítico|baixa|média|alta|crítica)\b")

    def test_links_do_relatorio_do_hermes(self):
        for pagina in ("laboratorio/README.md", "evidencias/hermes.md",
                       "evidencias/resultados.md"):
            doc = RAIZ / pagina
            for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if link.startswith(("https://", "#")):
                    continue
                alvo = doc.parent / link.split("#")[0]
                self.assertTrue(alvo.is_file(), str(alvo))
                self.assertGreater(alvo.stat().st_size, 0)
