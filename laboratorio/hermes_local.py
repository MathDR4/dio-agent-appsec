"""Ensaio opcional no Linux com Hermes v1.0.8 e llama-completion, sem rede IP."""

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
from pathlib import Path
from uuid import uuid4


def restringir_rede(evento, args):
    if evento == "socket.__new__" and args[1] != socket.AF_UNIX:
        raise PermissionError("Somente comunicação local")
    if evento in {"socket.connect", "socket.getaddrinfo", "socket.gethostbyname",
                  "socket.gethostbyaddr"}:
        raise PermissionError("Conexões externas desabilitadas")


def verificar_isolamento():
    # Exigir namespace de rede isolado mesmo para os subprocessos.
    interfaces = Path("/proc/net/dev").read_text().splitlines()[2:]
    if [linha.split(":")[0].strip() for linha in interfaces] != ["lo"]:
        raise SystemExit("Execute em um namespace de rede isolado.")
    if (Path("/proc/net/route").read_text().splitlines()[1:]
            or Path("/proc/net/if_inet6").read_text().strip()):
        raise SystemExit("O ensaio exige um ambiente sem rotas externas.")
    sys.addaudithook(restringir_rede)


def montar_prompt(mensagens, triagem):
    """Formato de conversa do Qwen3."""
    blocos = []
    texto = ""
    for item in mensagens:
        texto = item["content"]
        if isinstance(texto, list):
            texto = "\n".join(p["text"] for p in texto if p.get("type") == "text")
        blocos.append(f"<|im_start|>{item['role']}\n{texto}<|im_end|>\n")
    if (triagem and any(m["role"] == "assistant" for m in mensagens)
            and "não sei" in texto.casefold()):
        # Se a pessoa sinalizou que não sabe, orientar o modelo a mudar de foco.
        blocos.append(
            "<|im_start|>system\nO estudante não sabe responder à pergunta anterior. "
            "Mude de assunto. Pergunte apenas sobre a finalidade do laboratório, "
            "sem mencionar serviços, dados ou exposição.<|im_end|>\n"
        )
    inicio = "".join(blocos) + "<|im_start|>assistant\n"
    if triagem:
        inicio += "<think>\n\n</think>\n\n"
    return inicio


def gerar(motor, modelo, dados, cache, triagem):
    if dados.get("tools"):
        raise RuntimeError("O modelo deve rodar sem ferramentas.")
    with tempfile.TemporaryDirectory() as pasta:
        entrada = Path(pasta) / "contexto.txt"
        entrada.write_text(montar_prompt(dados["messages"], triagem), encoding="utf-8")
        formato = []
        if triagem:
            formato = ["--grammar-file", str(Path(__file__).with_name("pergunta.gbnf"))]
        processo = subprocess.run(
            [str(motor), "--offline", "-m", str(modelo), "-c", "10240",
             "--prompt-cache", cache, "-t", "5", "--seed", "42", "--temp", "0", "--no-display-prompt",
             "--no-conversation", "--no-warmup", "--no-escape", "--simple-io",
             "-n", str(96 if triagem else 1536 + (dados.get("max_tokens") or 500)), "-f", str(entrada), *formato],
            capture_output=True, text=True, timeout=300, check=True,
        )
    texto = processo.stdout.strip().removesuffix("[end of text]").strip()
    texto = texto.rsplit("</think>", 1)[-1].strip()
    if triagem and not texto.endswith("?"):
        raise ValueError("O modelo não concluiu a pergunta.")
    if not texto or "<think>" in texto:
        raise ValueError("O modelo não retornou uma resposta final utilizável.")
    return texto


def mostrar_mensagem(autor, mensagem):
    """Quebra linhas longas no terminal sem alterar a entrada enviada ao agente."""
    largura = max(36, min(88, shutil.get_terminal_size().columns - 2))
    prefixo = f"{autor}: "
    for linha in mensagem.splitlines():
        print(textwrap.fill(linha, width=largura, initial_indent=prefixo,
                            subsequent_indent=" " * len(prefixo)), flush=True)
        prefixo = " " * len(prefixo)


