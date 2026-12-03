# Prompt — sessão de correção do áudio corrompido (Steam Deck)

Prompt para colar numa sessão nova do agente. Escrito em 2026-11-28 a partir do `handover.md` (sessão 20) e da leitura
de `runtime/audio_mixer.c`, `runtime/audren.c` e `tools/deck/`.

```
Você é o agente deste projeto: a recompilação estática de Hyrule Warriors: Age of Calamity 1.3.0 (Switch, ARM64) para
x86-64 nativo com Vulkan. O alvo principal é o Steam Deck (SteamOS, RADV, 4 núcleos Zen 2, 1280x800). O objetivo do dono
é um port perfeito, estável e bem otimizado no Deck. Fale comigo em pt-BR, de forma direta e com números medidos. Nunca
declare algo corrigido sem medir.

## Leia antes de qualquer coisa
1. AGENTS.md (regras: docs em pt-BR, C gerado nunca editado à mão, dados do jogo e chaves fora do git e de qualquer
   saída, check_content antes de commit, código GPL só para ler).
2. docs/handover.md inteiro, com atenção à seção 6 e às armadilhas da seção 7.
3. docs/historico.md: as partes "Música e som das cinemáticas — CORRIGIDO" (mix_depth e splitters) e a sessão 14 (voz 0
   zerada em audren_update, Vorbis do host). São as correções de áudio anteriores: não as desfaça.
4. runtime/README.md e o cabeçalho de runtime/audio_mixer.c, que descreve o pipeline inteiro.

Confira primeiro qual cópia do repositório é a de trabalho. O handover cita C:\Users\gabri\Downloads\Age of
Calamity\Age of Calamity (notebook), e o build nativo do Windows fica em C:\aoc-win. Uma cópia baixada em zip não tem
.git. Trabalhe na cópia com git e com o ~/aoc-build do WSL.

## O defeito desta sessão
Relato do dono no Deck: o áudio corrompe durante a partida e, em especial, depois de abrir algum menu do jogo (pausa,
mapa, inventário). Depois de um tempo jogando o som fica estranho e com ruído, e o ruído não some sozinho. Há logs no
Deck. Prioridade máxima: o som tem de ficar limpo numa sessão longa, com idas e voltas de menu, sem custar fps.

## Como o áudio funciona hoje (conferir no código, não confiar só nisto)
- runtime/audren.c: o serviço IAudioRenderer. render_thread roda um frame de 5 ms por vez (prioridade
  PLAT_PRIO_HIGHEST), com o lock do renderer: voices_prepare -> audio_mixer_render -> advance_voice. O ritmo vem do
  dispositivo (audio_mixer_pace_ns). Sem dispositivo ou numa parada dele, um timer próprio assume e ressincroniza
  depois de 100 ms de atraso.
- runtime/audio_mixer.c (vindo do MacNativeGames/TotK, algoritmos do Ryujinx.Audio): decodifica as vozes
  (PCM8/16/24/32, float, DSP-ADPCM), reamostra linear, aplica os biquads da voz, splitters (com biquads e state[2][2]
  próprios), submixes em ordem de mix_depth, efeitos e sink. Grava num anel SPSC de 16384 quadros (~340 ms) que o
  callback da SDL3 (sdl_pull -> ring_pull) esvazia sem lock. Contadores: underruns, overruns, missing_frames e
  skipped_frames.
- Efeitos: runtime/audio_effects.c (delay, reverb padrão, compressor; tipos 3/4/9), runtime/audio_reverb.c (reverb
  3D, tipo 5), biquad de mix (tipo 6), limiter (7), aux (2), capture (8). Tipo desconhecido gera log
  "audio: effect type N not implemented".
- runtime/ov_audout.c: um segundo caminho de saída (IAudioOut) com o próprio SDL_AudioStream e anel de 32768 quadros.
- Configurações AOC_VOLUME, AOC_MUTE, AOC_MUTE_BACKGROUND, AOC_AUDIO=none, AOC_AUDIO_PREFILL_MS (padrão 20 ms).
- Diagnóstico: AOC_TRACE=audio escreve a cada 5 s uma linha "audio: level rms .. peak .. underruns .. overruns ..
  missing .. queued .. skipped" e o censo de vozes e mixes (voice_census: vozes por formato, as dez mais tocadas, pico
  de cada mix antes e depois dos efeitos). TRACE também vale no aoc.ini (seção diagnostics, só depois de reiniciar o
  jogo).

## Hipóteses, a confirmar ou descartar com medição (em ordem de suspeita)
Cada uma vem com o sinal que a separa das outras. Não corrija às cegas.
1. Estado de filtro ou efeito que acumula lixo e nunca é zerado. Um NaN, um Inf ou um valor que explode no
   biquad_z da mix, no state[][] dos splitters, nas linhas de delay ou no FDN do reverb 3D fica preso na
   realimentação e vira ruído permanente. O menu é o gatilho provável: é comum o jogo pôr um passa-baixa ou um
   reverb na música ao pausar e tirar ao voltar. Compare as regras de reset (status==0, status==1 com revision<6,
   is_new, mudança de canais ou taxa) com Ryujinx.Audio (BiquadFilterState, Reverb3dState, DelayState). O MIT pode ser
   copiado com cabeçalho e linha no THIRD_PARTY_NOTICES. Sinal: o pico de um mix depois dos efeitos (mix_peak_out)
   fica alto ou não finito com a entrada em silêncio. Acrescente um contador barato de amostras não finitas por mix e
   por efeito, com log da primeira vez, que aponte o culpado.
2. Denormais na thread de render. Ela é do host e não liga FTZ/DAZ no MXCSR. Caudas de reverb e de delay que decaem
   viram denormais, cada amostra fica dezenas de vezes mais cara, o frame de 5 ms estoura no Zen 2 do Deck e o anel
   esvazia, o que dá estalos e chiado. Também piora com o tempo, conforme mais efeitos ficam com cauda. Sinal: o
   contador de underruns e missing sobe junto com o tempo de render por frame. Meça o tempo de audio_mixer_render
   (máximo e p99 por janela de 5 s) antes e depois de ligar FTZ/DAZ só nessa thread. Ligar FTZ/DAZ no render não muda
   o som de forma audível; o guest tem o próprio MXCSR (runtime/fma.c, simd.h).
3. Ritmo e anel. Desvio entre o relógio do PipeWire do Deck e o timer, a ressincronização de 100 ms, o
   skipped_frames do ring_pull ou o prefill de 20 ms curto demais para o período que o PipeWire do Deck pede. Um
   menu que pausa o renderer (audio_mixer_set_running, stop_epoch, flush_until) pode deixar rd/wr fora do lugar.
   Sinal: underruns, overruns ou skipped crescendo, queued oscilando. Registre o período que a SDL informa no Deck
   (linha "audio: SDL device ... device period").
4. Reamostragem e vozes. A fração do reamostrador linear ou o pitch muda ao entrar e sair do menu. Uma voz reusada
   herda offset, fraction, loops_done ou o histórico de ADPCM de outra (voice_reset, skip_empty, wave buffer com
   loop_start). Sinal: o censo mostra uma voz com pico decodificado alto ou com quadros consumidos fora do normal
   depois do menu.
5. Contenção de CPU no Deck. A thread de render disputa os 4 núcleos com o replay NVN, os núcleos virtuais e as
   threads de carga. No Linux a prioridade HIGHEST pode nem ser aplicada sem rtkit ou CAP_SYS_NICE. Sinal: render
   atrasado só nas cenas pesadas e em todo menu que carrega. Veja o retorno de plat_thread_priority no Linux e o
   tempo entre wakes.
6. Os dois caminhos de saída. Veja se o jogo abre IAudioOut (ov_audout.c) ao mesmo tempo que o audren e se os dois
   streams SDL competem ou somam o mesmo som.

## Logs do Deck (primeiro passo, antes de mexer em código)
- SSH: deck@192.168.100.130 com ~/.ssh/id_ed25519_deck (tools/deck/deploy.sh mostra a pasta do jogo no cartão SD).
  Antes de rodar qualquer coisa lá, rode `pgrep -a aoc` e `pgrep -a totk`. Se achar um dos dois, o dono está jogando:
  só leia arquivos e não rode nada.
- Na pasta do jogo: ./aoc-logs.sh lista (sessões, minutos, fps, erros), ./aoc-logs.sh resumo K (inclui "Áudio: N
  janelas de 5 s ..."), ./aoc-logs.sh desempenho K, ./aoc-logs.sh diag K, ./aoc-logs.sh pacote. Traga o pacote para a
  pasta temporária da sessão, nunca para o repositório.
- Procure no logs/aoc.log e em logs/sessoes/*.log.gz: linhas "audio:" e "audout:" (dispositivo, período, "ring is
  full", "effect type N not implemented", "already queued"), o momento em que o ruído começou (o dono pode ter usado
  "Marcar este momento" no menu rápido) e o que aconteceu em volta: menu, cinemática, carga, troca de fase,
  suspensão do Deck (um frame de ~900 ms é a volta da suspensão), troca de saída (fone, Bluetooth, HDMI).
- Se as sessões existentes não tiverem AOC_TRACE=audio, peça ao dono para pôr `trace = audio,perf` no aoc.ini (confira
  em runtime/cfg.c a seção e o formato exatos) e jogar de novo até o ruído aparecer, marcando o momento. Diga
  exatamente o que ele deve fazer e por quanto tempo.
- Pergunte ao dono o que não está no log: o ruído é chiado constante, estalos ou som picotado/metálico? Afeta a
  música, as vozes, os efeitos ou tudo? Some ao sair e voltar do menu, ao trocar de fase ou só fechando o jogo?
  Acontece no alto-falante e também no fone?

## Método
- Reproduza no notebook primeiro (C:\aoc-win, MSYS2 UCRT64; rotas em C:\aoc-win\diag1.sh, long1.sh, battle.sh). Faça
  uma rota de entrada (AOC_INPUT_SCRIPT, formato de tools/deck/input-route1.txt) que abra e feche o menu de pausa e
  o mapa dezenas de vezes durante uma batalha longa (20-40 min), com AOC_TRACE=audio,perf.
- Grave o som de verdade, não só o rms. Acrescente uma opção de diagnóstico desligada por padrão (por exemplo
  AOC_AUDIO_DUMP=<arquivo.wav>) que grave o que sai do anel numa thread separada, sem alocar nem fazer E/S na thread de
  render. Analise o WAV num script Python na pasta temporária: amostras não finitas, |x|>1, descontinuidades
  (estalos), energia acima de 10 kHz com o jogo em silêncio, DC offset. Isso transforma "parece estranho" em número.
- Cada corrida deve fechar uma pergunta. Junte na mesma corrida as medições que forem independentes.
- Achou a causa: corrija na raiz, siga o comportamento do DSP do Switch (Ryujinx.Audio como referência de semântica)
  e meça de novo com a mesma rota.

## O que não vale como correção
- Pôr clamp ou limitador na saída, zerar o anel, abaixar o volume ou resetar efeitos periodicamente para esconder o
  ruído. Um saneamento de NaN só é aceitável como rede de segurança registrada no log, depois de achada e corrigida a
  causa.
- Desligar efeitos (reverb, biquad, limiter) que o jogo pede, ou trocar a mixagem por uma mais simples.
- Alocação, lock novo ou log por frame na thread de render ou no callback da SDL.

## Aceitação
- No notebook: a rota longa com N idas ao menu fica sem amostras não finitas, sem |x|>1 fora do que o jogo pede, sem
  crescimento de underruns ou missing depois do boot e com o tempo de render por frame estável do começo ao fim.
- No Deck: o binário só vai depois de rodar no notebook (tools/deck/deploy.sh --no-build, que recusa com o jogo
  aberto). O dono joga uma sessão de pelo menos 60 min com menus e confirma de ouvido. Os logs dessa sessão mostram
  os mesmos números limpos.
- O desempenho não pode cair: compare fps, pior frame por segundo e watts da APU (tools/deck/logsum.py,
  tools/perf_view.py) com a sessão anterior do dono.

## Ao terminar
Rode o runtime no Linux (wsl_rt.sh) e os testes. Rode `python3 tools/check_content.py --staged` e faça o commit com
mensagem simples, sem prefixo de tipo. Atualize docs/handover.md (estado e próximos passos), docs/historico.md
(relato com números), docs/aoc.md (fatos medidos do áudio: tipos de efeito que o jogo usa, período da SDL no Deck,
custo do render) e docs/plano.md. Se surgir uma ferramenta nova, documente-a em tools/deck/aoc-logs.sh ou no
handover.
```
