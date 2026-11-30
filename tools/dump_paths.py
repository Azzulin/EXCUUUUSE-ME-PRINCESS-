"""Onde ficam a cópia do jogo (os NSPs) e o prod.keys, para todas as ferramentas.

Os NSPs e as chaves podem morar fora do repositório, por exemplo numa pasta central de vários projetos com os NSPs em
"GamesFiles/" e as chaves em "Keys/" lado a lado. O primeiro que existir vale:

  pasta do jogo  --game-dir  →  ACR_GAME_DIR (ou AOC_GAME_DIR)  →  game_dir do config.local.toml  →  "Game Files/" na raiz do repositório
  prod.keys      --keys  →  ACR_KEYS (ou AOC_KEYS)  →  keys do config.local.toml  →  prod.keys dentro da pasta do jogo  →
                 Keys/prod.keys (ou keys/) ao lado da pasta do jogo  →  Keys/prod.keys dentro dela

config.local.toml (ignorado pelo git; modelo em config.example.toml), seção [dump]. Caminhos relativos partem da
raiz do repositório; um caminho do Windows (C:\\...) vira /mnt/c/... quando a ferramenta roda no WSL. Um valor que
ainda traz um placeholder de launcher ({game}, {input:keys}) conta como não informado.

Só a biblioteca padrão (tools/make_build.py roda antes de existir o venv).
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCAL_CONFIG = ROOT / "config.local.toml"
DEFAULT_GAME_DIR = ROOT / "Game Files"
# ACR_ é o prefixo da base (AgeOfCalamityRecomp); AOC_ é o nosso de antes e continua valendo.
ENV_GAME, ENV_KEYS = ("ACR_GAME_DIR", "AOC_GAME_DIR"), ("ACR_KEYS", "AOC_KEYS")
KEYS_NAME = "prod.keys"
# Nomes da pasta de chaves ao lado da pasta dos NSPs (o Linux diferencia maiúsculas).
KEYS_DIRS = ("Keys", "keys")


def given(value) -> str | None:
    """O texto do valor, ou None se ele está vazio ou ainda tem um placeholder de launcher sem expandir."""
    if value is None:
        return None
    text = str(value).strip()
    if not text or re.search(r"\{[A-Za-z_:.-]+\}", text):
        return None
    return text


def host_path(text: str, base: Path = ROOT) -> Path:
    """O caminho como esta máquina o abre: ~ expandido, relativo a base e, no WSL, C:\\x → /mnt/c/x."""
    m = re.match(r"^([A-Za-z]):[\\/](.*)$", text)
    if m and os.name != "nt":
        mount = Path("/mnt") / m.group(1).lower()
        if mount.is_dir():
            return mount / m.group(2).replace("\\", "/")
    p = Path(text).expanduser()
    return p if p.is_absolute() else base / p


def local_config(path: Path = LOCAL_CONFIG) -> dict:
    """A seção [dump] do config.local.toml ({} sem o arquivo)."""
    if not path.is_file():
        return {}
    try:
        import tomllib
    except ImportError:   # Python < 3.11
        print(f"aviso: {path.name} ignorado (precisa do Python 3.11 ou mais novo)", file=sys.stderr)
        return {}
    try:
        with path.open("rb") as f:
            section = tomllib.load(f).get("dump", {})
    except (OSError, ValueError) as e:
        print(f"aviso: {path.name} ignorado ({e})", file=sys.stderr)
        return {}
    return section if isinstance(section, dict) else {}


def game_dir(cli=None, config: dict | None = None) -> Path:
    """A pasta com os NSPs."""
    config = local_config() if config is None else config
    for value in (cli, *(os.environ.get(e) for e in ENV_GAME), config.get("game_dir")):
        text = given(value)
        if text:
            return host_path(text)
    return DEFAULT_GAME_DIR


def keys_candidates(game: Path) -> list[Path]:
    """Onde o prod.keys costuma estar em relação à pasta dos NSPs, na ordem de busca."""
    out = [game / KEYS_NAME]
    out += [game.parent / d / KEYS_NAME for d in KEYS_DIRS]
    out += [game / d / KEYS_NAME for d in KEYS_DIRS]
    return out


def keys_file(game: Path, cli=None, config: dict | None = None) -> Path:
    """O prod.keys. Sem nenhum achado, devolve prod.keys dentro da pasta do jogo (o caminho que a mensagem de erro
    mostra)."""
    config = local_config() if config is None else config
    for value in (cli, *(os.environ.get(e) for e in ENV_KEYS), config.get("keys")):
        text = given(value)
        if text:
            return host_path(text)
    for c in keys_candidates(game):
        if c.is_file():
            return c
    return game / KEYS_NAME


def resolve(args) -> None:
    """args.game_dir e args.keys (de argparse, com default None) trocados pelos caminhos resolvidos."""
    config = local_config()
    args.game_dir = game_dir(args.game_dir, config)
    args.keys = keys_file(args.game_dir, args.keys, config)
