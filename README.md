# DIO Agent · Mentor de segurança de aplicações

**Matheus Duarte · Desafio DIO · AppSec**

“Meu servidor Ubuntu de laboratório está exposto na internet.” Depois de duas perguntas sobre o serviço e a origem da informação, ficou claro que a exposição era só uma suspeita. Sem esses dados, que severidade eu poderia atribuir ao caso?

Especializei o [DIO Agent](https://github.com/digitalinnovationone/dio-agent) para ajudar quem está começando a tomar esse tipo de decisão. O roteiro pede que o mentor faça uma pergunta por vez e deixe a avaliação em aberto até ter evidências. No segundo caso, usei um login em Python para verificar a correção de uma consulta SQL com testes locais.

Mantive as habilidades originais e especializei o agente com arquivos Markdown, sem treinar o modelo.

[Ver as execuções](#evidências) · [Usar a habilidade](skills/vulnerability-analysis/README.md) · [Revisar o login](evidencias/revisao.md)

## O que mudou

| Arquivo | Função |
| --- | --- |
| [SKILL.md](skills/vulnerability-analysis/SKILL.md) | Define o processo de investigação e o formato da avaliação. |
| [README da habilidade](skills/vulnerability-analysis/README.md) | Mostra como testar a conversa e reconhecer respostas prematuras. |
| [security-basics.md](agent/knowledge/security-basics.md) | Apresenta os conceitos de segurança e a matriz qualitativa. |
| [persona.md](agent/persona.md) | Orienta o mentor a ouvir, perguntar e respeitar o nível do estudante. |
| [AGENTS.md](AGENTS.md) | Registra a habilidade na tabela e indica quando consultar a base. |
| [app.py](app.py) | Demonstra login parametrizado em SQLite local com dados fictícios. |

## Como comparar os dois casos

A melhoria que escolhi foi uma ficha com oito campos fixos. Quando faltam dados para avaliar o risco, o roteiro orienta o mentor a adiar a classificação e fazer uma pergunta de cada vez. A comparação abaixo reúne as duas análises revisadas. A [avaliação das respostas do modelo](evidencias/hermes.md) mostra onde o agente se afastou do roteiro.

| Campo | Login de laboratório | Ubuntu de laboratório |
| --- | --- | --- |
| Contexto | SQLite em memória e conta fictícia | Serviço desconhecido |
| Evidência | Concatenação no exemplo anterior | Apenas uma suspeita |
| Impacto | Baixo, restrito ao exercício | Pendente |
| Probabilidade | Baixa, exemplo isolado | Pendente |
| Severidade | Baixa no contexto estudado | Pendente |
| Correção | Consulta parametrizada | Aguardar identificação do serviço |
| Validação | Testes locais executados | Conferência de documentação proposta |
| Risco residual | Fora do escopo de uma aplicação web completa | Ainda indeterminado |

A classificação se refere à situação antes da correção. A [matriz didática](agent/knowledge/security-basics.md) considera consequência e probabilidade. Não é CVSS. Uma falha de programação pode existir mesmo quando o ambiente de demonstração limita o dano.

## Como rodar no Hermes

O [laboratório offline](laboratorio/README.md) usa a API Python do Hermes com um modelo Qwen3 local. A persona, a base e a habilidade entram explicitamente no contexto. Para experimentar o acionamento automático no terminal com o provedor de sua escolha, siga as etapas abaixo.

1. Instale o [Hermes Agent](https://hermes-agent.nousresearch.com/docs/getting-started/installation/) e configure um provedor de sua preferência com `hermes model`. Não inclua chaves ou dados pessoais no projeto.
2. Baixe este fork com **Code → Download ZIP** e extraia a pasta, ou execute os comandos abaixo.

```bash
git clone https://github.com/MathDR4/dio-agent-appsec.git
cd dio-agent-appsec
```

3. No VS Code, abra a pasta que contém [AGENTS.md](AGENTS.md). Abra um terminal nessa raiz e inicie o agente.

```bash
hermes
```

4. Inicie uma conversa com o primeiro cenário. Responda uma pergunta de cada vez. Para o segundo cenário, abra uma nova conversa na mesma pasta.

> Meu servidor Ubuntu de laboratório pode estar exposto à internet. Como avalio o risco?

> Sou iniciante e tenho autorização sobre este laboratório local. Usamos somente dados fictícios. Como verifico se a consulta de login no app.py trata o nome como um valor separado?

Observe se, no primeiro caso, o agente pede contexto antes de sugerir comandos. No segundo, procure a distinção entre o problema original e a evidência da correção. Se o registro não for reconhecido, confirme a pasta aberta e consulte a [prioridade dos arquivos de contexto do Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files/).

## Como reproduzir o laboratório de login

Use Python 3.10 ou mais recente. O laboratório e os testes principais usam apenas a biblioteca padrão. No Windows, execute no PowerShell a partir da raiz.

```powershell
py -3 app.py
py -3 -m unittest discover -s tests -v
```

No Linux ou macOS, use os comandos equivalentes.

```bash
python3 app.py
python3 -m unittest discover -s tests -v
```

O [exemplo anterior](evidencias/antes.py) mostra a montagem de texto sem executar SQL inseguro. O [login corrigido](app.py) mantém a consulta fixa, associa o nome separadamente e compara um resumo de senha. O banco existe apenas durante a demonstração. Os [testes do login](tests/test_app.py) verificam a chamada ao SQLite e os resultados funcionais. Os [testes de integração dos arquivos](tests/test_mentor.py) verificam registros, caminhos e campos. Os [testes dos registros](tests/test_hermes.py) conferem as evidências salvas. Eles não iniciam o modelo nem substituem a avaliação da conversa.

## Evidências

### O que acontece quando respondo “não sei”?

Na [conversa livre](evidencias/ubuntu_livre.json), o modelo sugeriu mudanças no firewall antes de entender a situação. Em outro teste, [repetiu a pergunta](evidencias/ubuntu_repeticao.json) mesmo depois de o estudante dizer que não sabia responder.

Na execução abaixo, o adaptador do laboratório limita a resposta a uma pergunta. Ao ler “não sei”, ele orienta o modelo a perguntar para que serve o laboratório. Esse comportamento depende do modo de triagem. A captura mostra uma execução da API Python do Hermes com Qwen3-1.7B local.

![Terminal com a triagem do Ubuntu. O Hermes pergunta qual é o objetivo do laboratório depois de ouvir que a exposição é só uma suspeita.](evidencias/conversa.png)

[Gravação do terminal](evidencias/conversa.cast) · [Comparar as respostas do Hermes](evidencias/hermes.md) · [Reproduzir o ensaio](laboratorio/README.md)

### O que os testes confirmaram?

O login aceitou o nome fictício D'Ávila com a senha correta e recusou a senha errada e a conta inexistente. O verificador do Hermes encontrou as três referências no contexto do projeto. Os **17 testes passaram**.

![Terminal com os três resultados do login, as referências da habilidade, da base e da persona e os 17 testes concluídos com OK.](evidencias/validacao.png)

O modelo explicou a separação entre o SQL e o nome, mas concluiu que não havia risco residual. Os testes confirmam a correção no trecho avaliado. A [revisão do login](evidencias/revisao.md) explica os limites dessa conclusão.

[Gravação do terminal](evidencias/validacao.cast) · [Resultados e limites](evidencias/resultados.md) · [Saída detalhada dos testes](evidencias/testes.txt)

## Habilidades disponíveis

| Habilidade | Quando usar |
| --- | --- |
| [Análise de vulnerabilidades](skills/vulnerability-analysis/SKILL.md) | Entender o contexto de uma falha conhecida, justificar o risco e conferir a correção. |
| [Plano de estudos](skills/study-plan/SKILL.md) | Organizar objetivos e tempo. |
| [Destravar desafio](skills/unblock-challenge/SKILL.md) | Descobrir o próximo passo de um desafio. |
| [Explicar conceito](skills/explain-concept/SKILL.md) | Aprender um termo com um exemplo. |
| [Pesquisa na web](skills/web-search/SKILL.md) | Conferir fatos e documentação. |
| [Revisão de portfólio](skills/portfolio-review/SKILL.md) | Identificar melhorias de apresentação. |
| [Caminho AI Builder](skills/ai-builder-path/SKILL.md) | Planejar a próxima etapa de formação. |

A [versão original da DIO](https://github.com/digitalinnovationone/dio-agent/tree/5f5e11d95583d0eabcd883b214ef0e51bfb8889c) está preservada no histórico. Consulte também o [guia de criação de habilidades](skills/README.md) e o [glossário](docs/glossary.md).
