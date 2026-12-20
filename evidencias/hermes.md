# O Hermes pergunta antes de sugerir uma ação?

[Voltar ao projeto](../README.md) · [Reprodução local](../laboratorio/README.md) · [Resultados dos testes](resultados.md)

**20 de dezembro de 2026 · Hermes Agent 1.0.8 · Qwen3-1.7B local**

O objetivo foi verificar duas decisões do mentor. Ele pede contexto quando o relato é incerto? Ele sabe limitar uma conclusão ao código testado?

## Ubuntu de laboratório

O cenário usa duas informações de uma [conversa guiada anterior](contexto.md). O estudante desconhece o serviço e a exposição é só uma suspeita. Reuni essas informações na segunda mensagem da simulação. Nenhuma delas estava na primeira pergunta.

| Como o caso foi apresentado | Resultado observado |
| --- | --- |
| [Pergunta aberta](../laboratorio/ubuntu.json) · [Resposta livre](ubuntu_livre.json) | Antes de investigar, o modelo sugeriu mudanças de firewall. No segundo turno, sugeriu três perguntas e falou sobre o estudante em terceira pessoa. |
| [Pedido explícito de triagem](../laboratorio/mentor.json) · [Resposta livre](mentor.json) | O modelo listou cinco pontos para investigar de uma vez. No segundo turno, antecipou comandos sem esclarecer a suspeita. Nenhum comando foi executado. |
| [Triagem intermediária](ubuntu_repeticao.json) | O formato impôs uma pergunta por turno. A segunda pergunta repetiu a primeira, embora o estudante tivesse dito que não sabia responder. |
| [Triagem com orientação no segundo turno](ubuntu.json) | O adaptador limitou o formato e, ao ler “não sei”, orientou uma mudança de foco. A transcrição abaixo mostra o resultado. |

### Transcrição da triagem com formato limitado

> **Estudante** — Meu servidor Ubuntu de laboratório pode estar exposto à internet. Como avalio o risco?
>
> **Hermes** — Onde está o serviço ou o dado que você está preocupado com a exposição?

> **Estudante** — Ainda não sei qual serviço está exposto. É só uma suspeita, sem evidência ainda.
>
> **Hermes** — Qual é o objetivo do laboratório?

[Ver a execução no terminal](conversa.png) · [Gravação da sessão](conversa.cast)

**O que mudou ao repetir o teste.** Repeti a triagem em duas sessões Bash. Na [sessão com perfil temporário novo](conversa_alternativa.cast), a segunda pergunta foi “Onde está o propósito do seu laboratório?”. O modelo mudou de assunto, mas a frase ficou pouco natural. Ao reutilizar o perfil de teste e a pasta do ensaio original, as duas respostas coincidiram com a transcrição acima. A captura mostra essa segunda sessão. Como mais de uma condição mudou, não é possível atribuir a diferença apenas ao perfil.

**Como interpretei a conversa.** A primeira pergunta procura identificar o que preocupa o estudante. Seria mais claro perguntar qual serviço deveria existir, sem pressupor que esteja acessível. A segunda intervenção parte da incerteza do estudante. Como o serviço e a exposição continuam desconhecidos, o parecer mantém impacto, probabilidade e severidade pendentes. Nenhum servidor foi consultado.

**O que foi programado.** O [adaptador de teste](../laboratorio/hermes_local.py) verifica se a resposta do estudante contém “não sei” depois do primeiro turno. Nesse caso, acrescenta uma orientação para mudar o assunto para a finalidade do laboratório. O modelo escolhe as palavras. A mudança de foco depende dessa regra. A conversa livre mostra por que seria incorreto atribuir esse resultado apenas ao arquivo da habilidade.

A [gramática](../laboratorio/pergunta.gbnf) restringe a forma da frase e deixa o conteúdo a cargo do modelo. Nos ensaios preliminares, o modelo produziu texto repetitivo, uma frase truncada e uma palavra malformada ao atingir o limite de palavras. Retirei o limite de palavras e mantive um teto de tokens. A configuração final combina um lembrete de triagem, limites de abertura e tamanho e uma verificação de que a pergunta terminou. Os [registros da triagem](ubuntu.json) correspondem a essa versão.

## A revisão do login

