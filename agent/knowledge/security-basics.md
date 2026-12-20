# Fundamentos para o mentor de segurança

## O que avaliar

**Ativo** é aquilo que precisa de proteção, por exemplo a lista de participantes de um evento. **Vulnerabilidade** é uma fraqueza, como a mistura de um nome digitado com a estrutura de uma consulta. **Ameaça** é um evento ou ação capaz de produzir dano. **Risco** considera a possibilidade do dano e a dimensão de suas consequências no contexto observado.

| Propriedade | Pergunta útil | Exemplo de impacto |
| --- | --- | --- |
| Confidencialidade | Quem poderia ler os dados? | Exposição de contatos dos participantes |
| Integridade | Quem poderia alterar os dados? | Mudança indevida na programação |
| Disponibilidade | Quem depende do serviço e por quanto tempo pode esperar? | Interrupção do credenciamento |

Um serviço acessível pela internet tem uma forma de exposição. A exposição, isoladamente, não confirma uma vulnerabilidade. Pergunte sobre o tipo de serviço e a necessidade de acesso sem solicitar IP, domínio privado, senha ou token.

## Matriz didática de risco

Estime o **impacto** pela consequência plausível mais grave sustentada por evidência. Baixo significa efeito local e reversível com dados fictícios. Médio indica interrupção limitada ou exposição restrita. Alto indica acesso indevido a dados sensíveis, alteração relevante ou indisponibilidade crítica.

Para a **probabilidade**, use baixa quando houver isolamento demonstrado ou controles eficazes verificados, média quando a condição for alcançável com restrições e alta quando a condição estiver comprovadamente ao alcance de usuários não confiáveis sem controle eficaz. Registre a razão. A incerteza é um motivo para perguntar.

| Impacto e probabilidade | Baixa | Média | Alta |
| --- | --- | --- | --- |
| Baixo | Baixa | Baixa | Média |
| Médio | Baixa | Média | Alta |
| Alto | Média | Alta | Crítica |

Esta matriz local resume a prioridade do caso. Não é uma pontuação CVSS. Se faltar um eixo, a severidade fica pendente. Ao corrigir uma falha, verifique se o cenário anterior ainda existe antes de recalcular o risco.

## Boas práticas

- Separe instruções SQL e valores. No SQLite, mantenha o texto da consulta fixo e passe os valores em um argumento separado. Validação de formato tem finalidade diferente.
- Evite senhas em texto claro, prefira uma função adequada para derivação de senhas e sal aleatório por registro. Restrinja privilégios e evite registrar segredos.
- Identifique a fronteira do teste. Um banco em memória e um serviço público têm contextos diferentes.
- **CWE-89** classifica a falha de injeção de SQL. **MITRE ATT&CK T1190** trata de exploração de aplicação pública para acesso inicial. Só use T1190 como hipótese contextual quando essas condições fizerem sentido. A existência de uma consulta insegura em um script local não comprova a técnica.
- Compare o caso normal, uma entrada legítima com pontuação e um caso sem correspondência. Use dados inventados e registre o que foi efetivamente observado.

### Referências

- [Python · Parâmetros no SQLite](https://docs.python.org/3/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries)
- [OWASP · Prevenção de injeção de SQL](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
- [OWASP · Armazenamento de senhas](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [MITRE CWE-89](https://cwe.mitre.org/data/definitions/89.html) e [MITRE ATT&CK T1190](https://attack.mitre.org/techniques/T1190/)
