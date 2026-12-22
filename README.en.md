> Versão em português: [README.md](README.md)

# 🌙 Majora's Mask 3D — Dawn Edition (Edição Amanhecer)

Brazilian Portuguese fan translation of *The Legend of Zelda: Majora's Mask 3D* (USA),
applied to your own game files. This is [@Zambesu](https://github.com/Zambesu)'s fork of
[nebrobeep/majoras-mask-3d-ptbr](https://github.com/nebrobeep/majoras-mask-3d-ptbr).
The original project did the heavy lifting: it worked out the game's text format, built
the tools and translated more than 6,000 messages.

The Dawn Edition would not exist without that work. It builds on it with its own focus:
**bringing Termina closer to the vocabulary of the official Portuguese Zelda games** and
giving the dialogue text an extra layer of polish.

## What this edition changes
- Terminology follows official PT-BR Zelda names where they exist; Majora-only names
  without an official translation follow the same style (see the [glossary](docs/glossario.md)).
- More than 2,600 messages revised or newly translated.
- Dialogue adapted from the English script, with a distinct way of speaking for each
  character and recreated puns (see the [style guide](docs/guia-de-estilo.md), in Portuguese).
- Long dialogue lines rearranged or rewritten (width is estimated, and the edition is still being tested).
- Adjusted four messages the installer skipped, aligned the Stray Fairy counter plural
  and fixed UTF-8 reading on Windows.
- An expanded validator that reports changes able to break the game.

## Contents
- `patch.json` - base translations keyed by message ID (same segment count and order as the original).
- `traducoes/` - fixes layered on top of `patch.json`.
- `termos.json` - item, mask, song and place names enforced across the whole game.
- `docs/glossario.md` - glossary (Portuguese).
- `tools/` - GMSG codec, patcher and validator (`python tools/validate_patch.py`, needs your `use.gmsg` in the project root).
- `install.py` - cross-platform (Windows/Linux) terminal installer.

## Usage
```
python install.py
```
It asks for your `use.gmsg`, applies the patch, validates the archive and can install it into an emulator mods folder.

Non-interactive:
```
python install.py --gmsg /path/use.gmsg --out use.ptbr.gmsg --mods /path/load/mods
```

## Emulators
- **DekUI 2.0.0+:** official importer (General -> Fan translation).
- **Citra / Azahar / DekUI 1.x:** LayeredFS at `load/mods/0004000000125500/romfs/message/us/use.gmsg`.
- ROM patching also works with 3DS RomFS tools.

## Credits
- Base translation and tools: [nebrobeep](https://github.com/nebrobeep/majoras-mask-3d-ptbr),
  with terminology reference to "Majora's Mask Recompiled em PtBr" by EduardoA (no text reused).
- Dawn Edition: [@Zambesu](https://github.com/Zambesu).
- The Legend of Zelda: Majora's Mask 3D and its characters: Nintendo.

## Legal
This project does not distribute the ROM or the game's complete data. The patch
contains only the translations, applicable to files the user already owns.
See `LICENSE`.