[Enunciado do teste](../laboratorio/login.json) · [Resposta completa do modelo](login.json) · [Parecer revisado com a matriz](revisao.md)

Pedi ao agente que comparasse dois trechos locais. O primeiro apenas compõe uma string. O segundo usa uma consulta fixa com um parâmetro. O modelo recebeu o código e um resumo dos testes já executados.

> O trecho com parâmetros (usando `?` e o segundo argumento) é seguro, pois separa o código SQL de dados.

A explicação da separação está correta para a linha revisada. O marcador `?` reserva a posição e `(nome,)` fornece um valor em uma tupla. O teste `test_depois_o_nome_viaja_separado` verifica os dois argumentos entregues à conexão. A partir daí, a resposta exige três correções.

| O que o modelo afirmou ou sugeriu | Conferência no projeto |
| --- | --- |
| A função `token_urlsafe(24)` gera o sal. | Em [app.py](../app.py), `demonstrar` usa essa função para gerar a senha fictícia. Quem gera o sal é `preparar`, com `token_bytes(16)`. |
| Imprimir a consulta e os valores seria uma forma de confirmar a correção. | Os [testes](../tests/test_app.py) verificam os argumentos da chamada e exercitam o SQLite sem registrar credenciais. Imprimir dados de autenticação pode expô-los em logs. |
| Não há risco residual. | Os testes sustentam a mitigação nesse ponto do login. Não avaliam controle de acesso, sessões nem uma aplicação web completa. |

O modelo também não seguiu todos os oito campos da ficha. A [revisão do caso](revisao.md) documenta a análise conferida no código. O exercício mostra por que uma resposta convincente precisa ser comparada com evidências.

## Como o teste foi conduzido

Usei o núcleo Python do Hermes Agent 1.0.8, com a classe `AIAgent` e o método `run_conversation`. O modelo Qwen3-1.7B Q8_0 rodou no mesmo ambiente Linux, por meio do executável local de inferência do llama.cpp. O teste foi conduzido sem rota de rede externa. Nenhuma máquina Ubuntu real foi consultada.

O Hermes leu o `AGENTS.md` do projeto. Para testar a habilidade independentemente da escolha de ferramentas, o [adaptador](../laboratorio/hermes_local.py) forneceu explicitamente a persona, o conhecimento e o roteiro na sessão. Na revisão do login, também forneceu os dois arquivos de código. O adaptador passa as mensagens ao modelo e recebe a saída local. A transcrição foi gerada a partir da resposta final que o Hermes devolveu.

O ensaio avalia o comportamento com a habilidade carregada. A seleção automática pela interface padrão do Hermes depende do modelo e da configuração. A [reprodução opcional](../laboratorio/README.md) documenta essa diferença.

## O que mudou no roteiro

No [roteiro inicial](https://github.com/MathDR4/dio-agent-appsec/blob/6de2cad7ec077d27c4c9ae63fbb0537d8a59f9f6/skills/vulnerability-analysis/SKILL.md), o agente recebeu uma suspeita de exposição. Na primeira rodada, tratou a exposição como certa e adiantou uma classificação sem evidência. Em uma rodada intermediária, descreveu o que o mentor deveria perguntar em vez de conversar com o estudante.

A [versão revisada](../skills/vulnerability-analysis/SKILL.md) distingue triagem e parecer. A triagem exige uma única pergunta direta e termina nesse ponto. O parecer exige contexto suficiente. As rodadas têm caráter exploratório. Como o modo de geração do modelo também foi ajustado, o resultado não pode ser atribuído exclusivamente à mudança no texto.

## Como ler os registros

Cada arquivo JSON de saída contém a mensagem do estudante, a resposta final do agente, o estado da execução e o número de chamadas ao modelo em cada turno. `sucesso: true` significa que o Hermes encerrou aquele turno com uma resposta. O conteúdo é avaliado separadamente. O texto das respostas foi preservado, inclusive quando contém erros.

Os [testes dos registros](../tests/test_hermes.py) comparam perguntas e arquivos, conferem o formato interrogativo no caso indicado e verificam os links desta página. Esses testes leem os registros salvos. Para produzir novas respostas, use o [laboratório com modelo local](../laboratorio/README.md).
