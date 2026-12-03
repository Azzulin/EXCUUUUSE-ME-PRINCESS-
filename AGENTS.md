# AoC Recomp — instruções para agentes

Recompilação estática de *Hyrule Warriors: Age of Calamity* 1.3.0 (Switch, ARM64) para x86-64 nativo com Vulkan.
Alvo principal: **Steam Deck** (Linux, RADV, 4 núcleos Zen 2, 1280×800). Projeto pessoal: o dono usa a própria cópia
do jogo, extraída do próprio console.

## Comece por aqui

1. **[docs/handover.md](docs/handover.md)** — estado atual, decisões tomadas, máquinas e pastas, próximos passos e
   armadilhas já encontradas. Leia antes de qualquer tarefa.
2. **[docs/NOTES.md](docs/NOTES.md)** (inglês, vem da base AgeOfCalamityRecomp) — arquitetura, mapa do código, Steam
   Deck e fatos medidos **do código atual**; [CHANGELOG.md](CHANGELOG.md) e [CONTRIBUTING.md](CONTRIBUTING.md) também
   são da base. Desde a migração (sessão 23, 2026-11-29) os nossos docs em pt-BR abaixo descrevem em parte a estrutura
   anterior (launcher C++, `aoc-build`, `dist/aoc-deck`, prefixo `AOC_`): na dúvida, vale o código e o NOTES.md.
3. [docs/plano.md](docs/plano.md) — fases com portões de aceitação (o que já está marcado e o que falta).
4. [docs/aoc.md](docs/aoc.md) — fatos medidos no dump (números, endereços, censos). Fonte de verdade sobre o jogo.
5. [docs/building.md](docs/building.md) — como extrair, gerar o C e compilar (`build.bat` / `tools/build.py`).
6. [docs/arquitetura.md](docs/arquitetura.md), [docs/levantamento.md](docs/levantamento.md),
   [docs/steam-deck.md](docs/steam-deck.md), [docs/referencias.md](docs/referencias.md) — contexto e porquês.
7. [docs/historico.md](docs/historico.md) — o que foi feito em cada sessão, com os commits.

Ao terminar uma sessão de trabalho: atualize `docs/handover.md` (estado e próximos passos), acrescente o relato em
`docs/historico.md`, registre números novos em `docs/aoc.md` e marque o que fechou em `docs/plano.md`.

## Como o projeto é montado

- O dump fica em **`Game Files/`** na raiz (NSPs da base, update 1.3.0 e DLCs + `prod.keys`), ignorado pelo git, ou
  fora do repositório: `tools/dump_paths.py` decide (`--game-dir`/`--keys`, `ACR_GAME_DIR`/`ACR_KEYS` ou os antigos
  `AOC_GAME_DIR`/`AOC_KEYS`, `config.local.toml`; o `prod.keys` também em `Keys/` ao lado da pasta dos NSPs). No
  notebook do dono o dump mora no RecompHub (`Documentos\RecompHub\GamesFiles` e `Documentos\RecompHub\Keys`), pasta
  compartilhada com outros jogos (o inventário marca os pacotes dos outros como `outro` ou `unreadable`).
- Desenvolvimento: tudo compila **no PC, pelo WSL2** (`tools/build.py --work ~/acr-build gen guest host`, com o venv
  `~/.venvs/aoc`; `build.bat` na raiz). O diretório de trabalho fica no disco do Linux, nunca em `/mnt/c` ou `/mnt/d`.
  Jogadores usam o instalador da base (`setup/`, `setup.bat` ou `AoC Recomp Setup.exe` no pacote), que roda
  `tools/make_build.py`. Variáveis e chaves do `settings.ini` usam o prefixo `ACR_`; o log é `logs/game.log`.
- O Steam Deck **não compila**: recebe a pasta `dist/steamdeck/` (layout em `docs/NOTES.md`, seção Steam Deck).
- **Sincronizar com a base:** o remoto `acr` aponta para `eliasm4r/AgeOfCalamityRecomp`; `git fetch acr` e
  `git merge acr/main` trazem as versões novas (o histórico deles foi unido ao nosso no merge da sessão 23). Os
  nossos extras por cima da base estão listados no handover.
