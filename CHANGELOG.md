# Changelog


## v0.3.4 (2026-12-25)
- Correção na mensagem 1853

## v0.3.1 (2026-12-24)
- Correção nos deslocamentos dos offsets de comandos que faziam com que algumas mensagens não acionassem a continuação correta de diálogos e eventos.
- Ajustados os comandos de controle em mensagens traduzidas para preservar o fluxo original.
- Corrigido o bug ao receber a máscara de Kamaro
- Corrigido o diálogo da caixa de correio de Kafei, incluindo a exibição de “Ka-ching!” após o depósito da carta.
- Revisados 34 eventos adicionais, com ajustes em 48 segmentos de texto.

## v0.3.0 (2026-12-23)
- Pacote opcional de Texturas em HD com interface traduzida ao PT-BR

## v0.2.1 (2026-12-22)
- Segunda revisão da tradução contra o inglês, em 1.615 mensagens: sentido, naturalidade, gramática, piadas e consistência de nomes.
- Intro: a lenda agora é "guardada com carinho pela Família Real" e o herói "fugiu em silêncio".
- Correções de revisão podem ser aplicadas depois dos ajustes automáticos, em `traducoes/pos-ajustes/`.

## v0.2.0 (2026-12-22)
- Instalador com janela: `Instalar.bat` no Windows, `python3 instalador.py` no Linux e macOS.

## v0.1.0 (2026-12-21) - Amanhecer do Primeiro Dia
- Intro: a amiga que o Link procura (Navi) agora está no feminino.
- Diálogos revisados contra o inglês e adaptados: falas confusas, traduções literais, piadas e o jeito de falar de cada personagem (guia em `docs/guia-de-estilo.md`).
- Descrições de itens ajustadas para a caixa mais estreita do menu (16 em).
- Nomes padronizados conforme o glossário (Rúpias, Grande Fada, Fragmento de Coração, máscaras, canções, lugares).
- Traduzidas mensagens que faltavam e trechos que ainda estavam em inglês.
- Linhas largas demais redistribuídas ou reescritas.
- Corrigidos plurais desalinhados e mensagens com contagem de trechos errada.
- Verificador ampliado; correções ficam em `traducoes/` e `termos.json`.

## Projeto base (2026-12-15) - nebrobeep/majoras-mask-3d-ptbr
- Primeira release pública do patch PT-BR para Majora's Mask 3D (USA).
- 6.050 mensagens traduzidas; codec GMSG cobrindo 100% das mensagens (round-trip byte-exato).
- Instalador multiplataforma (`install.py`) e ferramentas de aplicação.
