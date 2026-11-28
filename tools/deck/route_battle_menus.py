#!/usr/bin/env python3
"""Gera uma rota de entrada (AOC_INPUT_SCRIPT) para sessões longas de batalha com idas ao menu: a rota até a primeira
batalha (tools/deck/input-route1.txt, perfil novo) e depois ciclos de combate com o menu de pausa e o mapa abertos e
fechados a cada ciclo. Serve para reproduzir no PC defeitos que aparecem depois de muito tempo de jogo com menus (o
áudio da sessão 22, por exemplo).

    python tools/deck/route_battle_menus.py [--minutos 30] [--ciclo 40] [--inicio 100] > rota.txt

Formato das linhas: "@<ms do relógio do mundo> <botão> [ms segurado]" ou "@<ms> LSTICK <x> <y> [ms]" (runtime/input.c).
Cada ciclo: combate (Y a cada 0,3 s, X a cada 2 s, andando em círculo), Mais para pausar e Mais de novo para voltar,
Menos para o mapa e B para sair dele.
"""
import argparse
import math
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutos", type=float, default=30, help="duração dos ciclos (padrão 30 min)")
    ap.add_argument("--ciclo", type=float, default=40, help="segundos por ciclo (padrão 40)")
    ap.add_argument("--inicio", type=float, default=100, help="segundo em que a batalha começa (padrão 100)")
    a = ap.parse_args()
    out = [l.rstrip() for l in (Path(__file__).with_name("input-route1.txt")).read_text().splitlines() if l.strip()]
    t0 = int(a.inicio * 1000)
    cyc = int(a.ciclo * 1000)
    n = int(a.minutos * 60 * 1000 // cyc)
    out.append(f"# {n} ciclos de {a.ciclo:g} s a partir de {a.inicio:g} s: combate, pausa (Mais/Mais), mapa (Menos/B)")
    for c in range(n):
        base = t0 + c * cyc
        fight = cyc - 14000   # the last 14 s of each cycle are the menus
        for ms in range(0, fight, 300):
            out.append(f"@{base + ms} Y 100")
        for ms in range(1000, fight, 2000):
            out.append(f"@{base + ms} X 150")
        for k, ms in enumerate(range(0, fight, 1500)):
            ang = (c * 7 + k) * math.pi / 4
            out.append(f"@{base + ms} LSTICK {int(30000 * math.cos(ang))} {int(30000 * math.sin(ang))} 1400")
        m = base + fight
        out += [f"@{m + 1000} PLUS 150", f"@{m + 5000} PLUS 150", f"@{m + 7000} MINUS 150", f"@{m + 11000} B 150"]
    print("\n".join(out))


if __name__ == "__main__":
    main()