- Referências clonadas no PC do dono em `D:\Gits para projetos\` (ou em `refs/` via `tools/fetch_refs.sh`).

## Prioridades

- **Desempenho no Deck primeiro.** Orçamento de frame é requisito. O custo provável está no replay NVN→Vulkan na
  CPU durante as batalhas (milhares de dispatches e binds de textura por frame). Medir com o overlay/trace em vez de
  adivinhar; sem alocação por frame nos caminhos quentes.
- **Imagem correta antes de desempenho.** Nunca esconder trabalho faltando (pular draws, zerar texturas, relaxar
  depth) e chamar de correção.
- **Implementações reais.** Nada de stubs que só devolvem sucesso para serviços que o jogo usa.

## Fronteira de conteúdo do jogo

Este repositório pode ficar público. Dados do jogo vivem fora dele e tudo derivado fica em pastas ignoradas.

- O dump e as chaves ficam em `Game Files/` (ignorado; as ferramentas usam esse caminho por padrão) ou fora do
  repositório (`tools/dump_paths.py`; `config.local.toml` é ignorado pelo git e barrado pelo `check_content`). As ferramentas
  recebem o caminho do arquivo de chaves e leem sozinhas. **Valores de chave nunca aparecem em saída, log, comando
  ou arquivo.** Tokens do GitHub também não: nunca em arquivo nem em `.git/config`.
- Tudo extraído ou gerado vai para `build/` ou `generated/`; a pasta para o Deck vai para `dist/`.
- Todo arquivo emitido pelo gerador leva `GENERATED_MARKER` (definido em `tools/check_content.py`).
- Rodar `python3 tools/check_content.py --staged` antes de propor commit (é o mesmo check do CI e do hook).

## Reuso de código

`refs/` tem as referências (`tools/fetch_refs.sh`), somente leitura.

- O projeto é **GPL-3.0 ou posterior** depois da 0.1.6 (até ela era MIT), com a permissão adicional da seção 7
  para a DLSS no `LICENSE`. Pode-se copiar código de qualquer licença compatível com a GPL-3.0 (MIT, BSD, ISC, zlib,
  Apache-2.0, GPL-2.0 ou posterior, GPL-3.0), mantendo o cabeçalho e acrescentando uma linha em
  `THIRD_PARTY_NOTICES.md` com projeto, commit e arquivos.
- **AgeOfCalamityRecomp** (`eliasm4r/AgeOfCalamityRecomp`, GPL-3.0, clonado em `refs/eliasm4r-aoc`) começou da nossa
  0.1.5: o código dele pode ser trazido direto. **Decisão do dono (2026-11-29): a base do projeto passa a ser o
  código dele, com os nossos extras por cima** (menu pt-BR, `tools/dump_paths.py`, docs em pt-BR, leitura do
  `aoc.ini` antigo), para puxar as próximas versões dele por merge. **Desde 2026-12-03 (pedido do autor na issue #30) o
  projeto volta a se chamar AoC Recomp** no pacote (`AoC-Recomp-<v>-Windows.zip`), no instalador (`AoC Recomp
  Setup.exe`), no executável (`AoC-Recomp.exe` / `AoC-Recomp` / `AoC-Recomp.sh`), nos atalhos, na janela e na distro
  WSL (`AoC-Recomp`). `AgeOfCalamityRecomp` só aparece como crédito e na compatibilidade com instalações da 0.3.9
  (`LEGACY` em `tools/make_build.py` e `setup/setup.py`). Ficam os nomes internos da base: prefixo `ACR_`,
  `settings.ini`, `game.log`. Num merge da base, todo `AgeOfCalamityRecomp` novo vira `AoC-Recomp` (em texto para
  o jogador, `AoC Recomp`).
- Endereços do nxnative (`main+0x...`) valem para o build 1.3.0 com os build IDs de `tools/data/known-builds.json`;
  conferir os bytes originais no nosso dump antes de usar qualquer um.

## Código

- C gerado nunca é editado à mão: mudar o gerador (`recomp/`) e gerar de novo.
- Toda mudança no lifter passa nos testes diferenciais contra Unicorn (Unicorn só em teste, nunca linkado no jogo).
- `recomp/layout.py` é o único lugar que decide bases de módulos.
- Patches de jogo são patches do lifter com bytes originais conferidos, nunca edição de saída.
- Comentários dizem o que o código faz e por quê. Citar nosso código por arquivo + função; código externo por
  projeto, arquivo e função.

## Idioma

Documentação em português (pt-BR). Código, identificadores e mensagens de commit podem ser em inglês ou português,
mas consistentes dentro de cada arquivo. Mensagens de commit são frases simples, sem prefixos de tipo.
