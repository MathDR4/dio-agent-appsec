"""Login didático local. Não expõe um serviço nem aceita credenciais reais."""

import hashlib
import hmac
import secrets
import sqlite3
from contextlib import closing

CONSULTA = "SELECT sal, resumo FROM usuarios WHERE nome = ?"
ITERACOES = 600_000


def derivar(senha: str, sal: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), sal, ITERACOES)


def preparar(banco: sqlite3.Connection, nome: str, senha: str) -> None:
    banco.execute(
        "CREATE TABLE usuarios (nome TEXT PRIMARY KEY, sal BLOB NOT NULL, resumo BLOB NOT NULL)"
    )
    sal = secrets.token_bytes(16)
    banco.execute(
        "INSERT INTO usuarios (nome, sal, resumo) VALUES (?, ?, ?)",
        (nome, sal, derivar(senha, sal)),
    )


def autenticar(banco: sqlite3.Connection, nome: str, senha: str) -> bool:
    registro = banco.execute(CONSULTA, (nome,)).fetchone()
    if registro is None:
        return False
    sal, esperado = registro
    return hmac.compare_digest(derivar(senha, sal), esperado)


def demonstrar() -> None:
    with closing(sqlite3.connect(":memory:")) as banco:
        segredo = secrets.token_urlsafe(24)
        preparar(banco, "D'Ávila", segredo)
        casos = [
            ("Nome com apóstrofo", "D'Ávila", segredo, True),
            ("Senha incorreta", "D'Ávila", segredo + "x", False),
            ("Conta ausente", "Lia", segredo, False),
        ]
        for caso, nome, senha, previsto in casos:
            resultado = autenticar(banco, nome, senha)
            if resultado != previsto:
                raise RuntimeError(f"Resultado inesperado em {caso}")
            print(f"{caso} · {'aceito' if resultado else 'recusado'}")


if __name__ == "__main__":
    demonstrar()
