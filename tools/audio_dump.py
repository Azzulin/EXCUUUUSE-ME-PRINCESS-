#!/usr/bin/env python3
"""Lê a gravação do som do jogo (AOC_AUDIO_DUMP=<arquivo.wav>, runtime/audio_mixer.c) e transforma "o som ficou
estranho" em números, segundo a segundo.

    python tools/audio_dump.py <arquivo.wav> [--de S] [--ate S] [--janela S] [--csv saida.csv] [--linhas]

O arquivo é o que o dispositivo recebeu (depois do anel: buracos de underrun e saltos incluídos), estéreo em float de
32 bits. Por janela (1 s por padrão) mede:
  rms, pico       nível; pico 1,0 = saturado no clamp do sink (o runtime também conta isso: aud_clipped no CSV)
  sat             amostras em |x| >= 0,999 (saturação)
  nf              amostras não finitas (NaN/Inf: o clamp do sink deixa NaN passar)
  dc              média do sinal (deslocamento DC; música não tem)
  buracos         sequências de >= 32 quadros exatamente zero entre som (assinatura de underrun do anel)
  estalos         saltos da segunda diferença muito acima do resto da janela (descontinuidades)
  hf%             energia acima de 10 kHz sobre a total; chiado aparece como hf% alto com o jogo quieto
No fim: totais e as janelas suspeitas. Precisa de numpy (roda no PC; o Deck não tem).
"""
import argparse
import struct
import sys

try:
    import numpy as np
except ImportError:
    sys.exit("precisa de numpy (pip install numpy); rode no PC, não no Deck")


