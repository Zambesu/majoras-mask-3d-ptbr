<div align="center">

# 🌙 Majora's Mask 3D — Dawn Edition

### 72 hours left. This time, in proper Portuguese.

Brazilian Portuguese (PT-BR) translation of **The Legend of Zelda: Majora's Mask 3D**, using the same terminology as the official Zelda games.

![Language](https://img.shields.io/badge/language-PT--BR-2e7d32)
![Game version](https://img.shields.io/badge/game-3DS%20USA-b71c1c)
![Python](https://img.shields.io/badge/python-3-3776ab)
![License](https://img.shields.io/badge/tools-MIT-6a1b9a)

[Install](#-installation) · [What's new](#-what-changes-in-this-edition) · [Glossary](docs/glossario.md) · [Português](README.md)

<img src="docs/screenshots/01_tela_de_inicio.png" alt="Title screen" width="820">

</div>

---

## 🎭 About this edition

This is **my version** ([@Zambesu](https://github.com/Zambesu)) of the translation, a fork of
[nebrobeep/majoras-mask-3d-ptbr](https://github.com/nebrobeep/majoras-mask-3d-ptbr).
The original project did the heavy lifting: it reverse-engineered the game's text format, created
the tools, and translated more than 6,000 messages.

Without that work, the Dawn Edition would not exist. It builds on that foundation with its own
focus: **bringing Termina closer to the vocabulary used in the official Zelda games in Portuguese**
and adapting the dialogue so it sounds natural while preserving each character's humor and personality.

## ✨ What changes in this edition

- 🗺️ **More than 2,600 messages** revised or translated.
- 🎭 Dialogue adapted from the English version, giving each character their own way of speaking
  and recreating wordplay in Portuguese (see the [style guide](docs/guia-de-estilo.md)).
- 🏷️ Items, masks, songs, and locations have Portuguese names, standardized throughout the game,
  including in menu descriptions.
- 📜 New translations for map names, songs, time-remaining warnings, the Carnival legend,
  and other messages.
- 📦 Long lines rearranged or rewritten to fit the dialogue boxes.
- 🖼️ Optional HD texture pack with interface elements translated into Brazilian Portuguese.

**Technical fixes and improvements**

- 🧩 Fixed four messages that the installer was skipping.
- 🧚 Standardized the plural form of the Lost Fairies counter.
- 🪟 Improved accent handling in the tools on Windows.
- 🛡️ Expanded the validator to flag changes that could break the game.

## 📖 Terminology

Whenever the franchise already has an established Portuguese name, we use it, taking the *Ocarina of Time* remake,
*Breath of the Wild*, and *Tears of the Kingdom* as references.

Many things in Majora's Mask still **have no official Portuguese translation** (locations, several masks,
and songs). In those cases, names were created in the same style: *Pico Nevado* (Snowhead),
*Cascata do Bosque* (Woodfall), *Sonata do Despertar* (Sonata of Awakening). Character and creature
names remain unchanged: Tatl, Skull Kid, Tingle, Goron, Zora.

The [glossary](docs/glossario.md) lists each term and indicates whether it is official, derived, or
proposed. Official references were consulted in third-party guides.

### Some names that changed

| Before | Now |
|---|---|
| Piece of Heart | **Fragmento de Coração** |
| Hookshot | **Gancho** |
| All-Night Mask | **Máscara da Noite em Claro** |
| Clock Town map | **mapa da Cidade do Relógio** |
| Woodfall Temple | **Templo da Cascata do Bosque** |

Item descriptions were also rewritten where needed. The Bunny Hood description, for example:
*"Esta máscara de vigor selvagem aguça os sentidos. Deixa você veloz como lebre e bem fofo!"*

### Jokes and expressions

Some puns do not survive literal translation. In those cases, the dialogue was adapted so it would
still make sense in Portuguese:

| Original | This edition |
|---|---|
| *"But then the kid woke up. Get it? Kid napping?"* | "O sequestrador até pagou resgate... pra devolver o garoto pra família!" |
| *"The early Scrub gets the nut!"* | "Scrub que cedo madruga pega a noz!" |
| *"Nevah seen 'im b'foah in me life."* | "Nunca vi mais gordo na vida." |

The first one plays on *kidnapping* and *kid napping*, which is why it was replaced with a new joke.
The second makes use of a familiar Portuguese saying.

## 📸 In-game screenshots

| | |
|:---:|:---:|
| ![Save selection screen](docs/screenshots/selecao_de_save.png) | ![Skull Kid: Boo-hoo](docs/screenshots/skullkid.png) |
| ![Tatl: Can you stop staring?](docs/screenshots/tatl.png) | ![Kokiri Sword](docs/screenshots/espada_kokiri.png) |

## 🚀 Installation

You need your own copy of the game, **US version**, and
[Python](https://www.python.org/downloads/) 3.8 or newer (on Windows, check
*Add python.exe to PATH* during installation). No other dependencies are required.

1. Download the project (**Code → Download ZIP**) and extract all files.
2. Run the installer:
   - **Windows:** double-click `Instalar.bat`.
   - **Linux and macOS:** `python3 instalador.py`
3. Select the DekUI folder (or the `use.gmsg` file itself), click **Apply translation**, and
   follow the on-screen instructions.

In DekUI, the original file is located at
`Dekui\user\setup\original\romfs\message\us\use.gmsg`. If the folder does not exist yet,
launch the game at least once. The installer does not modify this file: it creates the
`Traducao-Amanhecer` folder alongside the project.

<details>
<summary><b>Prefer the terminal?</b></summary>

```bash
python install.py
```

It generates `use.ptbr.gmsg` and, if you want, copies it to the emulator's mods folder as well.
To do everything without prompts:

```bash
python install.py --gmsg caminho/use.gmsg --out use.ptbr.gmsg --mods caminho/load/mods
```

</details>

<details>
<summary><b>How do I know whether my <code>use.gmsg</code> is the right one?</b></summary>

The original file's SHA-256 hash must be:

```text
ccd7a883b38ac11c785574f3761ca55322aa8dfd64d021fb0dfe2760648fad1b
```

On Windows: `Get-FileHash use.gmsg`. On Linux: `sha256sum use.gmsg`. The graphical installer
checks this automatically.
</details>

## 🎮 Emulators

- **DekUI 2.0.0+:** press **F1**, go to *General → Fan translation → Import translation
  folder...*, select the `Traducao-Amanhecer` folder, and restart the game.
- **Citra / Azahar / DekUI 1.x:** copy the `romfs` folder from inside `Traducao-Amanhecer`
  to `load/mods/0004000000125500/`.
- You can also apply the file directly to the ROM (RomFS) using 3DS extraction tools.

In DekUI 2.0, messages from its own features, such as *Classic Saving* (including the save
notification at statues), remain in English while that feature is enabled.

### 🖼️ Translated textures

In addition to the text translation, you can install the texture pack, which translates visual
elements of the game's interface.

1. Download `texturas-pt-br.zip` from the release assets.
2. Extract the contents of the ZIP, preserving the folder structure.
3. Install the textures according to your emulator's instructions:

**Citra / Azahar**
- Open the graphics settings and enable `Use Custom Textures`.
- In the game list, right-click Majora's Mask 3D and select `Open Custom Texture Location`.
- Copy the contents of the `0004000000125500` folder from the pack into the folder that opened.

**DekUI**
- Press F1 and go to `Graphics → Open texture folder`.
- Place the pack's `0004000000125500` folder inside the opened `textures` folder.
- Enable `Use custom textures` and restart the game.

The pack is compatible with the US version of the game. Textures are installed separately from
the text translation.

## 🛠️ For contributors (or anyone making their own fork)

```text
patch.json        base translation (from the original project, unchanged)
traducoes/        this edition's corrections, applied in filename order
  pos-ajustes/    corrections applied after terminology and line-break adjustments
termos.json       names standardized throughout the game
docs/glossario.md origin of each term
tools/            GMSG codec, assembly, adjustments, and validator
tests/            tests for automatic adjustments
```

**Change a name throughout the game:** edit `termos.json`. The articles and prepositions around it
are adjusted as well.

**Correct a line of dialogue:** create or edit a file in `traducoes/`:

```json
{
  "22300": ["Novo Jogo"],
  "1412": {"0": "Ainda falta resgatar"}
}
```

A list replaces all text fragments in a message; an object replaces only the specified indices.

**Before installing**, place your `use.gmsg` in the project root and run:

```bash
python tools/validate_patch.py             # errors and warnings
python tools/validate_patch.py --id 1412   # one message, line by line
python tools/validate_patch.py --pendentes # what's still in English
python -m unittest discover tests
```

Do not install while there are errors. Preserve the binary codes (`\u0002\u0000` in menus and
the singular/plural blocks). `*.gmsg` files are game data and **must never** be committed to the repository.

## 🧪 Current status

This edition is **currently in testing**. A few things to keep in mind:

- 99% of the text has been translated.
- About 90% of the texture elements have been translated and are still undergoing review.
- Text embedded in images is translated by the texture pack, not by the `use.gmsg` file.
- Proper names, interjections, and credits remain unchanged.


Found text overflowing its dialogue box or an awkward line? Open an
[issue](https://github.com/Zambesu/majoras-mask-3d-ptbr/issues) with a screenshot and, if you know it,
the message ID.

## 🙏 Credits

- **Translation base and tools:**
  [nebrobeep/majoras-mask-3d-ptbr](https://github.com/nebrobeep/majoras-mask-3d-ptbr),
  which used EduardoA's *Majora's Mask Recompiled em PtBr* pack as a terminology reference
  (no text was reused).
- **Dawn Edition:** [@Zambesu](https://github.com/Zambesu).
- *The Legend of Zelda: Majora's Mask 3D* and its characters are property of Nintendo.

## ⚖️ Disclaimer and license

An unofficial, free fan project with no affiliation with Nintendo. This repository does not
include the ROM or the game's complete data: only translations, which can be applied to files
you already own. The tools and installer are licensed under the MIT License; see [LICENSE](LICENSE).

<div align="center">

*"You've met with a terrible fate, haven't you?"*

</div>
