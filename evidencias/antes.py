"""Representação isolada da montagem anterior. Não há conexão nem execução SQL."""


def montar_texto(nome: str) -> str:
    return "SELECT sal, resumo FROM usuarios WHERE nome = '" + nome + "'"


if __name__ == "__main__":
    print(montar_texto("D'Ávila"))
