+++
card = "TS-6161"
type = "improvement"
epic = "TS-5802"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"

[tracker]
status = "in_progress"
priority = "Medium"
due = 2026-12-11
sprint = ""
synced = 2026-12-11
+++
# 01 — [SITE] - Banner animado, menu de acessibilidade e alto contraste

## Contexto

O banner de abertura das páginas internas do site institucional (`ui/page-hero` do
`apl-poliedro-site`) passa a ser azul-marinho, com o pattern tangram animado em opacidade baixa. No
cabeçalho, ao lado do PT | EN, entra um menu de acessibilidade com "Pausar animações" (WCAG 2.2.2,
vale também para as fileiras de parceiros) e "Alto contraste" (paleta da marca reforçada, texto com
7:1). A escolha fica no navegador e é aplicada antes da primeira pintura.

Desenho e plano no repo do site: `docs/tasks/66-banner-animado-e-menu-de-acessibilidade.md` e
`docs/tasks/66-plano.md`, na branch da tarefa (sai da `sandbox`, porque a `master` parou em agosto).
Mockups aprovados em `docs/tasks/66-mockups/`.

## Pronto quando

- As 7 páginas internas, a ficha do fundo e o preview do admin mostram o banner novo, com o pattern
  animado e o desenho inicial já no HTML do servidor.
- O menu de acessibilidade abre crescendo do ícone, funciona só com o teclado e guarda as duas
  preferências entre visitas.
- Com "Pausar animações", o banner e as fileiras de parceiros param; com menos movimento no
  sistema, começam parados.
- O alto contraste passa 7:1 em todo texto, esconde os patterns e sublinha os links.
- Está no ar na sandbox (HML), conferido pelo roteiro da task 66, com o `npm run verify` passando. O deploy em produção fica fora: o projeto do site ainda não tem data.

