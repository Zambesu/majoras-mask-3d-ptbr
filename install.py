#!/usr/bin/env python3
"""Instalador da tradução PT-BR para Majora's Mask 3D (Windows e Linux).

Aplica patch.json sobre o seu próprio use.gmsg e, opcionalmente, instala o
resultado numa pasta de mods (LayeredFS) de um emulador compatível.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tools'))
import gmsg_text  # noqa: E402
import mm3d_pack  # noqa: E402

TITLE_ID = '0004000000125500'
BANNER = """
==================================================
  Tradução PT-BR  -  Majora's Mask 3D (USA)
=================================================="""


def ask_path(prompt: str) -> Path:
    while True:
        raw = input(prompt).strip().strip('"\'')
        if not raw:
            print('  caminho vazio, tente novamente.')
            continue
        path = Path(raw).expanduser()
        if not path.exists():
            print(f'  não encontrado: {path}')
            continue
        return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gmsg', help='use.gmsg original do jogo')
    parser.add_argument('--out', help='arquivo de saída')
    parser.add_argument('--mods', help='pasta load/mods do emulador para instalar')
    parser.add_argument('--yes', action='store_true', help='não fazer perguntas')
    args = parser.parse_args()

    print(BANNER)
    patch = mm3d_pack.load_patch(ROOT / 'patch.json')
    print(f'Patch: {len(patch["messages"])} mensagens ({patch.get("game", "MM3D")})')

    gmsg = Path(args.gmsg) if args.gmsg else ask_path('Caminho do use.gmsg do seu jogo: ')
    out = Path(args.out) if args.out else gmsg.with_name('use.ptbr.gmsg')

    file = mm3d_pack.GmsgFile.load(gmsg)
    messages = mm3d_pack.preparar(file, patch)
    valid = {}
    for message_id, segments in messages.items():
        entry = file.message(message_id)
        if entry is None:
            continue
        try:
            count = sum(1 for token in gmsg_text.decode(entry.payload) if token.kind == 'text')
        except Exception:
            continue
        if len(segments) == count:
            valid[message_id] = segments

    skipped = sorted(messages.keys() - valid.keys())
    if skipped:
        print(f'AVISO: {len(skipped)} mensagens ignoradas (incompatíveis): {skipped[:10]}')
    changed = file.translate(valid)
    result = file.save(out)
    print(f'OK: {len(changed)} mensagens traduzidas -> {out}')
    print(f'   ({result["messages"]} mensagens validadas no arquivo)')

    mods = Path(args.mods) if args.mods else None
    if mods is None and not args.yes:
        raw = input('Instalar numa pasta de mods do emulador? (Enter para não): ').strip()
        if raw:
            mods = Path(raw).expanduser()
    if mods:
        destination = mods / TITLE_ID / 'romfs/message/us'
        destination.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out, destination / 'use.gmsg')
        print(f'Instalado em: {destination}')
        print('Ative o mod (LayeredFS) do título MM3D no emulador.')
    print('\nPronto!')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
