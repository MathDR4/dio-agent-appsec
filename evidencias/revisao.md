# Revisão do login · Separação entre instrução e valor

[Projeto](../README.md) · [Versão didática anterior](antes.py) · [Código corrigido](../app.py) · [Testes](../tests/test_app.py)

## Um nome realista como ponto de partida

O nome fictício **D'Ávila** inclui um apóstrofo. Um programa de cadastro precisa aceitar esse nome sem confundir a pontuação com a sintaxe do banco. A primeira versão, isolada em `antes.py`, apenas monta uma string. Ela não recebe dados externos nem envia consultas ao SQLite.

| Revisão | Como o nome chega à operação | O que foi verificado |
| --- | --- | --- |
| Antes | Concatenado ao texto da consulta | O texto muda ao trocar Lia por D'Ávila. A pontuação do nome passa a fazer parte da instrução. |
| Depois | Segundo argumento de `execute`, em uma tupla de um elemento | Para quatro nomes, uma conexão de teste observou a mesma instrução e valores separados. A consulta corrigida também foi executada em SQLite em memória. |

Se uma aplicação interpretar texto não confiável como parte do SQL, o significado da consulta pode mudar. Isso pode levar à leitura ou à alteração indevida de dados conforme a operação e os privilégios disponíveis. O exercício examina a causa e verifica a correção com entradas legítimas.

```python
CONSULTA = "SELECT sal, resumo FROM usuarios WHERE nome = ?"
registro = banco.execute(CONSULTA, (nome,)).fetchone()
```

O marcador `?` indica onde o adaptador associa o valor. A vírgula em `(nome,)` forma uma tupla de um único item. O código compara o resumo da senha fora da consulta. A derivação de senha e a parametrização atendem a problemas distintos.

## Ficha do caso

| Campo | Avaliação |
| --- | --- |
| Contexto | Código próprio, banco temporário em memória, sem servidor ou rede, com uma conta inventada. |
| Evidência | No exemplo anterior há concatenação de texto. O teste mostra a quebra da separação entre instrução e valor. Não houve exploração nem incidente observado. |
| Impacto | **Baixo no laboratório.** O sigilo e a integridade dizem respeito a uma conta fictícia. A perda de disponibilidade se limita à execução local. |
| Probabilidade | **Baixa no laboratório.** Não há acesso externo. O trecho anterior não executa a string. A classificação se refere ao risco de dano, não à presença da fraqueza no padrão. |
| Severidade | **Baixa neste cenário**, conforme a matriz local. Antes de avaliar uma aplicação pública, seria preciso conhecer seus dados, privilégios e controles. |
| Correção | Passar o nome como parâmetro. Manter o texto SQL fixo e separar a validação da senha. |
| Validação | O login de D'Ávila foi aceito com o segredo correto. Senha incorreta, conta ausente e nome vazio foram recusados. Os testes confirmaram a instrução fixa e que a consulta não alterou o cadastro. |
| Risco residual | O caminho testado separa instrução e dados. A análise não cobre uma aplicação web, autorização, sessões, limites de tentativa ou proteção contra diferenças de tempo. |

## Classificação e conclusão

**[CWE-89](https://cwe.mitre.org/data/definitions/89.html)** descreve a fraqueza de SQL Injection. **[MITRE ATT&CK T1190](https://attack.mitre.org/techniques/T1190/)** é uma técnica de acesso inicial por exploração de aplicação exposta. Essa referência só cabe como hipótese em outro contexto. Não há aplicação pública nem evidência de acesso inicial neste laboratório.

Na segunda revisão, o nome passou a ser um dado separado na chamada ao banco. Essa evidência sustenta a mitigação de SQL Injection no ponto revisado. Os testes não certificam a segurança geral de uma aplicação.

**Pergunta para o estudante** — Se o nome legítimo passa a funcionar, qual teste adicional permite verificar se a instrução SQL realmente permaneceu fixa?
