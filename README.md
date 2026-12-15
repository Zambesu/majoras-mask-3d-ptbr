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
