<div align="center">

# 🌙 Majora's Mask 3D — Edição Amanhecer

### Faltam 72 horas. Desta vez, em bom português.

Tradução PT-BR de **The Legend of Zelda: Majora's Mask 3D**, utilizando os mesmos termos dos Zeldas oficiais.

![Idioma](https://img.shields.io/badge/idioma-PT--BR-2e7d32)
![Versão do jogo](https://img.shields.io/badge/jogo-3DS%20USA-b71c1c)
![Python](https://img.shields.io/badge/python-3-3776ab)
![Licença](https://img.shields.io/badge/ferramentas-MIT-6a1b9a)

[Instalar](#-instalação) · [O que muda](#-o-que-muda-nesta-edição) · [Glossário](docs/glossario.md) · [English](README.en.md)

<img src="docs/screenshots/01_tela_de_inicio.png" alt="Tela inicial" width="820">

</div>

---

## 🎭 Sobre esta edição

Esta é a **minha versão** ([@Zambesu](https://github.com/Zambesu)) da tradução, um fork de
[nebrobeep/majoras-mask-3d-ptbr](https://github.com/nebrobeep/majoras-mask-3d-ptbr).
O projeto original fez o trabalho pesado: decifrou o formato de texto do jogo, criou
as ferramentas e traduziu mais de 6.000 mensagens.

Sem esse trabalho, a Edição Amanhecer não existiria. Ela continua a partir dele com um
foco próprio: **aproximar Termina do vocabulário dos Zeldas oficiais em português** e
adaptar os diálogos para que soem naturais, sem perder o humor e o jeito de cada
personagem.

## ✨ O que muda nesta edição

- 🗺️ **Mais de 6.000 mensagens** revisadas ou traduzidas.
- 🎭 Diálogos adaptados a partir do inglês, cada personagem com seu próprio jeito de
  falar e trocadilhos recriados em português (veja o [guia de estilo](docs/guia-de-estilo.md)).
- 🏷️ Itens, máscaras, canções e lugares com nomes em português, padronizados no jogo todo,
  inclusive nas descrições do menu.
- 📜 Novas traduções para nomes de mapa, canções, avisos de tempo restante, a lenda do
  Carnaval e outras mensagens.
- 📦 Linhas longas redistribuídas ou reescritas para as caixas de diálogo.
- 🖼️ Pacote opcional de texturas traduzidas em HD, com elementos visuais da interface em português brasileiro.
- 🎮 Usuários relataram que a tradução funciona no próprio 3DS utilizando Luma3DS.

**Correções e melhorias técnicas**

- 🧩 Ajustadas quatro mensagens que o instalador pulava.
- 🧚 Alinhado o plural do contador de Fadas Perdidas.
- 🪟 Leitura de acentos pelas ferramentas no Windows.
- 🛡️ Verificador ampliado para acusar alterações capazes de quebrar o jogo.

## 📖 Terminologia

Onde a franquia já tem um nome em português, usamos esse nome, tomando como referência
o remake de *Ocarina of Time*, *Breath of the Wild* e *Tears of the Kingdom*.

Muita coisa de Majora's Mask ainda **não tem tradução oficial** (lugares, várias máscaras
e canções). Nesses casos os nomes foram criados no mesmo estilo: *Pico Nevado*,
*Cascata do Bosque*, *Sonata do Despertar*. Nomes de personagens e criaturas continuam
no original: Tatl, Skull Kid, Tingle, Goron, Zora.

O [glossário](docs/glossario.md) mostra cada termo e se ele é oficial, derivado ou
proposta. As referências oficiais foram consultadas em guias de terceiros.

### Alguns nomes que mudaram

| Antes | Agora |
|---|---|
| Piece of Heart | **Fragmento de Coração** |
| Hookshot | **Gancho** |
| All-Night Mask | **Máscara da Noite em Claro** |
| mapa de Clock Town | **mapa da Cidade do Relógio** |
| Woodfall Temple | **Templo da Cascata do Bosque** |

As descrições dos itens também foram reescritas onde preciso. A do Capuz de Coelho, por
exemplo: *"Esta máscara de vigor selvagem aguça os sentidos. Deixa você veloz como lebre
e bem fofo!"*

### Piadas e expressões

Alguns trocadilhos não sobrevivem à tradução literal. Nesses casos, a fala foi adaptada
para continuar fazendo sentido em português:

| No original | Nesta edição |
|---|---|
| *"But then the kid woke up. Get it? Kid napping?"* | "O sequestrador até pagou resgate... pra devolver o garoto pra família!" |
| *"The early Scrub gets the nut!"* | "Scrub que cedo madruga pega a noz!" |
| *"Nevah seen 'im b'foah in me life."* | "Nunca vi mais gordo na vida." |

A primeira brinca com *kidnapping* (sequestro) e *kid napping* (criança cochilando),
por isso ganhou uma piada nova. A segunda aproveita um ditado que a gente já conhece.

## 📸 No jogo

| | |
|:---:|:---:|
| ![Tela de seleção de save](docs/screenshots/selecao_de_save.png) | ![Skull Kid: Buá buá](docs/screenshots/skullkid.png) |
![Tatl: Dá pra parar de encarar](docs/screenshots/tatl.png) | ![Espada Kokiri](docs/screenshots/espada_kokiri.png) |

## 🚀 Instalação

Você precisa do seu próprio jogo, na **versão USA**, e do
[Python](https://www.python.org/downloads/) 3.8 ou mais novo (no Windows, marque
*Add python.exe to PATH* ao instalar). Não há outras dependências.

1. Baixe o projeto (**Code → Download ZIP**) e extraia todos os arquivos.
2. Abra o instalador:
   - **Windows:** dois cliques em `Instalar.bat`.
   - **Linux e macOS:** `python3 instalador.py`
3. Escolha a pasta do DekUI (ou o próprio `use.gmsg`), clique em **Aplicar tradução** e
   siga as instruções da tela.

No DekUI, o arquivo original fica em
`Dekui\user\setup\original\romfs\message\us\use.gmsg`. Se a pasta ainda não existir,
abra o jogo pelo menos uma vez. O instalador não altera esse arquivo: ele cria a pasta
`Traducao-Amanhecer` ao lado do projeto.

<details>
<summary><b>Prefere o terminal?</b></summary>

```
python install.py
```

Ele gera o `use.ptbr.gmsg` e, se você quiser, já copia para a pasta de mods do emulador.
Para fazer tudo sem perguntas:

```
python install.py --gmsg caminho/use.gmsg --out use.ptbr.gmsg --mods caminho/load/mods
```

</details>

<details>
<summary><b>Como saber se o meu <code>use.gmsg</code> é o certo?</b></summary>

O SHA-256 do arquivo original deve ser:

```
ccd7a883b38ac11c785574f3761ca55322aa8dfd64d021fb0dfe2760648fad1b
```

No Windows: `Get-FileHash use.gmsg`. No Linux: `sha256sum use.gmsg`. O instalador com
janela confere isso sozinho.
</details>

## 🎮 Emuladores

- **DekUI 2.0.0+:** aperte **F1**, vá em *General → Fan translation → Import translation
  folder...*, escolha a pasta `Traducao-Amanhecer` e reinicie o jogo.
- **Citra / Azahar / DekUI 1.x:** copie a pasta `romfs` de dentro de `Traducao-Amanhecer`
  para `load/mods/0004000000125500/`.
- Também é possível aplicar o arquivo na ROM (RomFS) com ferramentas de extração 3DS.

No DekUI 2.0, as mensagens de funções dele, como *Classic Saving* (inclusive o aviso de
jogo salvo nas estátuas), continuam em inglês enquanto a função estiver ativada.

## 🎮 Nintendo 3DS

A tradução pode ser instalada diretamente no console utilizando o LayeredFS do Luma3DS, sem modificar os arquivos originais do jogo. Você pode extrair o arquivo `use.gmsg` diretamente do seu Nintendo 3DS utilizando o GodMode9. O arquivo está localizado em `romfs/message/us/use.gmsg` dentro dos dados do jogo. Consulte o [guia do GodMode9](https://www.gamebrew.org/index.php?title=GodMode9_3DS) para instruções de extração.

### Pré-requisitos

- Nintendo 3DS com CFW Luma3DS instalado.
- Majora's Mask 3D na versão USA.
- Pasta `Traducao-Amanhecer` gerada pelo instalador.

### Instalação

1. Desligue o console e insira o cartão SD no computador.
2. Abra a pasta `Traducao-Amanhecer`, gerada pelo instalador.
3. Copie a pasta `romfs` para `/luma/titles/0004000000125500/` no cartão SD. Caso as pastas não existam, crie-as.
4. A estrutura final deve ficar assim:

   ```text
   SD:/
   └── luma/
       └── titles/
           └── 0004000000125500/
               └── romfs/
                   └── message/
                       └── us/
                           └── use.gmsg

### 🖼️ Texturas traduzidas

Além da tradução textual, você pode instalar o pacote de texturas, que traduz elementos visuais da interface do jogo.

1. Baixe o arquivo `texturas-pt-br.zip` nos Assets da release.
2. Extraia o conteúdo do ZIP, preservando a estrutura de pastas.
3. Instale as texturas seguindo as instruções para seu emulador:

**Citra / Azahar**
- Abra as configurações gráficas e habilite `Use Custom Textures`.
- Na lista de jogos, clique com o botão direito em Majora's Mask 3D e selecione `Open Custom Texture Location`.
- Copie o conteúdo da pasta `0004000000125500` do pacote para a pasta aberta.

**DekUI**
- Pressione F1 e acesse `Graphics → Open texture folder`.
- Coloque a pasta `0004000000125500` do pacote dentro da pasta `textures` aberta.
- Habilite `Use custom textures` e reinicie o jogo.

O pacote é compatível com a versão USA do jogo. As texturas são instaladas separadamente da tradução textual.

## 🛠️ Para quem quer mexer (ou fazer o próprio fork)

```
patch.json        tradução base (do projeto original, sem alterações)
traducoes/        correções desta edição, aplicadas por cima em ordem de nome
  pos-ajustes/    correções aplicadas depois dos ajustes de termos e quebras
termos.json       nomes padronizados em todo o jogo
docs/glossario.md origem de cada termo
tools/            codec GMSG, montagem, ajustes e verificador
tests/            testes dos ajustes automáticos
```

**Trocar um nome no jogo inteiro:** edite o `termos.json`. Os artigos e preposições
ao redor são ajustados junto.

**Corrigir uma fala:** crie ou altere um arquivo em `traducoes/`:

```json
{
  "22300": ["Novo Jogo"],
  "1412": {"0": "Ainda falta resgatar"}
}
```

Uma lista substitui todos os trechos da mensagem; um objeto troca só os índices indicados.

**Antes de instalar**, coloque o seu `use.gmsg` na raiz do projeto e rode:

```
python tools/validate_patch.py             # erros e avisos
python tools/validate_patch.py --id 1412   # uma mensagem, linha a linha
python tools/validate_patch.py --pendentes # o que ainda está em inglês
python -m unittest discover tests
```

Não instale enquanto houver erros. Preserve os códigos binários (`\u0002\u0000` em
menus e os blocos de singular/plural). Arquivos `*.gmsg` são dados do jogo e **nunca**
vão para o repositório.

## 🧪 Estado atual

A edição está **em testes**. Vale saber:

- Textos 99% traduzidos
- Cerca de 90% dos elementos das texturas foram traduzidos e ainda passam por revisão.
- Os textos incorporados às imagens são traduzidos pelo pacote de texturas, não pelo arquivo use.gmsg.
- Ficam no original os nomes próprios, as interjeições e os créditos.


Viu texto saindo da caixa ou uma frase estranha? Abra uma
[issue](https://github.com/Zambesu/majoras-mask-3d-ptbr/issues) com uma captura e, se
souber, o ID da mensagem.

## 🙏 Créditos

- **Base da tradução e ferramentas:**
  [nebrobeep/majoras-mask-3d-ptbr](https://github.com/nebrobeep/majoras-mask-3d-ptbr),
  que usou como referência de terminologia o pack *Majora's Mask Recompiled em PtBr*,
  de EduardoA (sem reutilização do texto).
- **Edição Amanhecer:** [@Zambesu](https://github.com/Zambesu).
- *The Legend of Zelda: Majora's Mask 3D* e seus personagens pertencem à Nintendo.

## ⚖️ Aviso e licença

Projeto de fã, gratuito e sem ligação com a Nintendo. Este repositório não distribui a
ROM nem os dados completos do jogo: apenas traduções, aplicáveis aos arquivos que você
já possui. Ferramentas e instalador sob licença MIT; veja [LICENSE](LICENSE).

<div align="center">

*"Você encontrou um destino terrível, não é mesmo?"*

</div>
