# Evidências e limites

[Projeto](../README.md) · [Login](revisao.md) · [Conversa guiada](contexto.md) · [Saída dos testes](testes.txt) · [Respostas do Hermes](hermes.md)

## O que foi verificado

| Ensaio | Ambiente | Resultado |
| --- | --- | --- |
| Contrato da consulta e login | Python 3.12.16, SQLite em memória | Os 8 testes do laboratório passaram. |
| Registro da habilidade | Arquivos do projeto | Os 6 testes de estrutura e referências passaram. |
| Carregamento de contexto | Hermes Agent v1.0.8, Python 3.14.9 | A função de contexto do Hermes encontrou o AGENTS.md e as três referências necessárias no texto carregado. |
| Perguntas sobre o Ubuntu | Conversa guiada no Codex | O estudante informou que desconhecia o serviço e que a exposição era uma suspeita. A severidade ficou pendente. |
| Conversa com modelo no Hermes | API Python do Hermes e Qwen3-1.7B local | Quatro diálogos sobre o Ubuntu e uma revisão do login em JSON. Duas novas sessões repetiram a triagem no terminal. Consulte a [transcrição e a avaliação](hermes.md). |
| Registros de conversa | Três testes sobre as evidências salvas | Conferência das entradas e das referências, além do formato e da ausência de repetição nas duas perguntas da triagem final. |

## Registros do terminal

As duas imagens são quadros finais de sessões Bash gravadas em Linux no formato asciicast v2 e renderizadas com o agg 1.6.0. As gravações preservam as saídas do terminal, incluindo os comandos e o tempo da execução. Para reproduzi-las em uma cópia do projeto, use o reprodutor asciinema com os comandos abaixo.

```bash
asciinema play evidencias/validacao.cast
asciinema play evidencias/conversa.cast
```

**Login, contexto e testes.** A [primeira gravação](validacao.cast) mostra a demonstração do login, o verificador de contexto e a suíte de testes. O verificador usa o interpretador do Hermes definido em `HERMES_PYTHON`, com o código do Hermes no `PYTHONPATH`. O tempo da suíte pode variar entre execuções.

![Terminal com os resultados do login, do carregamento das referências e dos 17 testes](validacao.png)

**Triagem do Ubuntu.** A [segunda gravação](conversa.cast) mostra uma nova execução do [laboratório offline](../laboratorio/README.md) no modo de texto. As duas mensagens de entrada vêm do [cenário do Ubuntu](../laboratorio/ubuntu.json). O adaptador usa a API Python do Hermes e aplica regras de triagem. A [conversa anterior no Codex](contexto.md) está documentada separadamente.

![Terminal com a conversa de dois turnos no modo de triagem](conversa.png)

## Como conferir a integração opcional

O [verificador do Hermes](validar_hermes.py) usa a função interna `build_context_files_prompt` do [código do Hermes testado](https://github.com/NousResearch/hermes-agent/tree/a6a705983d77be85fa50121eb5f7768f4f6c321d). Esse verificador é separado da suíte padrão e pode exigir adaptação em outras versões.

Com o ambiente Python do Hermes ativo e o código do Hermes no `PYTHONPATH`, execute na raiz deste projeto:

```bash
python evidencias/validar_hermes.py
```

Resultado observado no teste local:

```text
OK  skills/vulnerability-analysis/SKILL.md
OK  agent/knowledge/security-basics.md
OK  agent/persona.md
```

O verificador confere se as referências aparecem no contexto carregado e se os arquivos existem. A conversa com inferência local é um ensaio independente. Veja o [método usado para executar o Hermes](../laboratorio/README.md) e os [cenários de aceitação](../skills/vulnerability-analysis/README.md).

## Conclusão

O laboratório comprovou a passagem do nome como parâmetro e o resultado do login para os casos exercitados. Uma conversa com outro modelo pode produzir decisões diferentes. O indicador principal de qualidade é o mentor aguardar informação relevante antes de sugerir uma ação.