def open_wav(path):
    """(amostras [n, 2] float32 em memmap, taxa). Aceita cabeçalho com tamanho zerado (gravação interrompida)."""
    with open(path, "rb") as f:
        head = f.read(4096)
    if head[:4] != b"RIFF" or head[8:12] != b"WAVE":
        sys.exit(f"{path}: não é WAV")
    at, fmt, data_at, data_len = 12, None, None, None
    while at + 8 <= len(head):
        cid, size = head[at:at + 4], struct.unpack_from("<I", head, at + 4)[0]
        if cid == b"fmt ":
            fmt = struct.unpack_from("<HHIIHH", head, at + 8)
        elif cid == b"data":
            data_at, data_len = at + 8, size
            break
        at += 8 + size + (size & 1)
    if not fmt or data_at is None:
        sys.exit(f"{path}: sem os blocos fmt/data")
    tag, ch, rate, _, align, bits = fmt
    if ch != 2:
        sys.exit(f"{path}: {ch} canais; esperado estéreo")
    import os
    avail = os.path.getsize(path) - data_at
    if not data_len or data_len > avail:
        data_len = avail
    if tag == 3 and bits == 32:
        x = np.memmap(path, dtype="<f4", mode="r", offset=data_at, shape=(data_len // 8, 2))
    elif tag == 1 and bits == 16:
        x = np.memmap(path, dtype="<i2", mode="r", offset=data_at, shape=(data_len // 4, 2))
    else:
        sys.exit(f"{path}: formato {tag}/{bits} bits não suportado (esperado float 32 ou PCM 16)")
    return x, rate


def zero_gaps(z):
    """Sequências de >= 32 quadros todos zero que começam e terminam com som (não conta silêncio nas pontas)."""
    if not z.any() or z.all():
        return 0
    edges = np.diff(z.astype(np.int8))
    starts, ends = np.flatnonzero(edges == 1) + 1, np.flatnonzero(edges == -1) + 1
    if z[0]:
        ends = ends[1:]
    n = min(len(starts), len(ends))
    lengths = ends[:n] - starts[:n]
    return int(np.count_nonzero(lengths >= 32))


def analyse(x, rate, a, b, win):
    rows = []
    step = int(rate * win)
    for s in range(a, b, step):
        w = np.asarray(x[s:min(s + step, b)], dtype=np.float64)
        if x.dtype == np.int16:
            w /= 32768.0
        if len(w) < 64:
            break
        finite = np.isfinite(w)
        nf = int(w.size - np.count_nonzero(finite))
        w = np.where(finite, w, 0.0)
        mono = w.mean(axis=1)
        rms = float(np.sqrt(np.mean(w * w)))
        peak = float(np.abs(w).max())
        sat = int(np.count_nonzero(np.abs(w) >= 0.999))
        dc = float(mono.mean())
        gaps = zero_gaps(np.all(w == 0, axis=1))
        d2 = np.abs(np.diff(w, n=2, axis=0)).max(axis=1)
        ref = float(np.median(d2)) if len(d2) else 0.0
        clicks = int(np.count_nonzero(d2 > max(0.25, 40 * ref)))
        spec = np.abs(np.fft.rfft(mono * np.hanning(len(mono)))) ** 2
        freqs = np.fft.rfftfreq(len(mono), 1.0 / rate)
        total = float(spec.sum())
        hf = float(spec[freqs >= 10000].sum()) / total * 100 if total > 0 else 0.0
        rows.append(dict(t=s / rate, rms=rms, peak=peak, sat=sat, nf=nf, dc=dc, gaps=gaps, clicks=clicks, hf=hf))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("wav")
    ap.add_argument("--de", type=float, default=0.0, help="começa em S segundos")
    ap.add_argument("--ate", type=float, default=None, help="termina em S segundos")
    ap.add_argument("--janela", type=float, default=1.0, help="tamanho da janela em segundos (padrão 1)")
    ap.add_argument("--csv", help="grava as janelas num CSV")
    ap.add_argument("--linhas", action="store_true", help="imprime todas as janelas, não só o resumo")
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")   # the Windows console's code page garbles the accents otherwise
    except (AttributeError, ValueError):
        pass
    x, rate = open_wav(args.wav)
    n = len(x)
    a = int(args.de * rate)
    b = n if args.ate is None else min(n, int(args.ate * rate))
    print(f"{args.wav}: {n / rate:.1f} s a {rate} Hz; analisando {a / rate:.1f}–{b / rate:.1f} s em janelas de {args.janela:g} s")
    rows = analyse(x, rate, a, b, args.janela)
    if not rows:
        sys.exit("nada para analisar")
    if args.csv:
        with open(args.csv, "w", encoding="utf-8") as f:
            f.write("t,rms,peak,sat,nf,dc,gaps,clicks,hf_pct\n")
            for r in rows:
                f.write(f"{r['t']:.1f},{r['rms']:.5f},{r['peak']:.4f},{r['sat']},{r['nf']},{r['dc']:.5f},{r['gaps']},"
                        f"{r['clicks']},{r['hf']:.2f}\n")
    hdr = f"{'t (s)':>8} {'rms':>7} {'pico':>6} {'sat':>6} {'nf':>5} {'dc':>8} {'buracos':>7} {'estalos':>7} {'hf%':>6}"

    def line(r):
        return (f"{r['t']:8.1f} {r['rms']:7.4f} {r['peak']:6.3f} {r['sat']:6d} {r['nf']:5d} {r['dc']:8.4f} {r['gaps']:7d} "
                f"{r['clicks']:7d} {r['hf']:6.2f}")
    if args.linhas:
        print(hdr)
        for r in rows:
            print(line(r))
    # per minute
    print("\npor minuto:")
    print(f"{'min':>4} {'rms med':>8} {'pico máx':>8} {'sat':>7} {'nf':>6} {'|dc| máx':>8} {'buracos':>7} {'estalos':>7} {'hf% med':>7}")
    per = max(1, int(round(60 / args.janela)))
    for i in range(0, len(rows), per):
        w = rows[i:i + per]
        print(f"{int(w[0]['t'] // 60):4d} {np.median([r['rms'] for r in w]):8.4f} {max(r['peak'] for r in w):8.3f} "
              f"{sum(r['sat'] for r in w):7d} {sum(r['nf'] for r in w):6d} {max(abs(r['dc']) for r in w):8.4f} "
              f"{sum(r['gaps'] for r in w):7d} {sum(r['clicks'] for r in w):7d} {np.median([r['hf'] for r in w]):7.2f}")
    tot = {k: sum(r[k] for r in rows) for k in ("sat", "nf", "gaps", "clicks")}
    print(f"\ntotal: {len(rows)} janelas; saturadas {tot['sat']} amostras, não finitas {tot['nf']}, buracos {tot['gaps']}, "
          f"estalos {tot['clicks']}; |dc| máximo {max(abs(r['dc']) for r in rows):.4f}")
    quiet = [r for r in rows if r['rms'] < 0.01 and r['peak'] > 0]
    if quiet:
        print(f"janelas quietas (rms < 0,01): {len(quiet)}; hf% mediano nelas {np.median([r['hf'] for r in quiet]):.2f}")
    bad = [r for r in rows if r['nf'] or r['gaps'] or r['clicks'] or abs(r['dc']) > 0.02]
    if bad:
        print(f"\njanelas suspeitas ({len(bad)}; as 30 primeiras):")
        print(hdr)
        for r in bad[:30]:
            print(line(r))


if __name__ == "__main__":
    main()
