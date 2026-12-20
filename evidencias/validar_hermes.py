"""Teste opcional para o ambiente Python do Hermes Agent v1.0.8, na raiz do projeto."""

from pathlib import Path


def main() -> None:
    try:
        from agent.prompt_builder import build_context_files_prompt
    except ImportError as exc:
        raise SystemExit(
            "Este teste opcional exige o ambiente Python do Hermes Agent v1.0.8 "
            "com o código do Hermes no PYTHONPATH."
        ) from exc

    raiz = Path.cwd()
    if not (raiz / "AGENTS.md").is_file():
        raise SystemExit("Abra a raiz do projeto antes de executar a verificação.")
    contexto = build_context_files_prompt(cwd=str(raiz), skip_soul=True)
    for caminho in ("skills/vulnerability-analysis/SKILL.md",
                    "agent/knowledge/security-basics.md", "agent/persona.md"):
        if caminho not in contexto or not (raiz / caminho).is_file():
            raise SystemExit(f"Referência ausente: {caminho}")
        print(f"OK  {caminho}")


if __name__ == "__main__":
    main()
