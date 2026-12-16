> English version: [README.en.md](README.en.md)

# Tradução PT-BR - The Legend of Zelda: Majora's Mask 3D (DekUI)

Patch de tradução para a versão USA do jogo, aplicável sobre os seus próprios arquivos.

## Conteúdo
- `patch.json` - traduções por ID de mensagem (mesma contagem e ordem dos segmentos do original).
- `tools/` - ferramentas usadas para validar e aplicar (mm3d_pack.py, gmsg.py, gmsg_text.py).

## Como aplicar
1. Extraia `message/us/use.gmsg` dos seus próprios arquivos do jogo.
2. Rode:
   ```
   python3 tools/mm3d_pack.py use.gmsg patch_para_aplicar.json use_ptbr.gmsg
   ```
3. Importe no DekUI (General -> Fan translation).

## Créditos
- Tradução PT-BR: produzida neste projeto, com referência de terminologia ao pack
  "Majora's Mask Recompiled em PtBr" de EduardoA (sem reutilização do texto).
- The Legend of Zelda: Majora's Mask 3D e personagens: Nintendo.

## Aviso
Este repositório não distribui a ROM nem os dados completos do jogo. O patch
contém apenas as traduções, aplicáveis aos arquivos que o usuário já possui.

## Instalador (Windows e Linux)

O instalador é em Python (funciona nos dois sistemas), com interface de terminal:

```
python install.py
```

Ele pede o caminho do seu `use.gmsg`, aplica o patch, valida o arquivo e pode
instalar o resultado numa pasta de mods do emulador.

Opções sem perguntas:

```
python install.py --gmsg /caminho/use.gmsg --out use.ptbr.gmsg --mods /caminho/load/mods
```

## Emuladores

- **DekUI 2.0.0+:** use o importador oficial (General -> Fan translation) com o
  pacote gerado; ele rejeita GMSG modificado solto na pasta de mods.
- **Citra / Azahar / DekUI 1.x:** LayeredFS em
  `load/mods/0004000000125500/romfs/message/us/use.gmsg`.
- Também é possível aplicar o patch na ROM (RomFS) com ferramentas de extração 3DS.

## Capturas

![Diálogo](docs/screenshots/dialogo.png)

Mais em `docs/screenshots/` (diálogo, menu, cena e diálogo de NPC).

## Licença

MIT para as ferramentas e o instalador; o texto traduzido é uma tradução de fã
gratuita com créditos. Veja `LICENSE`.
