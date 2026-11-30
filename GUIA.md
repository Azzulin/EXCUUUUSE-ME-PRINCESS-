# AoC Recomp — guia do jogador

*Hyrule Warriors: Age of Calamity* rodando nativo no PC e no Steam Deck. [English version: GUIDE.md](GUIDE.md)

Uma recompilação estática do jogo de Nintendo Switch: o código ARM64 dele é traduzido para C antes de jogar e vira um
programa de PC de verdade, com os gráficos refeitos em Vulkan. Sem emulador, com resoluções mais nítidas, teclado,
mouse e controles modernos. Desde o fim de novembro de 2026 este projeto usa como base o
[AgeOfCalamityRecomp](https://github.com/eliasm4r/AgeOfCalamityRecomp), que começou da AoC Recomp 0.1.5 e foi muito
além dela; este repositório acompanha a base e acrescenta o menu em português e correções próprias.

> [!IMPORTANT]
> **Nenhum arquivo do jogo vem incluído.** É preciso ter a sua própria cópia, extraída do seu Switch: o jogo base, o
> **update 1.3.0** e, se tiver, os DLCs, além do `prod.keys` do seu console. O instalador monta o jogo a partir desses
> arquivos no seu PC. **Só o update 1.3.0 funciona** (v327680); outros updates são recusados.

**Conteúdo:** [O que ele faz](#o-que-ele-faz) · [Instalar](#instalar) · [Vindo da AoC Recomp 0.1.x](#vindo-da-aoc-recomp-01x) ·
[Steam Deck](#steam-deck) · [Controles](#controles) · [Perguntas](#perguntas) · [Relatar um problema](#relatar-um-problema)

## O que ele faz

- **Código nativo, sem emulação**: cerca de 101 mil funções do jogo traduzidas para C e compiladas para x86-64.
- **Renderizador Vulkan**: o NVN, a API gráfica do Switch, refeito sobre Vulkan, com os shaders traduzidos uma vez e
  guardados.
- **30 ou 60 fps** na velocidade certa (Taxa de quadros, no menu rápido ou no menu completo, vale na hora); 120, 144 e
  240 fps são experimentais.
- **Imagem mais nítida**: resolução do jogo até 3840x2160 (ou 5120x1440 em 32:9), cena 3D até 200 % de 1080p,
  ampliação FSR 1, NVIDIA DLSS / DLAA em placas RTX (Windows) e AMD FSR 3.1 nas outras placas e no Deck, filtragem
  anisotrópica, qualidade de sombras, ajustes de cor e HDR.
- **Ultrawide**: 21:9 e 32:9 alargam a visão 3D, com o HUD e os menus em 16:9 no centro.
- **Perfil do Steam Deck**: detectado sozinho (tela cheia 1280x800, modo portátil, menu rápido no **L3+R3**).
- **Teclado e mouse**, **controles de Xbox, PlayStation e Switch**, todas as teclas e botões remapeáveis, ícones de
  botão de Xbox ou PlayStation, vibração, giroscópio e **co-op para dois jogadores** com um segundo controle.
- **Os quatro DLCs**, montados dos seus próprios arquivos.
- **Menu de opções no F1** (português do Brasil, inglês e francês; russo e chinês simplificado em parte) e
  **sobreposição de desempenho no F10**.
- **Relatório de problemas embutido**: um botão gera um zip com os logs e os dados do seu PC, nada do jogo.

## Instalar

1. Baixe **`AgeOfCalamityRecomp-<versão>-Windows.zip`** (ou **`-Linux.tar.gz`**) da
   [última release](https://github.com/Azzulin/EXCUUUUSE-ME-PRINCESS-/releases/latest) e extraia em qualquer lugar (no
   Linux, onde o jogo vai morar).
2. Abra o **`AgeOfCalamityRecomp Setup.exe`** (no Linux, `sh setup.sh`; precisa do `python3-tk`, ou `tk` no Arch e no
   SteamOS).
3. Na janela do instalador:
   - no Windows, escolha onde instalar o jogo (cerca de 26 GB; `%LOCALAPPDATA%\AgeOfCalamityRecomp` por padrão);
   - escolha com **Browse...** a pasta com os arquivos do jogo (NSP, XCI, NSZ ou XCZ) e o `prod.keys`. Um visto ao lado
     do jogo base, do update 1.3.0 e do `prod.keys` quer dizer que foram achados (DLCs são opcionais). Os arquivos podem
     ter qualquer nome e a pasta pode ter outros jogos: cada pacote é reconhecido pelo conteúdo. Se os arquivos estão
     em lugares diferentes, escolha **I choose each file on its own**;
   - marque **Windows (this PC)**, **Steam Deck / Linux** ou os dois;
   - aperte **Build**. A primeira vez leva **20 a 30 minutos**; **Show details** mostra o log inteiro.
4. Aperte **Play**. Depois, abra o jogo pelo atalho **AgeOfCalamityRecomp**. As configurações ficam no próprio jogo:
   **F1**, ou Menos + Mais no controle.

O instalador baixa as ferramentas gratuitas de que precisa (cerca de 2 GB: um compilador e, no Windows, um Linux WSL
privado para a versão do Steam Deck). No SteamOS, no Bazzite e em outros sistemas Fedora Atomic, ele as põe num
contêiner distrobox (`acr-build`).

> [!TIP]
> **O Windows diz que "protegeu o computador"?** O instalador não é assinado: *Mais informações* e depois *Executar
> assim mesmo*. Se o Controle Inteligente de Aplicativos recusar, abra a pasta `python` e use o
> **`Setup (if blocked).exe`**.
>
> **"WSL is not installed"?** Só a versão do Steam Deck precisa dele. Responda **Yes**, aceite o pedido de
> administrador, reinicie o PC e aperte **Build** de novo: ele continua de onde parou.

**Atualizar:** extraia o zip novo em qualquer lugar, abra o instalador, mantenha a mesma pasta de instalação e aperte
**Update**: os NSPs e o `prod.keys` não são pedidos de novo. Saves e configurações (`dist/*/profile`,
`dist/*/settings.ini`) nunca são sobrescritos.

**Requisitos:** Windows 10 (2004 ou mais novo) ou 11, ou Linux 64 bits com `python3`; 8 GB de RAM (16 GB
recomendados); placa de vídeo com Vulkan 1.3; cerca de 46 GB livres na primeira geração e 26 GB depois; internet só na
primeira geração.

## Vindo da AoC Recomp 0.1.x

Até a 0.1.6 o projeto tinha outro launcher (`AoC-Launcher.exe` / `aoc-launcher`) e guardava o jogo em
`dist/aoc-windows` ou `dist/aoc-deck`, com as configurações no `aoc.ini`. Agora o jogo fica em `dist/windows` ou
`dist/steamdeck` dentro da pasta de instalação, e as configurações no `settings.ini`. Os saves são os mesmos arquivos e
vêm como estão.

- **No PC:** gere o jogo com o instalador novo e aperte **Import from AoC Recomp 0.1.x...** na janela dele. Escolha a
  pasta antiga (a que tem o `aoc.exe`, ou o pacote antigo com `dist\aoc-windows`). Saves, configurações e mods são
  copiados para o jogo novo; a pasta antiga fica como estava e pode ser apagada depois que você jogar.
- **No Steam Deck:** copie a pasta `steamdeck` nova para o lado da pasta `aoc-deck` antiga e, no Konsole, dentro da
  pasta nova:

  ```
  python3 tools/migrate_from_aoc.py --from /run/media/mmcblk0p1/Games/aoc-deck --move-romfs
  sh install-shortcut.sh
  ```

  Ponha o seu caminho depois de `--from`. O `--move-romfs` move o `romfs.bin` de 10,9 GiB da pasta antiga em vez de
  copiar (mesmo cartão SD); `--dry-run` mostra o que seria feito sem fazer. Depois troque o atalho antigo da Steam pelo
  novo.
- Se você pôs `vk_recorder = 0` e `crumb_draws = 1` por causa do crash do Daruk (issues #17, #23, #26): essas duas
  linhas ficam de fora de propósito. O crash foi corrigido, e o `crumb_draws` deixa a GPU bem mais lenta.
- Atualizar no lugar também funciona: se a pasta do jogo só tem o `aoc.ini`, o jogo copia as configurações dele para o
  `settings.ini` sozinho na primeira vez.
- Um save de **Switch** com update mais novo (1.4.x) não abre no jogo 1.3.0 (issue #24).

## Steam Deck

O Deck não compila nada: ele recebe a pasta gerada no PC.

1. Na primeira vez, marque **Include the game data** no instalador para os dados do jogo (10,9 GiB) irem na pasta (não
   precisa se você mover de uma pasta da AoC Recomp 0.1.x, acima).
2. Copie a pasta `dist/steamdeck` inteira para o Deck (pendrive, cartão SD, rede ou `scp`).
3. No Deck, no **Modo Desktop**, abra um terminal na pasta e rode `sh install-shortcut.sh` uma vez.
4. Na Steam: *Jogos*, *Adicionar jogo não Steam*, marque **Hyrule Warriors: Age of Calamity** e adicione.

Segure **L3+R3** para o menu rápido (taxa de quadros, modo do console, sobreposição); **Menos + Mais** abre o menu
completo. No Deck o jogo começa a 30 fps no modo portátil, o mais leve; 60 fps fica no menu rápido.

## Controles

Todas as teclas mudam na aba **Controles** do menu de opções (**F1**). As teclas seguem a posição (`W A S D` fica no
mesmo lugar num teclado AZERTY).

| Botão do Switch | Teclado e mouse | Controle (Xbox) |
|---|---|---|
| Analógico esquerdo | <kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd> | Analógico esquerdo |
| Analógico direito (câmera) | Mouse, ou setas | Analógico direito |
| Y | <kbd>Clique esquerdo</kbd> ou <kbd>L</kbd> | <kbd>X</kbd> |
| X | <kbd>Espaço</kbd> ou <kbd>I</kbd> | <kbd>Y</kbd> |
| A | <kbd>E</kbd> ou <kbd>K</kbd> | <kbd>B</kbd> |
| B | <kbd>Shift esquerdo</kbd> ou <kbd>J</kbd> | <kbd>A</kbd> |
| ZL / ZR | <kbd>Clique direito</kbd> ou <kbd>Z</kbd> / <kbd>F</kbd> ou <kbd>X</kbd> | <kbd>LT</kbd> / <kbd>RT</kbd> |
| L / R | <kbd>Q</kbd> / <kbd>R</kbd> | <kbd>LB</kbd> / <kbd>RB</kbd> |
| Clique dos analógicos | <kbd>Ctrl esquerdo</kbd> / <kbd>C</kbd> | <kbd>L3</kbd> / <kbd>R3</kbd> |
| Direcional | <kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> <kbd>4</kbd> | Direcional |
| + / - | <kbd>Tab</kbd> / <kbd>M</kbd> | <kbd>Start</kbd> / <kbd>Back</kbd> |

<kbd>F1</kbd> ou <kbd>Esc</kbd>: menu de opções · <kbd>F8</kbd>: marca o momento nos logs · <kbd>F10</kbd>:
sobreposição de desempenho · <kbd>F11</kbd>: tela cheia.

**Dois jogadores:** conecte um segundo controle e aperte o analógico esquerdo no mapa de Hyrule (**Two players**).

## Perguntas

**Onde consigo o jogo?** No seu próprio Switch, com a sua cópia. Este projeto não fornece arquivos do jogo nem chaves
e não ajuda a achá-los.

**Por que o instalador monta o jogo em vez de distribuí-lo pronto?** O programa final é feito do código do jogo, que
pertence aos donos dele. O pacote traz só o código deste projeto e transforma os seus arquivos no jogo no seu PC. Não
compartilhe as pastas que ele gera.

**Posso trazer o save de um Switch ou de um emulador?** O jogo guarda o save inteiro num arquivo, `svdt`, em
`dist/<plataforma>/profile/save/<pasta>/svdt`. Abra o jogo uma vez, feche, copie o seu `svdt` antigo por cima e abra
de novo; guarde uma cópia dos dois antes. Use um save do update 1.3.0 ou anterior.

**DLSS / FSR 3.1 aparece cinza.** O NVIDIA DLSS precisa de uma placa RTX e do `nvngx_dlss.dll` ao lado do
`AgeOfCalamityRecomp.exe` (a geração do Windows baixa). Ou mude o **Ampliador** para Automático ou AMD FSR 3.1.

**A primeira batalha engasga.** Os shaders são traduzidos na primeira vez que aparecem e depois ficam guardados. Um
antivírus que examina cada arquivo também deixa a primeira abertura lenta: ponha a pasta de instalação nas exceções.

**É um emulador?** Não. As instruções ARM64 do jogo são traduzidas para C uma vez, na geração, e compiladas num
programa normal. Só o console por baixo (serviços do sistema, API gráfica, áudio, controles, armazenamento) é
recriado.

## Relatar um problema

Na janela do instalador, aperte **Report a problem...**: ele gera `AgeOfCalamityRecomp-report.zip` (logs e dados do
seu PC, nada do jogo, com o seu nome de usuário trocado por `user`) e abre o
[formulário de issue](https://github.com/Azzulin/EXCUUUUSE-ME-PRINCESS-/issues). Aperte <kbd>F8</kbd> quando vir um
defeito, para os logs marcarem o momento. No Steam Deck, `./logs.sh bundle` gera o arquivo. Nunca anexe arquivos do
jogo, `prod.keys` ou saves.

## Créditos e licença

Construído sobre o [AgeOfCalamityRecomp](https://github.com/eliasm4r/AgeOfCalamityRecomp) (eliasm4r), que começou da
AoC Recomp 0.1.5. O runtime e o lifter vêm do [Astral Chain Recomp](https://github.com/captainj-sparrow/astral-chain-pc-recomp),
do [TotK Recomp](https://github.com/valentderah/totk-pc-recomp) e do [LAS Recomp](https://github.com/peiikai/LASRecomp);
o conhecimento do jogo vem do [nxnative](https://github.com/seedds/nxnative) e do
[MacNativeGames](https://github.com/ly05010419/MacNativeGames); os shaders são traduzidos pelo tradutor do
[Ryujinx](https://github.com/Ryubing). Código de terceiros: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Projeto de fã, independente, sem afiliação nem aval da Nintendo ou da Koei Tecmo. *Hyrule Warriors*, *The Legend of
Zelda* e *Nintendo Switch* são marcas dos respectivos donos. Licença [GPL-3.0 ou posterior](LICENSE) (até a 0.1.6 o
projeto era MIT), com permissão adicional para usar a biblioteca DLSS da NVIDIA.
