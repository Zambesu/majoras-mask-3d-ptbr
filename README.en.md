# PT-BR Translation - The Legend of Zelda: Majora's Mask 3D (DekUI)

Fan translation patch for the USA version of the game, applied to your own game files.

## Contents
- `patch.json` - translations keyed by message ID (same segment count and order as the original).
- `tools/` - GMSG codec and patcher used to validate/apply.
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
- PT-BR translation produced in this project, with terminology reference to
  "Majora's Mask Recompiled em PtBr" by EduardoA (no text reused).
- The Legend of Zelda: Majora's Mask 3D and its characters: Nintendo.

## Legal
This project does not distribute the ROM or the game's complete data. The patch
contains only the translations, applicable to files the user already owns.
See `LICENSE`.
