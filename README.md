# AoC Recomp

<a href="https://recomplauncher.com/game/excuuuuse-me-princess"><picture><source media="(prefers-color-scheme: dark)" srcset="https://recomplauncher.com/assets/press/launcher/badge-light.svg"><img alt="Get it on RecompLauncher" src="https://recomplauncher.com/assets/press/launcher/badge-dark.svg" height="48"></picture></a>

**[Português](#português)** · **[English](#english)**

## Português

*Hyrule Warriors: Age of Calamity* (Nintendo Switch, update 1.3.0) recompilado estaticamente para um programa nativo
x86-64 com Vulkan, para PC (Windows e Linux) e **Steam Deck**. Sem emulador: o código do jogo vira C antes de jogar.

Desde a sessão de 29/11/2026 o projeto usa como base o **[AgeOfCalamityRecomp](https://github.com/eliasm4r/AgeOfCalamityRecomp)**,
que começou da nossa 0.1.5 e trouxe **60 fps** (120/144/240 experimentais), **ultrawide**, resolução até **4K**,
**FSR 3.1**, **co-op** com dois controles, o instalador novo e várias otimizações. Por cima dele, este repositório
mantém o **menu em português do Brasil**, o dump fora do repositório (`tools/dump_paths.py`) e as próprias correções. A AoC Recomp e o
AgeOfCalamityRecomp são projetos separados: o crédito por tudo o que veio de lá é do **eliasm4r**.

> [!IMPORTANT]
> **Nenhum arquivo do jogo está incluído.** É preciso ter a sua própria cópia, extraída do seu próprio console: base,
> update **1.3.0** e, se tiver, os DLCs, mais o `prod.keys` do console. O jogo é montado a partir dos seus arquivos, na
> sua máquina; o resultado é só para uso próprio.

**Para jogar:** baixe o `AoC-Recomp-<versão>-Windows.zip` (ou `-Linux.tar.gz`) da página *Releases*, abra o
**`AoC Recomp Setup.exe`** (ou `sh setup.sh`), escolha a pasta com os NSPs e o `prod.keys` e aperte
**Build**. Passo a passo, Steam Deck, controles e perguntas frequentes: **[GUIA.md](GUIA.md)**.

**Já jogava a AoC Recomp 0.1.x?** Saves, configurações (`aoc.ini` vira `settings.ini`) e mods vêm junto: no PC, botão
**Import from AoC Recomp 0.1.x...** do instalador; no Deck, `python3 tools/migrate_from_aoc.py --from <pasta antiga>
--move-romfs` dentro da pasta nova. Detalhes em [GUIA.md](GUIA.md#vindo-da-aoc-recomp-01x).

**Achou um problema?** No instalador, **Report a problem...** gera o relatório (logs e dados do PC, nada do jogo) e abre
o formulário em <https://github.com/Azzulin/EXCUUUUSE-ME-PRINCESS-/issues>. No Deck: `./logs.sh bundle`.

## English

*Hyrule Warriors: Age of Calamity* (Nintendo Switch, update 1.3.0) statically recompiled into a native x86-64 program
with Vulkan, for PC (Windows and Linux) and the **Steam Deck**. No emulator: the game's code becomes C before you play.

Since 2026-11-29 this project is built on **[AgeOfCalamityRecomp](https://github.com/eliasm4r/AgeOfCalamityRecomp)**,
which started from our 0.1.5 and brought **60 fps** (120/144/240 experimental), **ultrawide**, resolutions up to
**4K**, **FSR 3.1**, two-player **co-op**, the new setup and many optimisations. On top of it, this repository keeps a
**Brazilian Portuguese menu**, the dump outside the repository (`tools/dump_paths.py`) and its own fixes. AoC Recomp and
AgeOfCalamityRecomp are separate projects: the credit for everything that came from there goes to **eliasm4r**.

> [!IMPORTANT]
> **No game files are included.** You need your own copy, dumped from your own console: base game, update **1.3.0**
> and, if you have them, the DLCs, plus the console's `prod.keys`. The game is built from your files on your machine;
> the result is for your own use only.

**To play:** download `AoC-Recomp-<version>-Windows.zip` (or `-Linux.tar.gz`) from *Releases*, start
**`AoC Recomp Setup.exe`** (or `sh setup.sh`), pick the folder with your NSPs and `prod.keys` and press
**Build**. Step by step, Steam Deck, controls and FAQ: **[GUIDE.md](GUIDE.md)**.

**Played AoC Recomp 0.1.x?** Saves, settings (`aoc.ini` becomes `settings.ini`) and mods come along: on a PC, the
setup's **Import from AoC Recomp 0.1.x...** button; on the Deck, `python3 tools/migrate_from_aoc.py --from <old folder>
--move-romfs` inside the new folder. Details in [GUIDE.md](GUIDE.md#coming-from-aoc-recomp-01x).

**Found a problem?** In the setup, **Report a problem...** makes the report (logs and PC details, nothing of the game)
and opens the form at <https://github.com/Azzulin/EXCUUUUSE-ME-PRINCESS-/issues>. On the Deck: `./logs.sh bundle`.

## Para desenvolver

O código ARM64 do jogo é traduzido para C e compilado com Clang; o runtime faz o papel do sistema do Switch e
reimplementa a API gráfica NVN sobre Vulkan. Como o código está organizado e os fatos medidos no jogo:
[docs/NOTES.md](docs/NOTES.md) (da base, em inglês); como compilar à mão e as regras de contribuição:
[CONTRIBUTING.md](CONTRIBUTING.md). Quem continua o trabalho (pessoa ou agente) começa por
[docs/handover.md](docs/handover.md) e [AGENTS.md](AGENTS.md); o histórico de cada sessão está em
[docs/historico.md](docs/historico.md).

1. `git clone https://github.com/Azzulin/EXCUUUUSE-ME-PRINCESS-.git`
2. Ponha os NSPs (base, update 1.3.0, DLCs) e o `prod.keys` em `Game Files/` na raiz (ignorada pelo git), ou copie
   `config.example.toml` para `config.local.toml` e aponte para onde eles já moram (o `prod.keys` também é achado
   numa pasta `Keys` ao lado da dos NSPs).
3. No WSL ou no Linux: `python3 tools/build.py --work ~/acr-build gen guest host` (executável de desenvolvimento) ou
   `... dist` (pasta do Steam Deck em `dist/steamdeck`). Ou pelo instalador: `setup.bat` / `sh setup.sh`.

A base é acompanhada pelo remoto `acr` (`git fetch acr && git merge acr/main`).

## Licença / License

[GPL-3.0 ou posterior](LICENSE) (até a 0.1.6 era MIT), com permissão adicional para a biblioteca DLSS da NVIDIA;
código de terceiros mantém a própria licença ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). A licença não
concede nada sobre o jogo. Projeto de fã, independente e sem fins comerciais, sem afiliação com a Nintendo ou a Koei
Tecmo. *Hyrule Warriors*, *The Legend of Zelda* e *Nintendo Switch* são marcas dos seus respectivos donos.
