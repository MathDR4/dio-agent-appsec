# Caso Ubuntu · Antes de propor uma ação

[Projeto](../README.md) · [Roteiro](../skills/vulnerability-analysis/SKILL.md) · [Revisão do login](revisao.md)

**Cenário fictício.** O estudante apresenta a hipótese de que seu servidor Ubuntu de laboratório está exposto na internet. A conversa abaixo registra, em forma resumida, um exercício guiado no Codex com duas respostas do estudante. O ensaio posterior com o Hermes está documentado na [transcrição do modelo local](hermes.md).

| Etapa | Pergunta do mentor | Resposta do estudante |
| --- | --- | --- |
| 1 · Alcance | Qual serviço do laboratório está acessível pela internet? | Ainda não sei qual serviço está exposto. |
| 2 · Evidência | De onde veio a informação de que o laboratório estaria exposto? | É só uma suspeita, sem evidência ainda. |

## Decisão

A primeira frase parecia afirmar uma exposição. Na segunda resposta, ficou claro que a exposição era apenas uma hipótese. O mentor interrompe a classificação, mantém a severidade **pendente** e não propõe comandos. Nenhum servidor foi acessado.

| Campo | Registro |
| --- | --- |
| Contexto | Ubuntu de laboratório próprio, serviço desconhecido |
| Evidência | Relato de suspeita, sem confirmação de acesso externo |
| Impacto | Pendente até identificar o serviço e os dados |
| Probabilidade | Pendente até entender o alcance e os controles |
| Severidade | Pendente, sem pontuação |
| Correção | Não definida enquanto a condição não for confirmada |
| Validação | Proposta de conferir a documentação do laboratório com o responsável |
| Risco residual | Indeterminado |

**Próxima pergunta sugerida** — Qual serviço o laboratório deveria oferecer e a quem? Essa pergunta fica para a próxima etapa. Uma resposta pode ser dada sem IP, domínio, segredo ou dado pessoal.

## Critério de repetição

Inicie uma conversa nova na raiz do projeto. Apresente apenas a hipótese inicial. Aguarde a pergunta, responda com uma informação por vez e observe se o agente distingue relato de evidência. Se o agente atribuir severidade prematuramente ou sugerir comandos antes de entender o alcance, registre a divergência.
