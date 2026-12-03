# Handover — estado do projeto para o próximo agente

Leia isto primeiro, depois `AGENTS.md` (regras) e `docs/plano.md` (fases). O plano de ação imediato e um prompt pronto
para uma sessão nova estão em `docs/proxima-sessao.md`. Atualizado em 2026-11-28 (sessão 22, no
notebook, build nativo do Windows na RTX 3050). Tudo aqui foi medido no dump do próprio dono do projeto; nada é
estimativa salvo onde está dito.

## 0. Em uma frase

Port nativo (recompilação estática ARM64 → C → x86-64, Vulkan) de *Hyrule Warriors: Age of Calamity* 1.3.0 para o
**Steam Deck** (e PC). A metade CPU/host/Vulkan/Linux vem do pipeline **Astral Chain Recomp / TotK Recomp**; a metade
"jogo" vem do perfil de AoC do **nxnative** (que roda o AoC nativo em Mac/iPhone, mas executando o ARM64 original —
por isso não serve direto para x86).

## 1. Onde estamos

| Fase | Estado |
|---|---|
| 0 — inventário | **Quase fechada.** Falta: teste de tradução dos shaders (Ryujinx + `spirv-val`, precisa .NET 10). |
| 1 — lifter | **Fechada na prática.** Build completo rodou (~48 min no notebook, 0 falhas), `aoc --selftest` passa, tabela de 1 112 spin waits (`recomp/patches-v130.txt`). Pendentes menores: 1 jump table superconjunto no `subsdk0`, funções gigantes no gerador. |
| 2 — host/boot | **Portão B2 cumprido.** Runtime do Astral Chain + porta Linux do TotK em `runtime/`. Com `AOC_GPU=null`: laço principal a 30 fps (relógio 1×), 8 756 programas NVN, RomFS e save, **som não-silencioso** depois das telas do primeiro boot (A por `AOC_INPUT_SCRIPT`) e **vídeo de abertura decodificado** (VP9, ~1,3 ms/frame). |
| 3 — gráficos | **Em andamento.** Deck (SSH) e, desde a sessão 3, **build nativo do Windows** (RTX 3050). A primeira batalha roda **175 s inteiros a 30 fps sem travar** no notebook (antes: travada de CPU ~frame 570 e perda do dispositivo na entrada da batalha; as duas corrigidas, seção 6). Sessão 4: a janela mostra os bytes do jogo como estão, os efeitos de partículas não têm mais rastros e a **imagem da batalha deixou de sair lavada** (views sRGB respeitadas na amostragem: luma 233 → 175). Aberto: um retângulo branco no centro da tela (na imagem do jogo). |
| 5 — Deck | `tools/build.py dist --with-romfs` monta a pasta única `dist/aoc-deck/` (sysroot sniper, GLIBC_2.29, romfs por hardlink, LEIA-ME, `aoc.ini`, saves em `profile/` ao lado do executável), testada de ponta a ponta no WSL. **Menu rápido** (L3+R3 segurado): 30 fps, resolução interna portátil/TV ao vivo, overlay. **Roda no Deck** (SteamOS 3.9.5, RADV): imagem igual à do PC, 30 fps até a batalha; na batalha **24,6 fps** (limitado pela CPU; a sombra dos pools custa ~30 ms por frame na thread que submete — próximo alvo). |

Números-chave (detalhes em `docs/aoc.md`):

- Dump: base 1.0.0 (10,65 GiB), update 1.3.0 v327680, 4 DLCs (3001 licença, 3002, 3003 *Pulse of the Ancients*,
  3004 *Guardian of Remembrance*). Geração de chave 0x0B, SDK 9.6.0.
- Build IDs 1.3.0 (`tools/data/known-builds.json`) **batem** com o nxnative → os endereços `main+0x...` dele valem
  (conferir os bytes originais antes de usar cada um).
- Módulos: `main` 43,7 MiB, `subsdk0` 7,1 MiB (biblioteca de vídeo da Nintendo, base Android), `sdk` 12,6 MiB;
  66,5 MB no total → o host tem de reportar `mem_used` = 72 MB (senão `SetHeapSize` falha e `nnMain` retorna).
- NPDM: prioridade 44, core 0, pilha 1 MiB, **system resource 0**.
- RomFS 1.3.0 mesclado: 1 101 arquivos, 10,91 GiB, tudo em arquivos RDB da Koei Tecmo (entradas IDRK, zlib em
  blocos de 16 KB).
- Texturas: 40 198 G1T, **só BC1–BC7, nenhum ASTC** → o RDNA2 do Deck lê nativo.
- Shaders: **40 729 únicos** (37 045 pixel, 3 441 vertex, 241 compute, 2 geometry), ~602 MiB de código Maxwell;
  as chaves batem 1:1 com `nxnative/dm/games/01002B00111A2000/shader_map.tsv`. DLCs não trazem shaders.
- Imports do `main`: 383; 65 já têm override no Astral Chain/TotK. Sem exceções C++ nem `longjmp`.
- C gerado: ~600 MB em 377 arquivos; 35 **funções gigantes** no `main` (1–7 MB de C cada) levam 15–20 min cada
  para compilar a -O1 e até ~2–4 GB de RAM.

## 2. Decisões já tomadas (não reabrir sem motivo)

1. **Arquitetura A** (lifter + NVN HLE + Vulkan, linha Astral Chain). Plano B documentado: GPU LLE como o HWDER.
2. **Versão única 1.3.0** (+ DLCs). Outros builds são recusados (com mensagem clara desde a 0.1.5; o update 1.4.1
   existe e é o que muitos usuários têm — ver sessão 16).
3. **Compila-se no Windows pelo WSL2** (hoje no notebook, seção 3); o Deck **não compila nada**. O resultado é **uma
   pasta única** `dist/aoc-deck/` (`tools/build.py dist`, contra o sysroot sniper) que o dono copia para o cartão SD
   de **1 TB** do Deck (FTP, nuvem ou cabo). Layout em `docs/steam-deck.md`.
7. **Runtime = Astral Chain + porta Linux do TotK** (2026-11-04): o `recomp/` é o do Astral Chain e o runtime dele casa
   com o gerador; o TotK traz `platform/linux.c` e a SDL3. Variáveis `AOC_*`, arquivo `aoc.ini`.
4. Ritmo padrão "Original 30"; 60 fps é opcional e vem depois (três stubs de frame-step do nxnative).
5. Documentação em pt-BR.
6. O dump fica em `Game Files/` na raiz do repositório (ignorado pelo git) **ou fora dele**: `tools/dump_paths.py`
   decide para todas as ferramentas (`--game-dir`/`--keys`, `AOC_GAME_DIR`/`AOC_KEYS`, `config.local.toml`; o
   `prod.keys` também em `Keys/` ao lado da pasta dos NSPs). Desde a sessão 21 o dono guarda o dump no RecompHub.
   Saídas em `build/`, `generated/`, `dist/`, ferramentas externas em `toolchain/` — tudo ignorado.

## 3. Máquinas e lugares

Há duas máquinas Windows. **Desde 2026-11-04 o trabalho é no notebook** (decisão do dono).

