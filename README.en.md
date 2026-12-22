> Versão em português: [README.md](README.md)

# 🌙 Majora's Mask 3D — Dawn Edition (Edição Amanhecer)

Brazilian Portuguese fan translation of *The Legend of Zelda: Majora's Mask 3D* (USA),
using the same terms as the official Zelda games. It is applied to your own game files.

<img src="docs/screenshots/skullkid.png" alt="Skull Kid asking, in Portuguese: why the sad face?" width="820">

## About this edition
This is [@Zambesu](https://github.com/Zambesu)'s fork of
[nebrobeep/majoras-mask-3d-ptbr](https://github.com/nebrobeep/majoras-mask-3d-ptbr).
The original project did the heavy lifting: it worked out the game's text format, built
the tools and translated more than 6,000 messages.

The Dawn Edition would not exist without that work. It builds on it with its own focus:
**bringing Termina closer to the vocabulary of the official Portuguese Zelda games** and
adapting the dialogue so it sounds natural, without losing the humor or each character's
personality.

## What this edition changes
- More than 2,600 messages revised or newly translated.
- Dialogue adapted from the English script, with a distinct way of speaking for each
  character and recreated puns (see the [style guide](docs/guia-de-estilo.md), in Portuguese).
- Item, mask, song and place names in Portuguese across the whole game, including menu
  descriptions (see the [glossary](docs/glossario.md)). Where no official translation
  exists, names follow the same style.
- Long dialogue lines rearranged or rewritten (width is estimated, and the edition is still being tested).
- Adjusted four messages the installer skipped, aligned the Stray Fairy counter plural
  and fixed UTF-8 reading on Windows.
- An expanded validator that reports changes able to break the game.

### Puns and expressions
Some wordplay does not survive a literal translation, so those lines were adapted:

| Original | This edition |
|---|---|
| *"But then the kid woke up. Get it? Kid napping?"* | "O sequestrador até pagou resgate... pra devolver o garoto pra família!" |
| *"The early Scrub gets the nut!"* | "Scrub que cedo madruga pega a noz!" |
| *"Nevah seen 'im b'foah in me life."* | "Nunca vi mais gordo na vida." |

The first one plays on *kidnapping* and *kid napping*, so it got a new joke: the
kidnapper is the one who pays ransom, just to give the kid back. The second one borrows a
well-known Brazilian proverb, and the third uses an everyday Brazilian expression.

## Screenshots
| | |
|:---:|:---:|
| ![Tatl offering to lend a hand](docs/screenshots/tatl.png) | ![Carpenter's apprentice refusing to leave](docs/screenshots/dialogo-npc.png) |

## Contents
- `patch.json` - base translations keyed by message ID (same segment count and order as the original).
- `traducoes/` - fixes layered on top of `patch.json`.
- `traducoes/pos-ajustes/` - fixes applied after terminology and automatic line-break adjustments.
- `termos.json` - item, mask, song and place names enforced across the whole game.
- `docs/` - glossary, style guide (both in Portuguese) and screenshots.
- `tools/` - GMSG codec, patcher and validator (`python tools/validate_patch.py`, needs your `use.gmsg` in the project root).
- `instalador.py` / `Instalar.bat` - graphical installer.
- `install.py` - cross-platform (Windows/Linux) terminal installer.

## Usage
You need your own USA copy of the game and Python 3.8 or newer. Download the project,
extract everything and:

- **Windows:** double-click `Instalar.bat`.
- **Linux and macOS:** run `python3 instalador.py`.

Pick your DekUI folder (or `use.gmsg` itself) and follow the on-screen steps. With DekUI
the original file is at `Dekui\user\setup\original\romfs\message\us\use.gmsg`. It is not
modified: the installer creates a `Traducao-Amanhecer` folder. The installer interface is
in Portuguese.

Terminal alternative:
```
python install.py
```
It asks for your `use.gmsg`, applies the patch, validates the archive and can install it into an emulator mods folder.

Non-interactive:
```
python install.py --gmsg /path/use.gmsg --out use.ptbr.gmsg --mods /path/load/mods
```

## Emulators
- **DekUI 2.0.0+:** press F1, go to *General -> Fan translation -> Import translation folder...*,
  pick `Traducao-Amanhecer` and restart the game. Messages changed by enabled DekUI features,
  such as *Classic Saving*, stay in English.
- **Citra / Azahar / DekUI 1.x:** copy the `romfs` folder from `Traducao-Amanhecer` into
  `load/mods/0004000000125500/`.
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