def executar(args):
    # Usar o ambiente Python da instalação do Hermes, sem alterar o pacote.
    import httpx
    import openai
    from run_agent import AIAgent
    from agent.model_metadata_http import offline
    from agent.prompt_builder import build_context_files_prompt

    class TransporteLocal(httpx.BaseTransport):
        """Entrega mensagens ao processo local e devolve o texto ao SDK em memória."""

        def handle_request(self, request):
            if request.url.path != "/v1/chat/completions" or request.method != "POST":
                raise RuntimeError("Operação inesperada")
            dados = json.loads(request.read())
            saida = gerar(args.motor, args.modelo, dados, cache, args.triagem)
            meta = dict(id="chatcmpl-" + uuid4().hex, model=dados["model"],
                        created=int(time.time()))
            mensagem = {"role": "assistant", "content": saida}
            if dados.get("stream"):
                pacote = dict(**meta, object="chat.completion.chunk",
                              choices=[dict(index=0, delta=mensagem, finish_reason="stop")])
                return httpx.Response(200, headers={"content-type": "text/event-stream"},
                                      content="data: " + json.dumps(pacote) + "\n\ndata: [DONE]\n\n")
            return httpx.Response(200, json=dict(
                **meta, object="chat.completion",
                choices=[dict(index=0, message=mensagem, finish_reason="stop")],
            ))

    class HermesLocal(AIAgent):
        def _create_openai_client(self, client_kwargs, *, reason, shared):
            # URL e chave simbólicas exigidas pelo SDK. Sem servidor HTTP.
            return openai.OpenAI(
                api_key="local", base_url="http://localhost/v1", max_retries=0,
                http_client=httpx.Client(transport=TransporteLocal(), trust_env=False),
            )

    arquivos = ["agent/persona.md", "agent/knowledge/security-basics.md",
                "skills/vulnerability-analysis/SKILL.md"]
    caso = json.loads((Path(__file__).parent / f"{args.caso}.json").read_text(encoding="utf-8"))
    with offline(), tempfile.TemporaryDirectory() as pasta:
        cache = str(Path(pasta) / "prefixo.bin")
        contexto = build_context_files_prompt(cwd=os.getcwd(), skip_soul=True)
        if not all(p in contexto for p in arquivos):
            raise RuntimeError("Referências ausentes no contexto do Hermes.")
        if args.caso == "login":
            arquivos = ["evidencias/antes.py", "app.py"] + arquivos
        material = "\n\n".join(p + "\n" + Path(p).read_text(encoding="utf-8") for p in arquivos)
        if args.triagem:
            material += (
                "\n\nModo de triagem. Faça uma única pergunta curta ao estudante sobre a"
                " lacuna mais importante. Se ele desconhece algo, mude o foco para a"
                " finalidade do sistema. A exposição é uma hipótese até ser demonstrada."
            )
        mentor = HermesLocal(
            provider="custom", api_mode="chat_completions", api_key="local",
            base_url="http://localhost/v1", model="Qwen3-1.7B", cwd=os.getcwd(),
            quiet_mode=True, enabled_toolsets=[], skip_memory=True,
            skip_background_review=True, skip_context_files=False, load_soul_identity=False,
            max_iterations=3, max_tokens=caso["max_tokens"], run_budget_seconds=340,
            ephemeral_system_prompt=material,
        )
        try:
            if mentor.valid_tool_names:
                raise RuntimeError("Ferramentas inesperadas no agente.")
            historico = []
            for pergunta in caso["perguntas"]:
                if args.texto:
                    print()
                    mostrar_mensagem("Estudante", pergunta)
                retorno = mentor.run_conversation(pergunta, conversation_history=historico)
                historico = retorno.get("messages", [])
                if not retorno.get("completed") or not retorno.get("final_response"):
                    raise RuntimeError("Conversa incompleta.")
                if args.texto:
                    mostrar_mensagem("Hermes", retorno["final_response"])
                    continue
                print(json.dumps({"pergunta": pergunta, "resposta": retorno["final_response"],
                                  "sucesso": retorno["completed"], "chamadas": retorno["api_calls"]},
                                 ensure_ascii=False), flush=True)
        finally:
            mentor.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("caso", choices=["ubuntu", "login", "mentor"])
    parser.add_argument("--modelo", required=True, type=Path)
    parser.add_argument("--motor", required=True, type=Path)
    parser.add_argument("--triagem", action="store_true",
                        help="Limita o formato da resposta a uma pergunta no cenário Ubuntu")
    parser.add_argument("--texto", action="store_true",
                        help="Exibe o diálogo no terminal em vez de JSON por turno")
    opcoes = parser.parse_args()
    if opcoes.triagem and opcoes.caso != "ubuntu":
        parser.error("--triagem se aplica apenas ao cenário Ubuntu")
    verificar_isolamento()
    executar(opcoes)