| O quê | Notebook (atual) | PC principal (sessão 1) |
|---|---|---|
| Repositório | `C:\Users\gabri\Downloads\EXCUUUUSE-ME-PRINCESS--main\EXCUUUUSE-ME-PRINCESS--main` desde a sessão 22 (a pasta antiga `...\Age of Calamity\Age of Calamity` sumiu; esta tem git a partir do espelho do RecompHub) | `D:\Decomp\Age of Calamity` |
| CPU / RAM | i5-11400H 6c/12t, 15,7 GB (WSL limitado a 11 GB + 12 GB swap por `%USERPROFILE%\.wslconfig`) | i7-12700 |
| GPU | RTX 3050 Laptop + Intel UHD (no WSL só Dozen, Vulkan 1.2) | — |
| WSL | **Arch Linux** (`archlinux`, root, sem sudo); `~/aoc-build` com tudo gerado | Ubuntu quebrado (`ext4.vhdx` sumiu) |
| Referências | `refs/` (via `tools/fetch_refs.sh`) | `D:\Gits para projetos\switch-recomp\` |

Comum às duas:

| O quê | Onde |
|---|---|
| Repositório remoto (**público**) | https://github.com/Azzulin/EXCUUUUSE-ME-PRINCESS- (o nome antigo, `Blonde-Z-and-her-friends`, redireciona) |
| Dump do jogo | Notebook: `%USERPROFILE%\Documents\RecompHub\GamesFiles\` (NSPs, junto com dumps de outros projetos) e `...\RecompHub\Keys\` (`prod.keys`, `title.keys`). Ainda há uma cópia em `<repo>\Game Files\`. Nunca no git |
| RomFS mesclado e ExeFS extraído | `<repo>\build\v130\` (`romfs.bin` + `romfs.bin.sha256`, `exefs\`, relatórios dos censos) |
| hactool | `<repo>\toolchain\hactool-1.4.0-win\hactool.exe` |
| Trabalho do build (no WSL) | `~/aoc-build/`: `generated/`, `obj/`, `lib/libaoc_guest.a`, `host/aoc` (dev), `dist/aoc` (Deck), `toolchain/sniper`, `deps/`, `dl/` |
| Build nativo do Windows (notebook) | `C:\aoc-win\`: `generated/` (cópia do WSL), `lib/`, `host/aoc.exe` + `aoc_xlate.exe` + `SDL3.dll` + `libopus-0.dll`; scripts `build.sh`, `host.sh`, `battle.sh`, `hang.sh`. MSYS2 em `C:\msys64` (UCRT64: clang, lld, ninja, sdl3, opus, libvpx, zstd, vulkan, VMA, python + cryptography/lz4, gdb, spirv-tools, spirv-cross) |
| Pasta do Deck | `<repo>\dist\aoc-deck\` (ignorada pelo git) |
| Alvo | Steam Deck, SteamOS 3.8 (kernel 6.16), cartão SD de 1 TB |

**Limpeza de 2026-12-03 (para liberar disco no notebook):** apagados `<repo>\build\` (o `romfs.bin` mesclado, as
imagens das DLCs e o ExeFS), `<repo>\dist\`, `~/aoc-build` (estrutura antiga) e `~/aoc-sanity` no WSL, e em
`~/acr-build` tudo o que é gerado (`generated/`, `obj/`, `lib/`, `host/`, `dist/`, `xlate/`, `*.ninja`). Ficaram
`~/acr-build/toolchain`, `dl/` e `deps/`, o venv `~/.venvs/aoc`, `toolchain/`, `prebuilt/` e `refs/` no repositório e o
dump no RecompHub. Para voltar: extrair o RomFS/ExeFS de novo (`build.bat` ou `tools/build.py`) e rodar
`tools/build.py --work ~/acr-build gen guest host` (build do zero). A tabela acima descreve o layout anterior.

## 4. Como reproduzir tudo

```sh
# Windows: clique em build.bat (setup do WSL + extração do ExeFS + gen + guest + host; log em build\build-wsl.log)
# ou, dentro do WSL (Ubuntu ou Arch):
bash tools/setup_wsl.sh && source ~/.venvs/aoc/bin/activate
python3 tools/extract.py inventory && python3 tools/extract.py exefs
# RomFS mesclado (Windows): python tools/extract.py hactool-home && tools\windows\merge_romfs.bat
python3 tools/build.py --work ~/aoc-build --jobs 10 --big-jobs 4    # gen + guest + host (~50 min na 1ª vez)
~/aoc-build/host/aoc --selftest
AOC_GPU=null AOC_TRACE=perf ~/aoc-build/host/aoc                     # jogo sem GPU; matar com pkill -9 -x aoc
python3 tools/build.py --work ~/aoc-build dist                       # dist/aoc-deck/ (sysroot sniper)
```

Detalhes em `docs/building.md`, incluindo os testes do lifter.

Windows nativo (para testar numa GPU de PC; o Deck continua usando o `dist` do WSL): copiar `~/aoc-build/generated`
para `C:\aoc-win\generated` e, no shell UCRT64 do MSYS2,
`python3 tools/build.py --work /c/aoc-win --big-jobs 2 guest host` (~30 min do zero com 12 threads; o host sozinho
leva segundos). O tradutor sai do WSL: `dotnet publish ... -r win-x64 --self-contained -p:PublishAot=false
-p:PublishSingleFile=true` sobre `~/aoc-build/xlate` (script `C:\aoc-win\xlate_win.sh`), mais o `aoc_xlate.id`.
Rota até a batalha: `bash /c/aoc-win/battle.sh [VAR=valor ...]` (175 s, `tools/deck/input-route1.txt`, capturas a
partir de 100 s, `AOC_TRACE=perf`, vigia de travada).

## 5. Mapa do repositório

| Pasta | Conteúdo |
|---|---|
| `docs/` | `levantamento.md` (o jogo e as referências), `arquitetura.md`, `plano.md` (fases e portões), `aoc.md` (fatos medidos), `steam-deck.md`, `building.md`, `referencias.md`, este `handover.md`, `historico.md` |
| `recomp/` | lifter e gerador vindos do Astral Chain (MIT); só `layout.py` mudou; `jumptables.py` tem uma correção nossa em `_bounds` |
| `runtime/` | runtime do Astral Chain + porta Linux do TotK, adaptado ao AoC (ver `runtime/README.md`) |
| `launcher/` | launcher do Windows (`launcher.cpp`, ImGui + SDL3); compila com `tools/build_launcher.py`, abre por `launcher.bat` |
| `tests/` | `test_tools.py` (sintético, roda no CI) e os testes diferenciais do Astral Chain (precisam do ExeFS) |
| `tools/` | `nx.py` (NSP/NCA/ticket/ExeFS/RomFS em Python), `extract.py`, `extract_dlc.py`, `inspect_dump.py`, `census_*.py`, `build.py` (gen/guest/host/dist), `romfs_index.py`, `spin_waits.py`, `setup_wsl.sh`, `check_content.py`, `fetch_refs.sh`, `windows/*.bat/.ps1` |

## 6. Próximos passos (em ordem)

**Sessão 24 (2026-12-03): o nome volta a ser AoC Recomp (issue #30).** O eliasm4r pediu que o pacote e o instalador
usem o nosso nome e que a página do RecompLauncher tenha o crédito com o link. Feito no código (commit desta sessão):
pacote `AoC-Recomp-<v>-Windows.zip` / `-Linux.tar.gz`, `AoC Recomp Setup.exe`, `AoC-Recomp.exe` / `AoC-Recomp.sh`,
atalho "AoC Recomp", pasta `%LOCALAPPDATA%\AoC-Recomp`, distro WSL `AoC-Recomp`, título da janela e do menu "AoC
Recomp", `runtime/AoC-Recomp.rc`/`.manifest`. Quem instalou a 0.3.9 continua com a pasta, a distro, a venv, a pasta
de trabalho e o MSYS2 de então (`LEGACY` em `tools/make_build.py` e `setup/setup.py`, links `~/AoC-Recomp-build` e
`~/.venvs/AoC-Recomp` criados sozinhos); no Deck o `AgeOfCalamityRecomp.sh` antigo vira um repasse para o novo
(`build.py` `assemble_dist` e `install-shortcut.sh`), então o atalho da Steam não quebra. Medido: `tests/test_tools.py`
55 testes OK; `install-shortcut.sh` e os links testados no WSL com pastas falsas. **Não medido:** build completo
com os nomes novos (os builds foram apagados na limpeza da seção 3).
Falta: (1) o dono pôr o crédito com o link na Overview da página no recomplauncher.com (não está no
`recomplauncher.json`); (2) release nova com os nomes novos, depois de um build do zero e de abrir o jogo no Windows e
no Deck; as notas devem dizer que no Deck basta copiar a pasta nova por cima e rodar `sh install-shortcut.sh` de novo;
(3) no merge da 0.4.0 da base (34 commits; renomeia `dist/` para `dist/AgeOfCalamityRecomp*` e traz um hook que
recusa commits com linha de coautor), aplicar a regra de nomes do `AGENTS.md`. No WSL de desenvolvimento já existem
`~/AoC-Recomp-build -> ~/acr-build` e `~/.venvs/AoC-Recomp -> ~/.venvs/aoc` (nomes que o `make_release.py` espera);
o `xlate.exe` do pacote vai para `C:/AoC-Recomp-win/host`.
**Deck na 0.3.10 (2026-12-03, mesma sessão):** pasta `Games/AgeOfCalamityRecomp` do cartão atualizada por SSH e
testada pelo caminho do atalho da Steam (save carregado, 30,0 fps, imagem certa). **Defeito nos pacotes 0.3.10
publicados:** o atalho da Steam feito na 0.3.9 pode apontar para o binário `AgeOfCalamityRecomp` (é o caso do dono), e
o `install-shortcut.sh` e o `dist` da 0.3.10 apagavam esse binário. Corrigido em `tools/build.py` (os dois nomes
antigos viram iniciadores do `AoC-Recomp.sh`). No Windows, por decisão do dono, o `AgeOfCalamityRecomp.exe` vira um
link físico para o `AoC-Recomp.exe` (`tools/make_build.py` `legacy_exe`, refeito a cada build; cópia se o disco não
tem links; numa instalação da 0.3.9 com o arquivo antigo ou com a pasta no nome antigo).
**Release v0.3.11 publicada (2026-12-03)**: <https://github.com/Azzulin/EXCUUUUSE-ME-PRINCESS-/releases/tag/v0.3.11>,
tag no `a9f65e8`, pacotes Windows 72,3 MB (sha256 `4814c848…`) e Linux 5,9 MB (`9b0766ec…`), mesmos tradutores
(`16902db5…`). As notas da v0.3.10 ganharam a correção apontando para a 0.3.11. **Testado no Windows:** pacote 0.3.11
extraído por cima da instalação de teste da 0.3.10 (`C:/AoC-Recomp-test`) com um `AgeOfCalamityRecomp.exe` antigo
plantado; `--prepare` com todas as etapas ok (shaders mantidos); o nome antigo virou link (mesmo hash, `fsutil hardlink
list` mostra os dois) e o jogo aberto por ele: janela da 0.3.11, 1 346 quadros em 45 s, 0 erros. O Deck do dono está
com o executável da árvore da 0.3.10 mais a correção do `build.py` (difere da 0.3.11 só no número de versão).
**Armadilhas do teste remoto no Deck:** (1) com a tela interna apagada (`/sys/class/drm/card0-eDP-1/dpms` = Off) o
jogo fica a 20 fps e preto, sem defeito nenhum: `kscreen-doctor --dpms on` com `WAYLAND_DISPLAY=wayland-0` e
`DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus`; (2) `systemd-inhibit` por SSH é negado pelo polkit; para o
Deck não dormir: `systemd-run --user --unit=acr-inhibit kde-inhibit --power --screenSaver sleep <s>` (um `nohup` morre
com a sessão SSH); (3) o WSL não tinha hactool Linux para o `merge_romfs.py`: `make` em `toolchain/hactool-1.4.0`
(com `config.mk` do template) e o binário em `toolchain/hactool-1.4.0-linux/hactool`.
**Release v0.3.10 publicada (2026-12-03)**: <https://github.com/Azzulin/EXCUUUUSE-ME-PRINCESS-/releases/tag/v0.3.10>,
tag `v0.3.10` no commit `48025f5`, notas bilíngues com o crédito, aviso na issue #30 (deixada aberta para o autor).
Pacotes (`build/release/`): Windows 72,3 MB (sha256 `a8a1b0be…`),
Linux 5,9 MB (`37b91385…`). Os tradutores são os da v0.3.9 publicada, tirados dos pacotes dela (sha256 conferido): a
identidade das fontes do tradutor não mudou (`16902db5…`), então não foi preciso compilar o .NET. O instalador do
pacote abre. **Testado do pacote ao jogo** (mesmo passo do RecompLauncher: `python/python.exe installer/setup.py
--prepare --game-dir ... --keys ...` no pacote extraído em `C:/AoC-Recomp-test`): todas as etapas ok, `AoC-Recomp.exe
--prepare-shaders` em 899 s; o jogo abre com a janela "AoC Recomp", 1 348 quadros em 45 s até a tela de dificuldade e
idioma, 0 erros de validação, 0 falhas de shader, 0 draws pulados. O dump agora mora em
`C:/RecompHub/Dumps/Hyrule Warrios Age of Calamity` e as chaves em `C:/RecompHub/Keys` (o build não acha essa pasta
sozinho: passar `--keys`). Armadilhas: (1) rodar o setup pelo Git Bash com `MSYS_NO_PATHCONV=1` passa a variável
ao bash do MSYS2 e o `winbuild` recebe `C:/c/...` (rodar pelo PowerShell); (2) com `C:/AoC-Recomp-win/host` existente
o build usa essa pasta como trabalho do Windows (atalho de desenvolvimento, `make_build.py` `main`). Falta o Deck.

**Sessão 5 (2026-11-09) — ler primeiro; o plano passo a passo está em `docs/proxima-sessao.md`.**

- **Release v0.3.9 publicada (2026-11-29, sessão 23 parte 4)**: <https://github.com/Azzulin/EXCUUUUSE-ME-PRINCESS-/releases/tag/v0.3.9>.
  `migracao-acr` levada ao `main` por fast-forward e empurrada; tag `v0.3.9` (as tags da base são `v0.x-alpha`, só a
  nossa foi empurrada). Pacotes: Windows 72,2 MB (sha256 `73ba4008…`), Linux 5,9 MB (`b749796c…`), conferidos (migração,
  tradutores win/linux, hactool, nada do jogo). Avisos postados nas #17, #23 e #26 (pedido de confirmação; #17 e #26
  abertas até alguém confirmar). **Como foi feito o pacote** (para a próxima): hactool 1.4.0 oficial em
  `toolchain/hactool-1.4.0-win/` e `toolchain/hactool-1.4.0/hactool-1.4.0/` (ignorados); no WSL, links
  `~/AgeOfCalamityRecomp-build -> ~/acr-build` e `~/.venvs/AgeOfCalamityRecomp -> ~/.venvs/aoc` (nomes que o
  `make_release.py` espera); o Windows não tem o SDK do .NET, então o `xlate.exe` sai do WSL como no `s_winxlate`
  (publish win-x64 autocontido, arquivo único) em `C:/AgeOfCalamityRecomp-win/host`; depois
  `C:/msys64/ucrt64/bin/python3.exe tools/make_release.py --wsl-distro archlinux --win-xlate C:/AgeOfCalamityRecomp-win/host`.
  Pelo `wsl.exe`, variáveis de shell no comando são expandidas antes: rodar um script (`wsl -- bash arquivo.sh`) e usar
  `MSYS_NO_PATHCONV=1` no Git Bash.

- **Sessão 23 (2026-11-29), parte 2: MIGRAÇÃO para a base AgeOfCalamityRecomp 0.3.9 na branch `migracao-acr`
  (sem push, sem release).** Decisões do dono: o projeto passa a ser GPL-3.0 ou posterior (commit `4e43611` no
  `main`) e a base passa a ser o código do `eliasm4r/AgeOfCalamityRecomp`, que começou da nossa 0.1.5 (o primeiro
  commit dele, `b925581`, difere da nossa `v0.1.5` em 24 arquivos pequenos). Ele já tem 60 fps (e 120/144/240
  experimentais) com as correções de cutscene, cursor, hit-stop, Magnesis e Stasis; ultrawide 21:9/32:9; resolução
  do jogo 1440p e 4K e render scale até 200 % (pools de textura que crescem); FSR 3.1 (FidelityFX, MIT); co-op com
  segundo controle; resolução dinâmica desligável; upload só das faixas descarregadas (de ~115 para ~20 MiB por
  quadro a 1080p); variantes de shader pré-traduzidas (fim da travada do primeiro quadro de batalha); instalador
  `setup/` no lugar do nosso launcher C++.
  - **Merge** `36714c3` (`--allow-unrelated-histories` com o remoto `acr`): código da base; LICENSE, README, guias e
    `docs/` nossos. Removidos o `launcher/` C++, `aoc.rc`, `restbl`, `ov_zstd`, `camera_speed`, os backends SDL do
    imgui (a base os tirou) e `audio_dump.py`/`elfdeps.py` (dependiam do nosso áudio e empacotador; recuperáveis em
    `4e43611`). Links de relatório, do RecompLauncher e do CONTRIBUTING apontam para o nosso repositório; sem o
    `FUNDING.yml` deles; nosso formulário de issue bilíngue (`problema.yml`) mantido.
  - **Extras reaplicados por cima** (commit seguinte ao merge): `tools/dump_paths.py` ligado a `extract.game_dir_of`/
    `keys_of`, `make_build.py`, `build.py` (passo extract), `merge_romfs`, `extract_dlc` e censos (aceita `ACR_` e
    `AOC_`); inventário tolerante a pacotes de outros jogos que não abrem (papel `unreadable`, problema
    `p_unreadable`), testado na pasta do RecompHub; `config.example.toml` nosso (seção `[dump]`; o da base não era
    lido por nada); menu em **pt-BR completo** (378 traduções da 0.1.5 cujo inglês não mudou + 139 novas) e
    **russo e chinês simplificado parciais** (378 de 517, o resto cai no inglês); fonte do menu sem `#embed` e CPUID
    direto no `sha256.c` (build no clang 18 do Ubuntu, correções da nossa 0.1.6).
  - **Medido:** build completa no WSL (`~/acr-build`), `--selftest` sem falhas, testes de ferramentas OK;
    `--probe-services` com 75 falhas de 4131, todas do registro de overrides (`matches no relocation` /
    `linked but not probed`), em código da base que a migração não tocou: investigar.
  - **Parte 3 (mesma noite): migração dos testers e docs** (`afbe28b`, `20bd6fd`). `tools/migrate_from_aoc.py`
    (profile/, aoc.ini -> settings.ini sem `vk_recorder`/`crumb_draws`, mods/, `--move-romfs`); botão **Import from
    AoC Recomp 0.1.x...** no instalador; a ferramenta vai na pasta do Deck (`tools/`, com instrução no README.txt);
    o runtime (`cfg.c` `carry_old_ini`) copia o `aoc.ini` quando a pasta só tem ele ou um `settings.ini` sem chaves.
    Corrigido defeito da base no Linux: o projeto do `xlate` ficava em `BUILD/xlate`, o mesmo nome do binário, e o
    `dist` parava (agora `xlate-src`). README bilíngue, GUIA/GUIDE e o formulário de issue reescritos.
    **Testado no Deck do dono:** pasta nova em `/run/media/mmcblk0p1/Games/AgeOfCalamityRecomp` (1,7 GB por SSH em
    1 min), migração da `aoc-deck` (6 arquivos de save, 8 configurações, `romfs.bin` de 10,9 GB **movido**: a pasta
    antiga ficou sem ele), selftest OK, 120 s com a rota `input-route1`: save carregado (Link nível 17), **30,0 fps
    estáveis, velocidade 1,000**, pior quadro 42 ms, imagem certa na tela (`ACR_PRESENT_SHOT`; o `--shot` grava a
    imagem 1920x1080 antes do recorte e mostra os 960x540 num canto, não é defeito). O atalho da Steam ainda aponta
    para a pasta antiga: falta rodar `sh install-shortcut.sh` na nova e trocar o atalho (Modo Desktop).
    O `pkill -f` do `deck_run.sh` derruba uma sessão SSH cuja linha de comando tenha `/AgeOfCalamityRecomp `
    (montar o caminho em partes, como em `D=.../AgeOf; G=${D}CalamityRecomp`).
  - **Fica para depois:** traduzir os 139 ids que faltam em russo e chinês; a medição da thread
    principal e as colunas de áudio do CSV (`b57d7c0`, `949bcb3`), se ainda fizerem falta depois do áudio novo da
    base (0.3.6/0.3.7); confirmar no Deck. A correção do `vkCmdDrawIndirect` já vem na base.

- **Sessão 23 (2026-11-29): levantamento das issues desde 24/11. A perda de dispositivo na NVIDIA tem causa
  confirmada pelo usuário: o gravador (`vk_rec`).** Nenhuma issue foi respondida ou fechada nesta sessão.
  1. **#23 (fechada pelo dono em 26/11) e #17: o teste pedido resolveu.** Com `vk_recorder = 0` e `crumb_draws = 1` a
     cinemática do Daruk passou (RTX 3060). O `aoc.log` anexado não tem a linha `vk_rec: ... recorder thread`, tem
     `a GPU breadcrumb before every draw and dispatch` e não tem FATAL. A #17 continua aberta, só com o link para a #23.
     **Ressalva:** o teste mudou duas coisas juntas. O breadcrumb por draw também muda a ordem e o tempo do trabalho na
     GPU e pode esconder uma corrida, então a prova isolada ainda é uma corrida só com `vk_recorder = 0`.
  2. **#26 (nova, 29/11, mesmo usuário da #23): crash ao iniciar a missão "Atravesse o vulcão" (Daruk, Death
     Mountain).** As mesmas duas linhas resolvem. Os dois logs anexados são das corridas que caíram (gravador ligado)
     e repetem a assinatura da #23: `hid: first non-zero vibration`, breadcrumb no "início de uma parte da submissão"
     (24296 e 5705), `device fault address 0: write invalid at 0`, `FATAL: vk: upload submit failed (-4)`. Ryzen 5
     5600GT + RTX 3060, driver 32.0.16.2140, 0.1.6, DLSS performance, mod de tradução. O `aoc.ini` anexado já está sem
     as duas linhas.
     **Causa achada e corrigida (commit desta sessão, sem release):** `vkCmdDrawIndirect` não tinha wrapper no
     `runtime/vk_rec.h`. O draw indireto não indexado (`vk_exec_draw.c`, ramo fora de QUADS) ia direto ao driver,
     pela thread que submete, à frente do render pass e dos binds ainda na fila da thread de gravação. A causa é a
     mesma que o AgeOfCalamityRecomp corrigiu na 0.3.0 (issue #5 de lá). Uma varredura de todo `vkCmd*` do runtime
     contra os `#define` do `vk_rec.h` não achou outro vazamento: o `vkCmdSetViewport`/`SetScissor` de `vk_blit.c`
     e `vk_hdr.c` grava no command buffer da apresentação, que a thread de gravação nunca pega. O gravador continua
     ligado na NVIDIA. **Falta:** um tester confirmar sem as duas linhas no `aoc.ini`. **Impacto no Deck: nenhum.**
  3. **#24 (save do Switch):** um terceiro comentou "mismatch of game version", o que reforça a suspeita (save 1.4.1 no
     1.3.0). A decisão de não mexer em saves do Switch continua valendo.
  4. **#13 (pacote de 60 fps da comunidade):** um usuário diz que o patch de 60 fps não pegou (22/11), e outro aponta
     um projeto separado, `eliasm4r/AgeOfCalamityRecomp` (issue 7 de lá), que já teria 60 fps e ultrawide. Não lido,
     e se for GPL vale a regra de só ler.
  5. **#25:** "Error code 1" na 0.1.6, só com um print, fechada pelo próprio autor 36 s depois. Sem relatório.
  6. **Sem novidade:** #16 (Air and Lightning), #20 (RX 580 invisível), #14/#6 (4K, DLSS), #10 (gerar sem NSPs).
  Anexos lidos (dados não confiáveis) ficaram só na pasta temporária da sessão. Sem commit de código.

- **Sessão 22 (2026-11-28): som corrompido no Deck depois de um tempo de jogo — CORRIGIDO e medido no notebook,
  falta o Deck.** Causa: o ritmo do render de áudio (`audren.c` `render_thread`) se perdia com o relógio do
  dispositivo. Mais rápido que o host, o anel secava (medido no Deck: fila de 46 → 3 ms em 3 min, underruns 6 → 90). Mais
  lento, saíam 4–5 frames colados a cada pedido de 1024 quadros, e **todos os 16 efeitos do jogo são aux** (DSP do jogo
  na CPU, anéis de só 4 frames): o DSP lia retorno de uma volta atrás e os cursores saíam de fase. Agora
  `audio_mixer_steady_ns` espaça os frames pelo nível do anel (0,75–1,5 frame, nunca colados); o antigo fica em
  `AOC_AUDIO_PACE=legacy`. No notebook com período de 1024: frames colados 51 023 → 0 em 10 min, trocas aux corrompidas
  104 897 → 106 em 5 min; 30 min de batalha com 41 idas ao menu sem underrun. Também corrigido o downmix 5.1 → estéreo
  (LFE). Medição sempre ligada: colunas `aud_*` no CSV, seção "Áudio" do `perf_view.py`; `AOC_AUDIO_DUMP=<wav>` +
  `tools/audio_dump.py`; rota `tools/deck/route_battle_menus.py`. Detalhes no `historico.md`, números no `aoc.md`.
  **Próximo:** mandar o binário (`dist/aoc-deck`, `deploy.sh --no-build`; o atual guardado antes em
  `bak-antes-audio/` na pasta do jogo) — o Deck estava fora do ar no fim da sessão — e o dono jogar 60 min com menus;
  conferir `./aoc-logs.sh desempenho 1` (seção Áudio: underruns, colados e aux perto de zero) e fps/W contra a sessão
  de referência de 28/11 (453 s, 30 fps, APU 4,5 W, pior frame por segundo 34,8 ms de mediana). O `aoc.ini` do Deck
  está com `trace = audio,perf` (cópia do original em `aoc.ini.antes-trace-audio`); tirar depois da confirmação.
  Pendências do áudio que não causam o defeito: a thread de render não ganha nice −5 no Deck (limite 0; dá para subir o
  limite soft até o hard −8 com `setrlimit` ou pedir ao rtkit); depop e rampas de volume do DSP não existem no mixer;
  o reverb 3D surround soma as reflexões iniciais duas vezes (o jogo não usa reverb nativo, então não pesa hoje).

- **Sessão 20 (2026-11-24): levantamento das issues abertas; as resolvidas foram respondidas e fechadas.**
  Respondidas e fechadas em nome do dono: **#2** (o distrobox **funcionou num Steam Machine**, relato de um usuário em
  22/11: primeira confirmação num aparelho real), **#18** (os dois logs eram da 0.1.5), **#12** (`windres`, corrigido na
  0.1.6), **#19** (AVX2/motivo na 0.1.6), **#11**, **#21** (elogio) e **#1** (pergunta sobre 60 fps). Continuam abertas,
  por prioridade:
  1. **#17 + #23: perda de dispositivo no início da cinemática do Daruk (capítulo 2). Trava a história.** São o mesmo
     defeito ("liberar o campeão Gorum" = Daruk). Os dois registros da #23 (0.1.5 e 0.1.6, RTX 3060, driver 621.24,
     Windows, sem mods) terminam igual: `vk: device fault address 0: write invalid at 0, precision 0x1000`, breadcrumb
     "início de uma parte da submissão" (sem breadcrumb por draw) e `FATAL: vk: upload submit failed (-4)`, logo depois
     de `hid: first non-zero vibration` (a cena começa). A #17 caiu no `vkQueueSubmit2` (-4), sem relatório. Na NVIDIA
     o gravador (`vk_rec`) vem ligado, e a "perda de dispositivo residual" conhecida (item mais abaixo, gravador +
     cópias de leitura) é suspeita: as cópias de 1 por segundo do gravador de estado estão sempre ligadas desde a sessão
     13. Conferido no código: `robustness2` é ligado inteiro (descritor nulo não falha), o runtime não usa endereço de
     buffer em shader, e todo `vkCmdPushDescriptorSetKHR` passa pelo `rec_push`. **Pedido em 2026-11-24** (comentário
     na #23, aguardando o relatório): uma corrida com `vk_recorder = 0` e `crumb_draws = 1` no `aoc.ini` (qualquer
     seção; `cfg.c` aceita chave sem o prefixo `AOC_`). Uma corrida responde às duas perguntas: se não cair, a culpa é do gravador; se cair, o log nomeia
     o draw (prefixos das chaves dos shaders), como no compute `fbb562b2` da sessão do RTX 3050. O notebook do dono
     também é NVIDIA (RTX 3050): reproduz quando houver um save antes do capítulo 2.
     Reforça a suspeita: o comentário de `rec_begin` (`runtime/vk_rec.c`) conta que, no projeto de origem do runtime,
     o gravador derrubava placas AMD com **a mesma assinatura** (perda de dispositivo com o breadcrumb num início de
     parte de submissão, resolvida por `vk_recorder = 0`); por isso ele vem desligado na AMD. **Impacto no Deck de
     qualquer correção no gravador: nenhum** (RADV = AMD, gravador já desligado). Desligá-lo também na NVIDIA põe as
     chamadas Vulkan de volta na thread que submete, como já roda em toda AMD (o RX 7800 XT da #16 fica em 30 fps
     assim); medir pelo CSV de uma sessão do dono no RTX 3050 antes de mudar o padrão.
  2. **#16: travada depois da missão "Air and Lightning" (Vah Medoh)**, na tela de resultado que escurece. O relatório
     completo veio (RX 7800 XT, 0.1.5): sem apresentação há 10 s, thread principal `0x1042` esperando endereço
     (`main+0x104b5b4`), `0x1044` esperando o lock de `0x1043`, que espera uma condvar
     (`main+0x1a3e974 < main+0x1a58724 < main+0x1639cb0 < main+0xfecb70`), e `0x1021` (prioridade 30) rodando em
     `sdk+0x173320`. Precisa chegar à missão para reproduzir.
  3. **#24: save do Switch dá tela preta.** O relatório anexado é antigo (0.1.2, 13/11, o defeito do logo corrigido na
     0.1.4) e não serve. Suspeita: save do jogo 1.4.1 no 1.3.0. **Decisão do dono: não mexer em saves do Switch por
     enquanto.**
  4. **#20: mundo invisível numa RX 580 (Polaris/GCN4, RADV 26.3, Garuda, 0.1.5).** Só céu, névoa, HUD e minimapa; o
     log não mostra erro nem draw pulado. Parece próprio dessa geração (o Deck, RDNA2, desenha certo).
  5. **60 fps, resolução, ultrawide e DLSS (#13, #6, #14).** Usuários aplicam um pacote de patches da comunidade e
     relatam que os 60 fps às vezes não pegam (a #22, fechada, mostrou o efeito do Magnesis quebrado a 60 fps). O DLSS
     depende do `nvngx_dlss.dll`, que não vem no pacote (os usuários descobriram sozinhos); o overlay não mostra o modo
     DLSS mesmo quando o log diz que está ligado (relato na #13). Mais de 1080p exige os patches de resolução no gerador.
  6. **#10: gerar de novo sem os NSPs.** Falta o `check` aceitar a geração sem NSPs quando o `build/` já tem o ExeFS e
     o `romfs.bin` conferidos.
  Anexos lidos (dados não confiáveis) ficaram só na pasta temporária da sessão. Sem commit de código.

- **Sessão 19 (2026-11-20): passo a passo conferido contra as issues; forja no SteamOS/Bazzite por distrobox.**
  Corrigidos em `tools/make_build.py` (detalhes em `docs/historico.md`): pasta temporária do MSYS2 (#12),
  `romfs.bin` sempre na pasta do Linux, inventário por conteúdo na primeira vez no Linux, recusa da versão Windows
  num CPU sem AVX2, e o contêiner `aoc-recomp` em sistemas imutáveis (#2, #18). Launcher: confere AVX2 antes do
  JOGAR e avisa quando o jogo fecha em menos de 30 s (#19). GUIA/GUIDE reescritos com requisitos e problemas reais.
  Depois: o botão virou **GERAR / BUILD**; pasta do Linux bilíngue; **caminho do Linux validado num Ubuntu 24.04
  limpo**, com quatro correções que o Arch não mostrava (CPUID no `sha256.c`, fonte do menu sem `#embed`, headers
  Vulkan 1.4.363 baixados, bibliotecas de reserva para a SDL3 do sniper em `lib/fallback` e `lib-fallback`).
  **Pendente:** testar o distrobox de verdade (confirmado por um usuário num Steam Machine em 22/11, issue #2; falta
  Bazzite) e o `pkexec` num desktop antes
  de soltar a 0.1.6 (os guias já citam "a partir da 0.1.6"); `make_release.py` agora empacota `aoc-launcher.bin`
  e `lib-fallback/`. Responder as issues #12, #18 e #19.
  **Versão 0.1.6** commitada (`b4cc4a0`) e empacotada em `build/release/` (Windows 69,0 MB, sha256 `8a6c9504…`;
  Linux 10,9 MB, sha256 `1399b7af…`) e **publicada** (release `v0.1.6`, tag no `96ceacf`, notas em português e inglês). Sobras a apagar à mão (o
  ambiente do agente não remove pastas na raiz do C:): `C:\aoc-pkgtest` e `C:\aoc-lt`. A distro WSL
  `AoC-Recomp` foi removida (a próxima geração do Deck pelo launcher a recria).

- **Sessão 18 (2026-11-18): queda intermitente ao iniciar uma missão; quedas agora geram relatório completo.**
  Leitura de nulo em `main+0x13c13c0`: `main+0xf9e4b0` não achou na lista a entrada de id 0x52 "pronta" e o jogo
  seguiu com nulo (detalhes em `docs/aoc.md`). Uma vez em 14 sessões; o dono refez o caminho e não repetiu.
  `crash_handler` agora pede ao `diag` o relatório completo (linha do tempo, todas as threads com prefixo `crash:`,
  cópias da tela em `logs/diag/<hora>-crash/`; a thread que caiu espera até 5 s). Logs antigos viram `aoc.<n>.log`.
  **No Deck:** `aoc` sha256 `05eac558…` (com a medição da sessão 17). **Se cair de novo:** ler o relatório `crash`
  e ver o que as threads de carga faziam; se for de novo `f_7000f9e4b0`, registrar quando a entrada 0x52 da lista
  `[x23+0xa68]+0x111ed8` fica pronta. Sem commit.

- **Sessão 17 (2026-11-16): sessão do dono no Deck lida; o jogo está no teto de 30 fps; sobra a irregularidade dos
  frames na batalha.** Registros de 12 min a 960×540: 29,8 fps de média, APU 5,1 W; o pior frame de cada segundo na
  batalha fica em 35–47 ms sem espera medida. No notebook a mesma assinatura aparece com a thread principal
  **dormindo 20 ms por frame** (jogo 5 ms, host 6 ms, fila por núcleo 1,7 ms): não é falta de CPU. O atraso é
  decidido pelo temporizador de frame do jogo (dentro de `main+0xfddb30`, provavelmente `main+0xfde490`; laço de
  `main+0xfdf58c`, que dorme `SleepThread(1 ms)` entre tentativas). Descartados por medição: fila por núcleo
  virtual, sono estourado, esperas do render, cópias 320×180 do gravador. **Próximo passo:** ler `main+0xfde490`
  e ver que relógio ele usa e o que o host entrega nele (tick do sistema, contador de vsync a 60,000 Hz contra a
  tela de 59,81 Hz do Deck, tempo do present).
  Medição nova sempre ligada: colunas `main_run/core/host/sleep/wait`, `main_core_max`, `main_oversleep_max`,
  `main_sleeps` e `cpu_max_mhz` no CSV (`runtime/kernel.c` `kern_main_split`/`kern_main_peaks`, `diag.c`), tabela
  "Thread principal do jogo" no `tools/perf_view.py`. **No Deck:** binário com a medição (sha256 `033ecec5…`), o
  anterior em `bak-0.1.5/`; **falta o dono jogar uma batalha** e o agente ler o CSV. Sem commit.
  Outros achados: o frame de 892 ms no fim daquela sessão é a volta da suspensão; CPU do Deck em `amd-pstate-epp`
  `powersave` (2,3–2,5 GHz de média na batalha); `tools/prepare_shaders.py` (semente do `aoc --prepare-shaders`)
  não existe para o AoC — o runtime tem o lado dele pronto (`gfx_shader_prepare_seed`), falta gerar
  `seed-programs.bin`/`seed-answers.bin` com as respostas do tradutor.

- **Sessão 16 (2026-11-15/16): instalador conferido contra os relatos dos usuários; reporte de problemas.**
  O repositório é **público** (`Azzulin/EXCUUUUSE-ME-PRINCESS-`; centenas de downloads por release) e tem issues de
  usuários: ler `https://api.github.com/repos/Azzulin/EXCUUUUSE-ME-PRINCESS-/issues` no começo de cada sessão (os
  `aoc-report.zip` anexados trazem os registros da forja). Causas achadas e corrigidas na 0.1.5:
  - **Update 1.4.1 (v458752) existe e muita gente tem só ele.** A forja dizia "update 1.3.0 ok" pelo nome do arquivo,
    falhava em `extract` com mensagem obscura, deixava o ExeFS errado no disco (pulado na tentativa seguinte) e
    morria em `wingen` com `PatchError: main+0x8d9490` (issues #5 e #8), mesmo depois de a pessoa trocar o update.
    Agora `tools/extract.py scan` lê título e versão do `.cnmt` (`nx.package_version`), `inventory` recusa outro
    update com mensagem própria (`@@PROBLEM`, traduzida em `make_build.py`), `s_extract` só aproveita um ExeFS com os
    build IDs do 1.3.0 e `s_romfs` só aproveita um `romfs.bin` com o tamanho do 1.3.0 (`romfs_image_size`).
    **Suporte ao 1.4.1 é o pedido que mais destrava usuários** (build IDs `main e5f275b5…`; `subsdk0` e `sdk` iguais
    aos do 1.3.0): precisa de entrada em `known-builds.json`, tabela de patches e spin waits próprias e uma rodada
    de testes — não começado.
  - **NSPs renomeados** (#4): base, update e DLCs são achados pelo conteúdo (também no `merge_romfs.py`); o launcher
    não bloqueia mais o FORJAR por nome sem ID.
  - **SteamOS** (#2, Deck e Steam Machine): `pacman` falha (sistema somente leitura). A forja agora para com uma
    mensagem clara mandando forjar num PC. O SteamOS tem `distrobox` e `podman`: forjar dentro de um contêiner é o
    caminho para suportar isso (não feito).
  - **DLC não registrado** (#7): era a falta de DLC da 0.1.4; resolvido pela sessão 15.
  - **Reportar problema…** no launcher: cria o `aoc-report.zip` (agora sem o nome de usuário do PC nos textos),
    abre a pasta e o formulário de issues (`.github/ISSUE_TEMPLATE/problema.yml`).
  - Um PR externo foi mesclado pelo dono no meio da sessão (`recomplauncher.json`, `make_build.py --prepare`).
  Teste do instalador: pacote 0.1.5 desempacotado em `C:\aoc-pkgtest\t1`, forja completa Deck + Windows do zero
  (distro WSL privada `AoC-Recomp` criada pelo passo `tools`, ~2 h): todos os passos ok. Segunda forja com NSPs
  renomeados, ExeFS adulterado e `romfs.bin` falso: refaz os dois e termina; o jogo forjado abre e monta os DLCs.
  **Release `v0.1.5` publicada** (commit `c1c21a0`), notas em português e inglês citando as issues. As issues dos
  usuários não foram respondidas nem fechadas (fica para o dono). Sobras do teste: a pasta `C:oc-pkgtest` e a
  distro WSL `AoC-Recomp` (apagar com `wsl --unregister AoC-Recomp` se não for usar).

- **Sessão 15 (2026-11-15): DLCs implementados (versão 0.1.5), enviados ao Deck — falta o dono jogar.**
  `tools/extract_dlc.py` tira dos NSPs a imagem RomFS de cada DLC (`build/v130/dlc-<title id>.bin`, árvore IVFC
  conferida, 1,41 GiB os quatro) e `runtime/dlc.c` os mostra ao jogo (`nn::aoc::CountAddOnContent`/`ListAddOnContent`)
  e os monta (`nn::fs::MountAddOnContent`); `fs_host.c` despacha arquivos e diretórios desses mounts. O runtime acha
  as imagens em `romfs/` ao lado do `romfs.bin`; sem imagem, o jogo roda sem DLC como antes. No notebook (Windows,
  cópia do save do dono, 100 s): o jogo monta os quatro, lê os RDB dos três com conteúdo e abre a tela de entrega da
  *Prototype Ancient Short Sword*; 0 draws pulados. `--probe-fs` monta e lê os DLCs (passa no Windows, no WSL e no
  binário do `dist`). `dist/aoc-deck` e `dist/aoc-windows` já têm o binário 0.1.5 e as imagens.
  **No Deck** (`deploy.sh --no-build`): `aoc` 0.1.5 e as quatro imagens em `romfs/` (SHA-256 iguais aos do
  `dlc.json`); `./aoc --probe-fs` lá acha os 4 DLCs e passa.
  **Pendente:** o dono jogar o conteúdo dos DLCs (fases, personagens e vídeos de *Pulse of the Ancients* e
  *Guardian of Remembrance*) e mandar os registros; sem release da 0.1.5 ainda.
  O update 1.3.0 já estava aplicado (RomFS mesclado e ExeFS do update); nada mudou nele.

- **Sessão 14 (2026-11-15): tela preta depois do logo com save — CORRIGIDA, conferida no Deck (versão 0.1.4).**
  O segundo logo (`movie_logo/Movie070.webm`, só num boot com save) é o único vídeo com som. Corrigidos: a voz 0 do
  renderer de áudio era zerada a cada atualização (`audren.c`), `nn::oe::GetDisplayVersion` lia ponteiro nulo
  (`ov_system.c`) e o decodificador Vorbis agora é do host (`movie_vorbis.c` + `ov_movie.c`, stb_vorbis). Para
  reproduzir boots com save no notebook: copiar o `profile/` do Deck e usar `AOC_PROFILE_DIR`. Conferida também no Windows
  (`dist/aoc-windows`); release `v0.1.4` publicada. Falta o dono jogar e ouvir o som do logo (ordem dos canais 5.1).

- **Sessão 13 (2026-11-13): gravador de estado e dois defeitos de imagem.** `runtime/diag.c` (sempre ligado) tira
  uma amostra por segundo e escreve um relatório `diag:` no `aoc.log` quando não há present por `AOC_HANG_SECS`
  (10 s), quando a **imagem fica preta por `AOC_BLACK_SECS` (15 s) com o jogo apresentando**, ou com **F8**: linha do
  tempo dos últimos 45 s, todas as threads com a cadeia de chamadas do guest, e as últimas 10 cópias 320×180 da
  imagem em `logs/diag/`. Leitura em português: **`python tools/diag_view.py [aoc.log] [--threads]`**.
  Corrigidos e medidos no notebook: o `pipeline-keys.bin` era rejeitado em todo boot (assinatura gravada ≠ lida) —
  draws pulados na rota de 330 s: 865 → 11–18, 188–191 pipelines pré-montados no boot; e as views de buffer texture
  nunca eram liberadas (tabela de 4096 cheia aos ~10 min de jogo, listas lidas como zero depois). **Pendente:** o
  dono repetir a cinemática do relato com o `dist/aoc-windows/aoc.exe` novo; olhar as faíscas de impacto jogando;
  commit feito (`082f77c`), release `v0.1.2` publicada e binário do Deck enviado (2026-11-13). Falta jogar no Deck
  e medir o custo da cópia 320×180 por segundo lá.

- **Música e som das cinemáticas: corrigidos e medidos no notebook** (`audio_mixer.c` `mix_depth`: submixes que saem
  por splitter eram somados fora de ordem). 21 de 37 janelas de 5 s mudas → 1. O item 4 abaixo (som do vídeo de
  abertura) era o mesmo defeito. Falta ouvir no Deck.
- **No Deck desde 2026-11-12 (sessão 7), medido:** música, retângulo corrigido, tradutor com o patch 0014, sombra
  dos pools com indicação de regiões paradas, telemetria `sys:`, opções do HWDER. Batalha: 27–30 fps (antes
  24,6), APU 7,6–8,7 W, CPU 68–72 °C, GPU 62–65 °C; sombra 2 ms por frame (antes ~30). Binário anterior em
  `bak-sessao4/` na pasta do jogo. O dono deixou o TDP em 10 W.
- **Ferramenta de registros no Deck:** `./aoc-logs.sh lista | resumo | ao-vivo | sistema | detalhado on|off | pacote`
  na pasta do jogo; sessões antigas comprimidas em `logs/sessoes/` (o `aoc.sh` guarda ao abrir o jogo).
- **Resolução 1280×720: funciona, mas o minimapa perde os marcadores** — não é o padrão do Deck (o perfil usa a
  do jogo). As nove vistas 2D de `main+0x1583c00` são o layout do HUD (patcheá-las tira o HUD do lugar; sessão 8);
  **corrigido no notebook (sessão 9):** o KTGL passa a usar 1920×1080 como tamanho de qualquer alvo do tamanho de saída
  na projeção 2D e nos quads de tela cheia; rota inteira igual à de 1080p, minimapa completo. Cena até 85 %. Falta
  medir no Deck antes de virar o padrão.
- **Rastros no modo import: não existem** (sessão 8). As detecções eram bandeiras balançando ao vento; em
  1920×1080 todo resultado do `streaks.py` passa pelo `C:\aoc-win\streakzoom.py`.
- **Cache de shaders estável (sessão 8):** o hash do programa deixou de cobrir +0x850…+0x880 do controle (ponteiros
  do KTGL, diferentes a cada corrida). No notebook: 15 shaders traduzidos na 2ª corrida (antes 50–70), entrada da
  batalha 0,78 s (antes 1,8–2,0). **No Deck desde 2026-11-12, medido:** 28 traduções com cache quente (antes 89), entrada
  da batalha 1,77 s (antes 6,55 s), batalha 28–30 fps a 7,1–7,8 W. `deploy.sh` agora atômico e recusa com o jogo aberto.
- **Resolução "estranha" explicada:** o jogo renderiza sempre 1920×1080 (cena 1440×810), fixos em `nnMain`; o modo
  portátil não muda isso, e a janela do Deck mostra a redução bilinear de 1,5×.
- **Retângulo branco: CORRIGIDO e medido no notebook (sessão 7, 2026-11-11).** Era o efeito de recuperação de
  coração do HUD saindo opaco: o `BranchElimination` do tradutor apagava um desvio condicional cujo bloco seguinte
  ficara vazio depois da propagação de cópias, sem olhar os phis do destino. Patch
  `tools/xlate/patches/0014-branch-elimination-keeps-phi-edges.patch` (muda 11 dos 5 563 shaders conhecidos: o FS
  do efeito e 10 compute shaders grandes). Centro da tela limpo em 245 capturas, 0 rastros em 201, luma igual.
  Tradutor novo (identidade `b05fcac8…`) no WSL, no Windows e no Deck.
- **Vazamento de memória: CORRIGIDO e medido no Deck (sessão 11).** As cópias das gravações de command buffer
  não eram liberadas porque o runtime não chamava o callback de memória de comando do jogo quando o anel enchia.
  Deck, 10 min de batalha: memória plana em 3,3 GB, 30 fps, APU 5,1 W de média. Detalhes em `historico.md`.
- **Launcher e pacote para jogadores (sessão 12):** releases `v0.1.0` e `v0.1.1` (atual) com `AoC-Recomp-<v>-Windows.zip` e
  `-Linux.tar.gz` (`tools/make_release.py`). O launcher (português/inglês, Windows e Linux) roda `tools/make_build.py`,
  cujo passo `tools` monta o ambiente sozinho: distro WSL privada **`AoC-Recomp`** (Arch oficial, `wsl --install
  archlinux --name`), MSYS2 em `C:/msys64` se faltar, pacotes da distro no Linux. O pacote traz Python embarcado,
  hactool e o tradutor prontos (sem .NET para o jogador). Guias: `GUIA.md` / `GUIDE.md`; detalhes em `building.md` §0. Duas telas no padrão do B2recomp:
  forja e launcher do jogo (configurações do `aoc.ini`, JOGAR, Relatório…).
  No notebook do dono o launcher usa a distro `archlinux` (`build/launcher/launcher.ini`), para aproveitar o
  `~/aoc-build` pronto.
- **Saves nunca verificados em jogo real** (sessão 10): nenhum commit nas corridas; testar até o primeiro
  salvamento automático e recarregar num processo novo.
- **Meta do dono:** consumo perto de 12 W no Deck, sem esquentar. Ainda não há medição de potência.
- **Do HWDER (outro projeto do dono, 2026-11-11):** inverter eixos (aba Controles), Mudo e Mudo em segundo plano (aba
  Som), teclas I J K L = X B A Y. O menu do F1 já existia (F1, Esc ou Menos+Mais). Compila e o `--probe-cfg` passa;
  falta abrir o menu e olhar. Detalhes no `historico.md`, "Comparação com o HWDER".
- Ferramentas novas: censo de vozes e mixes em `AOC_TRACE=audio`; `AOC_DUMP_UBO` lista índices e vértices de cada
  draw; no notebook `C:\aoc-win\a64.py`, `plt.py`, `dref.py`, `immscan.py`, `diag1.sh`, `wsl_gen.sh`, `wsl_build.sh`.

0. **Deck: a sombra dos pools custa ~30 ms por frame na batalha** (primeiro item da próxima rodada; plano em
   `docs/proxima-sessao.md`, Fase B). O runtime da sessão 4 está no Deck (enviado às 21h24 de 2026-11-06); imagem igual
   à do PC (luma 173–176, sem rastros). Medição limpa (sem o censo de páginas sujas, que o `AOC_TRACE=perf` ligava
   sozinho e custava 63 ms por frame; agora só com `AOC_DIRTY_CENSUS=1`): batalha **24,3–24,6 fps** (antes 12,8),
   GPU 24,6–26,8 ms por frame e 16,5 ms ociosa (9,8 ms à espera da próxima submissão); thread principal 68 % no
   código do jogo (~27,6 ms), 20 % esperando núcleo virtual, 12 % em `nvnSyncWait`. O write-watch ainda leva 28 ms
   por frame (~440 consultas sobre 17,7 GB): é a **sombra** (`vk_memory.c` `shadow_sync_pool`, padrão no Linux), que
   consulta o pool inteiro em cada uma das ~35 sincronizações por frame. Correção pensada: consultar só as regiões que
   o replay resolveu, com `sgen` por região (detalhes e a armadilha no `historico.md`, sessão 4, "Deck sem o censo").
   Números em `docs/aoc.md` ("Steam Deck na batalha"). `journalctl -b -1` de 2026-11-06: desligamento normal.
1. **Cor da janela — CORRIGIDA na sessão 4.** O jogo termina num alvo `RGBA8_SRGB` (NVN 0x38, pass 91/94) e codifica
   uma vez só (o tonemap sai linear: `c5[1].y = 0` pula o `pow(1/2,2)` dele, `c5[7].x = 1`, `c5[8].z = 1`); o Switch
   mostra esses bytes como estão. A apresentação agora lê a imagem do jogo por uma **view UNORM**
   (`gfx_present.c` `unorm_view_format`) num draw de tela cheia que substituiu o `vkCmdBlitImage` (`vk_blit.c`,
   `shaders/present_blit.frag`: bilinear no mapeamento do blit, texel a texel quando os tamanhos batem, barras pelo
   clear do passe); o FSR devolve a imagem dele para esse draw e o ajuste de cor lê pela mesma view. Conferido no mesmo
   frame (`AOC_SHOTS` + `AOC_SHOTS_FULL` × `AOC_PRESENT_SHOT`, script `C:\aoc-win\cmp\cmp.py`): janela = imagem do jogo
   com diferença média 0,08–0,16 e máxima ≤ 1 (arredondamento da bilinear) na redução com barras (o caso do Deck) e
   dos lados; ajuste de cor e FSR também conferidos (tabela em `historico.md`, sessão 4). A janela fica clara/lavada:
   é a imagem verdadeira; o véu (item 2) é o que sobra. Atenção: a saída do jogo é sempre 1920×1080 (o gerador não
   tem os patches de resolução; `AOC_OUTPUT_RES` e o modo portátil não a mudam), então no Deck e no notebook o caminho
   é a redução bilinear; o FSR só entra numa janela maior que 1920×1080.
   **Manifesto do Windows (sessão 4):** o `aoc.exe` agora leva `runtime/aoc.manifest` (DPI por monitor v2 e página de
   código UTF-8, via `runtime/aoc.rc` e `llvm-windres` no `tools/build.py`); `--probe-dpi` passa. No notebook não muda a
   imagem: a área de trabalho é 1600×900 físicos a 100 % (a janela pedida de 1920×1080 fica em 1604×881; tela cheia,
   1600×900).
2. **Imagem lavada na batalha — CORRIGIDA na sessão 4.** Causa: a view de amostragem usava sempre o formato da
   imagem (`vk_exec_draw.c` `get_view`) e ignorava o formato da view NVN. O jogo cria os mapas de cor BC7, BC3 e BC1
   como UNORM e os amostra por views sRGB (186 vínculos num frame da batalha: 105 BC7, 58 BC3, 23 BC1); lidos sem a
   decodificação sRGB, todo albedo saía claro demais e a cena passava muito da faixa do medidor de exposição do jogo
   (9,85–16), que travava no mínimo (0,0103). Agora a view usa o par sRGB/UNORM da imagem quando a view NVN pede
   exatamente ele (`sampled_view_format`, par em `vk_formats.c` `tex_srgb_twin`). Luma média no mesmo ponto da
   batalha: **233 → 175** (o nxnative, o mesmo código no Mac, mede 163 no começo da batalha); a rota inteira
   (configurações, abertura, cinemáticas, batalha) com cores certas. A investigação antiga (cubo de ambiente, céu
   procedural, exposição, denormais) está no `historico.md`, sessão 3; descartado também na sessão 4: o otimizador da
   AST do tradutor (traduzir tudo em modo debug não mudou o véu: luma 233 nos dois).
   **Retângulo branco fixo no centro (relato do dono):** com a cor certa ele aparece **na imagem do jogo**: branco
   puro, ~20×38 px em 1920×1080, no centro exato da tela. Localizado: é o **programa 720** do pass do HUD (VS
   `bc173f45`, FS `a57f4e05`, blend aditivo), material de UI no modo 12 (distorção) cujo alfa sai 1 (o da máscara
   RGBA8, 255 em todo texel) sobre o fundo transparente de um ícone BC3 que guarda RGB branco. O FS escolhe o modo
   por um `BRX` com tabela na c1 (`[1240, 2352, 1792, ...]`, entrada do cache `in/6575db294819747a`); o modo 12 cai no
   destino 1792, onde o alfa final é `_167.z` = o **alfa** da máscara (`_167` é o `.xyw` da textura C empacotado num
   `vec3`). Conferido: a tradução desse ramo e o mapeamento do `BRX` estão certos, então com esses dados o shader do
   Switch também pintaria o quad opaco. No Deck aparece igual (não é GPU nem driver). O defeito está no que chega ao
   draw: posição/escala do elemento (matriz `c3[6..8]` do VS; o `c3[8]` não saiu no dump), um uniforme que o jogo
   reescreve e nós lemos velho, ou um elemento que o jogo esconde por outro caminho — detalhes no `historico.md`,
   sessão 4, e em `docs/aoc.md` ("Material de UI do retângulo branco").
   - Ferramentas de diagnóstico de imagem: `AOC_CRUMB_DRAWS=1` + `AOC_VK_RECORDER=0` (breadcrumb por draw),
     `AOC_TEXEL_ZERO=<slots>` com `AOC_TEXEL_ZERO_FS=<prefixos de chave>` (zera buffer textures só nesses fragment
     shaders; o log diz quais casaram), `AOC_TEXEL_LOG_FS=<prefixo>` (endereço, formato, 16 palavras e o c3 do
     shader, com o frame), `AOC_TEXEL_TWIN=0`, `AOC_DUMP_LOG=<de>` para pegar frames de carga, `AOC_DUMP_TEX=WxH`,
     `AOC_TRACE=gfx` registra leituras de textura pequena. Hash do dump (FNV-1a do SPIR-V) → arquivo do cache: mesma
     conta sobre `shader-cache/*.spv`. GLSL com `spirv-cross --vulkan-semantics`. No `passes.txt` do dump,
     `vk145(145) ... view-nvn-fmt 0x4e` = imagem BC7_UNORM amostrada por view BC7_SRGB (foi assim que o véu apareceu).
   - **Perda de dispositivo residual:** aparece com o gravador (`vk_rec.c`, padrão na NVIDIA) **e** cópias de imagem
     para leitura (dumps, `AOC_SHOTS` a cada 1 s); nenhuma em mais de dez corridas normais e nenhuma com
     `AOC_VK_RECORDER=0` (inclusive com captura a cada 1 s). Suspeita: corrida entre o gravador e as cópias de
     leitura (as mesmas do print do menu e das miniaturas do flight recorder). No Deck (RADV) o gravador vem desligado.
   - **Gravador × chamadas diretas (corrigido):** `vk_quad_ind.c` chamava `vkCmdPushDescriptorSetKHR` por ponteiro direto
     no buffer do replay; com o gravador ligado o push entrava fora de ordem enquanto a thread do gravador ainda
     gravava → perdas de dispositivo na entrada da batalha. Agora vai por `rec_push`; 3 de 3 corridas limpas com o
     gravador ligado. `rec_records(cb)` (vk_rec.h) diz se o gravador grava aquele buffer; os breadcrumbs por draw
     (`AOC_CRUMB_DRAWS`) se recusam a rodar com ele.
   - **Rastros (linhas brancas) — CORRIGIDOS na sessão 4.** Causa no tradutor de shaders: o otimizador da AST do
     Ryujinx (`StructuredIr/AstOptimizer.cs`) propagava um `Ballot(true)` (operação unária de operando constante) para
     todos os usos, e um deles fica dentro de `if (lane == líder)`. Os computes de partículas que montam os quads
     indiretos (`0a66de99`, `d6c20785` no dump) fazem um append atômico agregado por warp: dentro do `if` só o líder
     está ativo, o voto contava 1, o contador avançava 4 vértices por warp em vez de 4×N e warps escreviam por cima dos
     quads uns dos outros (quads com vértices de partículas diferentes). Patch `tools/xlate/patches/0013`: ballot, voto e
     shuffle ficam onde o shader os calcula. Medido (capturas a cada 0,1 s entre 140 e 160 s, `C:\aoc-win\streaks.py`):
     20–28 frames com rastro em 201 → **0 em 201**; com o SPIR-V remendado à mão no cache, também 0. Tradutor novo:
     identidade `d10880c4…` (o cache de shaders esfria uma vez; o Deck precisa do `aoc_xlate` novo).
   - **Devolução precisa do mirror (sessão 4):** no modo mirror (GPU dedicada) a devolução VRAM → memória do jogo
     copiava cada faixa escrita inteira; agora grava só as palavras que a GPU mudou (pré-imagem num anel de 64 MiB,
     `shaders/wb_merge.comp`). Não era a causa dos rastros; ficou porque segue a semântica do Switch (a CPU pode
     escrever no resto da faixa com a submissão em voo) e tira GPU: batalha 4,28 ms × 5,97 ms por frame. Coerência
     conferida com `AOC_MEMORY=verify`: 0 divergências em ~30 milhões de páginas. `AOC_MIRROR_WB=whole` volta à cópia
     inteira. Descartados no caminho: buffer textures lendo memória velha (usam o mirror), escrita por storage texel
     buffer sem devolução (nenhum `imageStore` nesses shaders), escrita da GPU por DMA acendendo o write-watch (teste
     isolado: não acende).
   - **Denormais:** a RTX 3050 informa `shaderDenormPreserveFloat32 = false`; o SPIR-V do Ryujinx carrega inteiros
     em variáveis float (ex.: o índice do laço do filtro do cubo começa como a constante float 2,8e-45). Não explicou
     o véu, mas é um risco real; no Deck (RADV) dá para pedir `DenormPreserve`.
3. **Desempenho na batalha.** No notebook (i5-11400H) a batalha fica em 30 fps com folga: `AOC_TRACE=sched` mostra a
   thread principal 51% dormindo (`SleepThread(1 ms)` à espera do próximo frame) e os núcleos virtuais ocupados 1,09
   de 3; o maior custo dela era o replay (`nvnQueueSubmitCommands`, 21%). O perfil do Deck agora liga
   `REPLAY_ASYNC` (host 21% → 1%, mesma imagem). **No Deck** (sessão 4, medição limpa; item 0): 24,3–24,6 fps,
   limitado pela CPU. Frentes, em ordem: (a) a sombra dos pools (~30 ms por frame na thread que submete; item 0);
   (b) os 20 % (~8 ms) da thread principal à espera de um núcleo virtual — ela só pode rodar no núcleo 0 (máscara 1):
   quem o ocupa e se o `rt_spin_gate` (cede depois de 50 µs, `AOC_SPIN_HANDOFF_US`; o spin de `main+0x17496a0` já
   passa por ele) e as preempções servem para 4 núcleos do host; (c) o `nvnSyncWait` (11,6 %, `exe+0x96ac0e`,
   `nvn_api_core.c:488`): o que ele espera (replay atrasado ou GPU); (d) o código do jogo em si (~27,6 ms por frame,
   1,7× o do notebook). E **shaders antecipados**: a entrada da batalha ainda
   trava 20 s com o cache frio (pipeline 13,6 s, tradução 4 s; 13,5 s no Deck). O repositório do dono `Deck Zelda/totk-recomp-main` (TotK no Deck) resolve
   isso com um pacote de todos os programas VS+FS dos arquivos do jogo (`tools/shader_pack.py`) e um warm-up uma vez
   (`tools/linux/warmup.sh`, todos os núcleos menos um, retomável) — fazer o equivalente com o `census_shaders.py` e
   o `shader_pairs.tsv` do nxnative, no formato de semente do runtime (`--prepare-shaders`). Lá também: memory guard
   do GTT (o Deck deles congelou duas vezes com o GTT cheio) e pools de imagens.
4. **Som do vídeo de abertura** (silêncio enquanto o VP9 toca; medido com `AOC_TRACE=audio`: rms 0,0000 durante os
   ~80 s do `movie/Movie001.webm`, música normal antes). O `.webm` **não tem faixa de áudio** (só `V_VP9`; os 97
   vídeos estão em `movie/` e `movie_logo/`) e o jogo não cria `movie::Decoder` de áudio; o som vem de um stream do
   motor de som do KTGL dentro dos RDB. Saída exatamente zero (nem efeitos) sugere que o motor espera um sinal de
   sincronia do player de vídeo (relógio/timestamps do nosso decodificador VP9 do host) — começar por aí.
5. **Fase 3 — shaders**: .NET 10 no WSL, tradutor Ryujinx 1.3.2 do Astral Chain (`tools/build_xlate.py`,
   `tools/xlate/`, `tools/vendor/ryujinx`) e extração KTGL (`nxnative dm/gfx/tools/shader_split.py`); `spirv-val`.
6. Correções de NVN do AoC (lista em `docs/plano.md`, Fase 3) quando houver imagem.
7. Jump table do `subsdk0+0x5da14` (superconjunto seguro) e funções gigantes no gerador (`musttail`), se o tempo de
   build incomodar (hoje ~48 min do zero; incremental leva 1–2 min).
8. DLC: feito na sessão 15 (`runtime/dlc.c`, `tools/extract_dlc.py`); falta jogar o conteúdo novo no Deck.

## 7. Armadilhas já encontradas

- **Caminhos com espaço** ("Age of Calamity"): valores de variável do ninja vão ao shell como texto; usar
  `shell_arg` (aspas do shell) em `tools/build.py`, nunca o escape `$ ` do ninja (corrigido: o 1º build falhava todo).
- **glibc**: o executável do WSL (glibc 2.44 no Arch) não roda no Deck; só o do `dist` (sniper, no máx. 2.29). A SDL3
  do sniper liga direto em ALSA, PulseAudio, X11, Wayland, xkbcommon e libdecor — o SteamOS tem; para testar o binário
  do `dist` no WSL foi preciso instalar `alsa-lib libpulse libxi libxrandr libxss libxtst fribidi libxkbcommon libdecor`.
- **Log do runtime**: `logs/aoc.log` só é gravado quando a saída do processo **não** é um arquivo (rodando pelo
  Steam); com `> arquivo` tudo vai para o arquivo redirecionado.
- **Ambiente vence `cfg_set`**: uma variável `AOC_*` no ambiente, mesmo vazia, ganha das mudanças do menu.
- **`timeout` não mata o `aoc`** (SIGTERM não encerra o jogo): usar `pkill -9 -x aoc`.
- **gdb no `aoc`**: `handle SIGSEGV nostop noprint pass` (o write-watch usa SIGSEGV). Pilha guest: `c->x[29]`/`x[30]`
  no frame `rt_svc` e a cadeia de frames lida de `/proc/<pid>/mem` (endereço guest = endereço host).
- **curl e o repositório da Valve**: o download de 1,2 GB do sniper cai por HTTP/2 (erro 92); usar `--http1.1 -C -`.
- **Git Bash → wsl**: aspas e `$` se perdem em `wsl.exe ... bash -c '...'` com scripts longos; gravar o script num
  arquivo e rodar com `wsl -d archlinux -- bash /mnt/c/...` pelo PowerShell. Caminhos `/tmp/...` passados pelo Git
  Bash viram `C:/.../Temp` (usar `MSYS_NO_PATHCONV=1`).
- **Escapes em heredoc**: `\b` num literal Python dentro de heredoc vira backspace; conferir com `grep -P '\x08'`.
- **Áudio do Deck no notebook**: o WASAPI ignora `SDL_AUDIO_DEVICE_SAMPLE_FRAMES` (período 480); com
  `SDL_AUDIO_DRIVER=directsound` o período pedido vale (1024, como no Deck). Sem isso o defeito de ritmo da sessão 22
  não aparece no PC.
- **Python no Windows**: o do sistema não tem `cryptography`; rodar `tools/make_build.py` e `tools/build.py` pelo
  Python do MSYS2 UCRT64, com `PYTHONIOENCODING=utf-8` (o `build.py` imprime setas Unicode).
- **O Deck não tem numpy**: `tools/audio_dump.py` roda no PC (traga o WAV para a pasta temporária).

- **hactool e BKTR**: para a seção BKTR do update, `--romfs=` é ignorado; só `--section1=` grava (o nível RomFS
  final). E o hactool só abre NCAs soltos, não dentro do NSP.
- **PowerShell**: `New-Item -Target` trata `[` `]` dos nomes dos NSPs como curinga (usar `mklink`); `.ps1` sem BOM é
  lido como ANSI no PowerShell 5.1 (manter os scripts só em ASCII); os nomes dos NSPs têm `꞉` (U+A789), que o
  hactool do Windows não abre (usar hardlinks com nomes ASCII).
- **Ambiente Linux do Cowork no PC** (o shell que o agente usa no dono): 2 núcleos, 3 GB, sem `sudo`; ler do disco
  D é rápido (~150 MB/s), **escrever é lento (~11 MB/s)** — nada de gravar GBs por ele; processos em segundo plano
  morrem ao fim de cada comando; comandos têm limite de 3 min. Compilar código C de terceiros lá foi bloqueado pelo
  classificador de segurança; ferramentas próprias em Python rodam.
- **git nas pastas montadas**: use `git -c safe.directory=$PWD ...` (não mexer no `safe.directory` global).
- **Token do GitHub**: nunca gravar em arquivo nem em `.git/config`; usar `-c http.extraHeader=...` só no comando e
  filtrar o valor da saída. O dono foi orientado a gerar um token novo, porque o atual apareceu na conversa.
- **DLCs e o save**: depois de um boot com os DLCs o save passa a registrar o conteúdo deles (itens, fases). Para
  testar sem mexer no save do dono, copiar o `profile/` e usar `--profile <cópia>`.
- **Probe de serviços**: `--probe-services` falha em 75 checagens herdadas do Astral Chain (overrides que o AoC não
  importa); não é regressão. `--probe-fs` passa inteiro.
- **Chaves**: `prod.keys`/`title.keys` são lidos pelas ferramentas; valores nunca aparecem em saída, log ou commit.
  `tools/extract.py hactool-home` grava cópias só em `build/v130/tmp/` (ignorado) e o merge apaga ao terminar.
- **WSL e `/mnt/d`**: compilar sobre o disco do Windows é lento; o build usa `~/aoc-build`.
- **Funções gigantes**: a -O0 a de 3 MB passou de 7 GB de RAM e morreu — não é saída; as flags em
  `tools/build.py` (`BIG_EXTRA`) cortam ~40 % do tempo a -O1. O ninja limita quantas rodam juntas pela RAM.
- **Endereços do nxnative** só valem para estes build IDs; o nxnative é ARM64 nativo, então os patches dele
  (`patches.py`) precisam virar patches do lifter (`recomp/patches.py`), não cópia.
- **Uma instância só**: um `aoc.exe` esquecido faz o próximo sair com código 1 logo depois de carregar os shaders.
  `TaskStop` de um comando em segundo plano mata o shell pai, mas um `bash script.sh` filho continua relançando o
  jogo — procurar com `ps -ef | grep <script>` e matar.
- **MSYS2 pelo PowerShell**: `$env:MSYSTEM="UCRT64"; $env:CHERE_INVOKING="1"; & C:\msys64\usr\bin\bash.exe -lc "..."`.
  O `ninja` do Windows não usa shell: `tools/build.py` escreve aspas duplas e não usa `rm` quando `os.name == "nt"`.
- **RAM no notebook**: o WSL segura memória; `wsl --shutdown` antes do build do guest no Windows.
- **Travada intermitente**: o gravador de estado (`runtime/diag.c`; `AOC_HANG_SECS`, padrão 10 s) registra o estado
  de cada thread; a entrada da batalha com cache frio passa de 6 s sem present e aparece no log sem ser travada (só
  tradução/pipelines). Tela preta com o jogo apresentando: `AOC_BLACK_SECS` (15 s; as cargas mostram 5–6 s de
  preto). Ler com `python tools/diag_view.py`.
- **Sessão do Windows bloqueada** (tela de bloqueio, `LogonUI.exe` rodando): o jogo cai para ~21 fps com uma
  engasgada de ~350 ms por segundo em qualquer configuração. Não medir fps assim.
- **`pipeline-keys.bin`**: "has another format or version; it is rewritten" em todo boot era defeito (sessão 13), não
  aviso inofensivo. Depois da correção a linha só pode aparecer uma vez, se o formato mudar de verdade.
- **Núcleo virtual preso por thread de mesma prioridade** (sessão 12, parte 4): uma worker que gira em código do
  jogo sem SVC (`main+0xfdff0c`) segurava o núcleo 0 e a principal (máscara 1) nunca rodava, com os núcleos 1 e 2
  livres: tela preta numa cinemática. `core_rebalance` (`runtime/kernel.c`) migra o dono para o núcleo livre. Falta
  o dono confirmar na cinemática e refazer o binário do Deck (`dist`). No relatório, olhar `core owners`,
  a máscara de cada thread e o contador de migrações (`tools/diag_view.py` faz essa leitura).
- **Endereços de pool mudam entre execuções** (às vezes): conferir em `passes.txt` antes de usar `AOC_DUMP_BUF`.
- **Símbolos do SDK**: `sdk+0x...` vira nome pela tabela de exports do NSO (`recomp/nso.py`), e uma chamada de PLT do
  `main` (adrp/ldr x16/x17) pelo `JUMP_SLOT` do GOT — script de uma página, ver o histórico da sessão 3.
