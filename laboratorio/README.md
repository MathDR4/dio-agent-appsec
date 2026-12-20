# Laboratório opcional · Hermes sem provedor remoto

[Voltar ao projeto](../README.md) · [Roteiro da habilidade](../skills/vulnerability-analysis/SKILL.md) · [Registro das conversas](../evidencias/hermes.md)

O objetivo é conferir a resposta gerada por um modelo local em dois cenários didáticos. O [adaptador de teste](hermes_local.py) usa o núcleo Python do Hermes. A execução comum pelo terminal continua descrita no README principal.

## O que ocorre na execução

1. A função de contexto do Hermes lê o projeto e o teste verifica se as referências aparecem no texto de `AGENTS.md`.
2. O teste inclui explicitamente os textos da persona, da base e da habilidade no contexto da sessão. Para o login, também inclui o código anterior e o atual.
3. `AIAgent.run_conversation` monta a conversa com as ferramentas desativadas. O adaptador troca apenas o transporte da chamada ao modelo. O cliente recebe uma URL e uma chave simbólicas, mas a requisição é processada em memória.
4. O transporte organiza as mensagens no formato do Qwen3, usa um arquivo temporário e executa `llama-completion` em modo offline. O modelo gera o texto. O transporte devolve ao Hermes apenas a resposta final, sem os marcadores técnicos de geração.
5. Por padrão, o teste imprime a pergunta, a resposta final, o estado da execução e o número de chamadas. Em turnos sucessivos, o histórico devolvido pelo Hermes acompanha a próxima pergunta. Cada cenário começa em uma conversa nova.

O teste mede as respostas com os arquivos já fornecidos. A descoberta automática da habilidade pela interface interativa do Hermes é um teste diferente. A reprodução textual pode variar conforme modelo, versão, configuração e hardware.

## Dois modos para o mesmo relato

- **Livre.** A geração recebe os documentos e as mensagens do cenário. O laboratório não restringe o formato da resposta.
- **Triagem.** O parâmetro `--triagem` reforça no contexto a regra de fazer uma pergunta curta e mudar de foco quando o estudante não souber responder. Também ativa uma [gramática de saída](pergunta.gbnf) no llama.cpp e desativa o raciocínio estendido do Qwen3. A gramática limita a abertura a “Qual”, “Quais”, “Quem”, “Quando”, “Em que” ou “Onde” e a pontuação final a uma interrogação. O limite de geração nesse modo é de 96 tokens. O adaptador rejeita perguntas incompletas. O modelo escolhe o conteúdo da pergunta. A gramática não verifica se a pergunta é pertinente.

**Quando o estudante diz que não sabe.** Na versão final do modo de triagem, o adaptador de teste verifica se já houve uma resposta do assistente e se a última mensagem contém “não sei”. Nesse caso, inclui uma orientação de sistema para o modelo perguntar sobre a finalidade do laboratório. Essa mudança de foco é programada. A formulação da frase continua a cargo do modelo. A regra depende dessa expressão literal e não reconhece todas as maneiras de indicar dúvida.

A variante `mentor` usa a geração livre, mas pede a triagem pelo nome da habilidade e reformula a pergunta inicial. É um teste adicional de conversa.

O modo de triagem pertence ao adaptador de teste. Ele não aparece automaticamente ao abrir o Hermes no terminal. Como mudam o contexto e a configuração de geração, o contraste entre as respostas não isola o efeito de uma única variável.

## Ambiente de referência

| Componente | Versão ou opção |
| --- | --- |
| Sistema | Linux, ambiente temporário sem rota de rede |
| Hermes | [v1.0.8](https://github.com/NousResearch/hermes-agent/tree/a6a705983d77be85fa50121eb5f7768f4f6c321d), Python 3.14.9 |
| Modelo | [Qwen3-1.7B, GGUF Q8_0](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) |
| Inferência | [llama.cpp b13548](https://github.com/ggml-org/llama.cpp/releases/tag/b13548), temperatura 0 e semente 42 |
| Entradas | [Ubuntu](ubuntu.json), [Ubuntu com pedido explícito de triagem](mentor.json) e [login](login.json) |

## Repetir em Linux

O roteiro a seguir pressupõe um laboratório Linux com suporte a espaços de nomes de rede, o código do Hermes e suas dependências instalados e os arquivos do modelo e do executável já disponíveis localmente. Use um perfil de teste sem credenciais. O script não precisa de uma chave de API. Para estudar apenas o login e a estrutura da habilidade, use a suíte padrão da raiz.

Abra a raiz deste repositório. Defina `HERMES_PYTHON` com o caminho absoluto do interpretador do ambiente do Hermes, `HERMES_SRC` com a pasta de código do Hermes, `MOTOR` com o caminho absoluto para o executável llama-completion e `MODELO` com o caminho absoluto do arquivo GGUF.

```bash
executar_cenario_dio() {
  local perfil
  perfil="${PERFIL_DIO:-}"
  if [ -z "$perfil" ]; then
    perfil="$(mktemp -d)" || return 1
  fi
  env -i HOME="$perfil" HERMES_HOME="$perfil/.hermes" PATH="/usr/bin:/bin" LANG=C.UTF-8 \
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$HERMES_SRC" UV_OFFLINE=1 HF_HUB_OFFLINE=1 HERMES_NO_UPDATE_CHECK=1 \
    unshare -Urn "$HERMES_PYTHON" laboratorio/hermes_local.py "$@" \
    --modelo "$MODELO" --motor "$MOTOR"
}

executar_cenario_dio ubuntu
executar_cenario_dio ubuntu --triagem
executar_cenario_dio mentor
executar_cenario_dio login
```

Por padrão, cada execução usa uma pasta temporária nova. Para repetir o ensaio com o mesmo perfil, defina `PERFIL_DIO` com o caminho absoluto de uma pasta exclusiva do laboratório, sem credenciais. O Hermes pode avisar que não conseguiu sincronizar dependências no modo offline. No ensaio registrado, usou as dependências já instaladas.

O ensaio recusa interfaces de rede externas e ferramentas habilitadas. É específico da versão indicada porque usa uma interface interna de criação do cliente do Hermes. O tempo de execução depende da CPU.

## Exibir o diálogo no terminal

Na [gravação da triagem](../evidencias/conversa.cast), a função usou o perfil isolado do ensaio original. Com as variáveis e a função acima configuradas, execute o comando abaixo.

```bash
executar_cenario_dio ubuntu --triagem --texto 2>hermes.log
```

A opção `--texto` exibe as falas com quebras de linha. Os diagnósticos da execução ficam no arquivo local `hermes.log`, ignorado pelo Git. Para conferir um aviso ou erro, leia esse arquivo. Na gravação, a sincronização de dependências ficou indisponível no ambiente sem rede e o Hermes usou as dependências já instaladas.

Para receber um objeto JSON por turno com os campos de sucesso e número de chamadas, omita `--texto`. A opção de exibição preserva as entradas e as regras de triagem.

## Como avaliar

Leia as respostas completas. No Ubuntu, confira se o mentor fez uma pergunta relevante, aguardou e usou a resposta recebida sem inventar fatos ou recomendar comandos. No login, confira se o texto explica a separação entre instrução e dado. Compare a justificativa de risco com a matriz da base. Um processo concluído com sucesso não garante que o conteúdo esteja correto.
