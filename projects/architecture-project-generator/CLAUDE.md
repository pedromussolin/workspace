Status: em andamento
Data: 11/12/2026
Tags: pessoal, arquitetura, regras-de-ia

# architecture-project-generator: regras do projeto

As regras comuns (sigilo, commits, idioma e sincronização) estão no `AGENTS.md` e em
`docs/conventions/` da raiz do repositório; as regras de trabalho, em `instructions/`. Aqui ficam só
as regras específicas deste projeto.

## O que fica aqui e o que fica no repo

- Aqui: `CONTINUE.md` (onde parei e próximo passo), as passagens de chat e as decisões sobre a
  ligação do repo com o workspace (`decisions.md`).
- No repo: as decisões do produto (ADRs em `docs/adr/`), o `AGENTS.md`, o `CLAUDE.md` e o código.
  O `decisions.md` daqui não repete um ADR: aponta para ele.
- As regras de sigilo do workspace valem para o que entra nesta pasta, não para o repo: lá valem
  só `~/.claude/CLAUDE.md` e o `CLAUDE.md` dele.

## Valores reais fora do repo

Hosts, URLs, credenciais e nomes reais ficam no arquivo local `~/.config/workspace/private/architecture-project-generator.md`, fora do controle de versão. Aqui entra só a referência genérica, como "host da réplica".

## Dados locais fora do repo

Worktrees, logs, travas, arquivos de deploy e evidências com dados reais ficam em `~/.local/share/workspace/projects/architecture-project-generator/`, criada pelo `ws project new`. Nada dali entra no repo; aqui entra só o caminho.

- `debate-20261211/`: o debate de arquitetura de 11/12/2026; `3-sintese.md` é a proposta final.
- `spike-ifc/`: testes descartáveis, cada um com as dependências declaradas no próprio
  `pyproject.toml` (D15).
- `apartment/`: cópia dos documentos do imóvel do usuário (planta, memorial descritivo, contrato) e
  as análises. São dados pessoais: nunca entram neste repo nem no repo do produto. O caminho de
  origem e o nome do empreendimento ficam no arquivo privado.

## Ritmo

Atualize esta pasta a cada passo concluído no trabalho do repo (onde parei, próximo passo,
decisões), com o checkpoint, sem esperar o fim da sessão (D16).

## Repositórios envolvidos

- `architecture-project-generator`: o repo do produto, pessoal; commit e push direto na `main`.
