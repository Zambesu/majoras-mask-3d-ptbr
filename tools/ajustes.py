"""Ajustes aplicados sobre as traduções na hora de montar o jogo.

1. Termos (termos.json): troca nomes em inglês pelos do glossário e acerta o
   artigo ou a preposição anterior.
2. Plurais embutidos: traduz e recalcula o alinhamento.
3. Quebra de linha: redistribui palavras de linhas largas demais, somente entre
   trechos separados por uma quebra simples (mesma cor, sem ícones, sem menus).

Também concentra a medição de largura, usada pelo verificador.
"""
from __future__ import annotations

import itertools
import math
import re
import unicodedata

import gmsg_text

# Larguras (milésimos de em) dos caracteres ASCII 32..126 na Arial.
LARGURAS = dict(zip(map(chr, range(32, 127)), [
    278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278,
    *[556] * 10, 278, 278, 584, 584, 584, 556, 1015,
    667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833,
    722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611,
    278, 278, 278, 469, 556, 333,
    556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833,
    556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500,
    334, 260, 334, 584]))
LARGURAS.update({'©': 737, 'º': 365, 'ª': 370})

# Comandos que desenham algo que não está no texto (largura reservada, em em).
ICONE = {0x25: 1.3}
VARIAVEL = dict.fromkeys([*range(0x03, 0x08), *range(0x08, 0x1f),
                          *range(0x21, 0x25), 0x33, 0x34, 0x35, 0x36], 1.7)
RESERVA = {**VARIAVEL, **ICONE}
ESCOLHA = {0x2f, 0x30}

# Words u16 (argumentos/variáveis) que o decoder entrega no início de um trecho.
PREFIXO = re.compile(r'^(?:[\x00-\x2f]\x00)+')
PLURAL = re.compile(r'^([^\x00]+)(\x00{1,2})([^\x00]+)(\x00{1,2})([^\x00]*)$')

PLURAIS = {
    'Rupee': 'Rúpia', 'Rupees': 'Rúpias', 'hit': 'acerto', 'hits': 'acertos',
    'hour': 'hora', 'hours': 'horas', 'remains': 'resta', 'remain': 'restam',
    'Hour Remains': 'Hora Restante', 'Hours Remain': 'Horas Restantes',
    'Zora Egg': 'Ovo Zora', 'Zora Eggs': 'Ovos Zora',
    'Stray Fairy': 'Fada Perdida', 'Stray Fairies': 'Fadas Perdidas',
}

# Palavra anterior que concorda com o nome: (masculino, feminino).
ARTIGOS = [('o', 'a'), ('no', 'na'), ('do', 'da'), ('ao', 'à'), ('pelo', 'pela'),
           ('um', 'uma'), ('num', 'numa'), ('este', 'esta'), ('esse', 'essa'),
           ('aquele', 'aquela'), ('daquele', 'daquela'), ('seu', 'sua'),
           ('meu', 'minha'), ('nosso', 'nossa')]
ARTIGOS_PLURAL = [('os', 'as'), ('nos', 'nas'), ('dos', 'das'), ('aos', 'às'),
                  ('pelos', 'pelas'), ('uns', 'umas'), ('seus', 'suas'),
                  ('meus', 'minhas'), ('muitos', 'muitas'), ('quantos', 'quantas')]


def separar(segmento: str) -> tuple[str, str, re.Match | None]:
    """(prefixo binário, restante, bloco singular/plural se houver)."""
    achado = PREFIXO.match(segmento)
    prefixo = achado.group(0) if achado else ''
    resto = segmento[len(prefixo):]
    return prefixo, resto, PLURAL.match(resto)


def visivel(segmento: str) -> str:
    _, resto, plural = separar(segmento)
    return plural.group(3) + plural.group(5) if plural else resto


def diagramar(tokens: list, segmentos: list[str]) -> list[str]:
    """Linhas como o jogo as monta; ícones e variáveis viram '\\x01<comando>'."""
    linhas = ['']
    indice = 0
    for token in tokens:
        if token.kind == 'text':
            linhas[-1] += visivel(segmentos[indice])
            indice += 1
            continue
        comando = token.value[0]
        if comando in (0x01, 0x02):  # nova linha / nova caixa
            linhas.append('')
        elif comando in RESERVA:
            linhas[-1] += '\x01' + chr(comando)
    return linhas


def largura(linha: str) -> float:
    total = 0.0
    # só espaços: rstrip() sem argumento comeria códigos como 0x0c ou 0x1c
    partes = linha.rstrip(' ').split('\x01')
    for numero, parte in enumerate(partes):
        if numero:
            total += RESERVA[ord(parte[0])]
            parte = parte[1:]
        for caractere in unicodedata.normalize('NFC', parte):
            base = LARGURAS.get(caractere) or LARGURAS.get(
                unicodedata.normalize('NFD', caractere)[0], 600)
            total += base / 1000
    return total


# Descrições do menu de itens: o ícone ocupa parte da caixa, que fica mais estreita.
DESCRICOES = range(5888, 6070)
LIMITE_DESCRICAO = 16.0


def limite_da_mensagem(numero: int, limite: float = 17.0) -> float:
    return min(limite, LIMITE_DESCRICAO) if numero in DESCRICOES else limite


def traduzir_plural(segmento: str) -> str:
    prefixo, _, plural = separar(segmento)
    if not plural:
        return segmento

    def terminar(palavra: str) -> str:
        palavra = PLURAIS.get(palavra, palavra)
        return palavra + ('\x00' if len(palavra.encode('utf-8')) % 2 else '\x00\x00')

    return prefixo + terminar(plural.group(1)) + terminar(plural.group(3)) + plural.group(5)


def _concordar(palavra: str, genero: str, lugar: bool) -> str:
    base = palavra.lower()
    feminino = genero.startswith('f')
    pares = ARTIGOS_PLURAL if genero.endswith('p') else ARTIGOS
    novo = base
    for masculino, fem in pares:
        if base in (masculino, fem):
            novo = fem if feminino else masculino
            break
    else:
        if lugar:
            artigo = 'a' if feminino else 'o'
            if base in ('em', 'de', 'por'):
                novo = {'em': 'n', 'de': 'd', 'por': 'pel'}[base] + artigo
            elif base in ('para', 'até', 'sobre', 'sob', 'salvar'):
                novo = f'{base} {artigo}'
    return novo[0].upper() + novo[1:] if palavra[0].isupper() else novo


class Termos:
    def __init__(self, lista: list[list]):
        """Cada item: [nome procurado, nome final, gênero m/f/mp/fp, é lugar]."""
        self.mapa = {item[0]: item[1:] for item in lista}
        nomes = sorted(self.mapa, key=len, reverse=True)
        self.regex = re.compile(r'(?<![\wÀ-ÿ])(?:%s)(?![\wÀ-ÿ])'
                                % '|'.join(map(re.escape, nomes))) if nomes else None

    def aplicar(self, segmentos: list[str]) -> list[str]:
        novos = [traduzir_plural(s) for s in segmentos]
        if not self.regex:
            return novos
        self._aplicar_partidos(novos)
        for i in range(len(novos)):
            if separar(novos[i])[2]:
                continue
            posicao = 0
            while achado := self.regex.search(novos[i], posicao):
                nome, genero, lugar = self.mapa[achado.group(0)]
                depois = novos[i][achado.end():]
                antes = self._concordar_anterior(novos, i, novos[i][:achado.start()], genero, lugar)
                novos[i] = antes + nome + depois
                posicao = len(antes) + len(nome)
        return novos

    @staticmethod
    def _concordar_anterior(novos, i, antes, genero, lugar) -> str:
        """Ajusta o artigo antes do nome; devolve o que fica no trecho i."""
        # o artigo pode estar no trecho anterior (nome destacado em cor)
        j = i
        if not antes.strip():
            j = next((k for k in range(i - 1, -1, -1) if novos[k].strip()), i)
        alvo = antes if j == i else novos[j]
        anterior = re.search(r'(?<![\wÀ-ÿ])([A-Za-zÀ-ÿ]+)(\s*)$', alvo)
        if anterior and genero:
            alvo = (alvo[:anterior.start(1)] + _concordar(anterior.group(1), genero, lugar)
                    + anterior.group(2))
            if j == i:
                return alvo
            novos[j] = alvo
        return antes

    def _aplicar_partidos(self, novos: list[str]) -> None:
        """Nomes quebrados entre dois trechos: divide a tradução entre os dois."""
        for i in range(len(novos) - 1):
            a, b = novos[i].rstrip(' '), novos[i + 1].lstrip(' ')
            if any(separar(s)[0] or separar(s)[2] for s in (a, b)):
                continue
            junto = f'{a} {b}'
            for achado in self.regex.finditer(junto):
                if not (achado.start() < len(a) and achado.end() > len(a) + 1):
                    continue
                nome, genero, lugar = self.mapa[achado.group(0)]
                palavras = nome.split(' ')
                if len(palavras) < 2:
                    break
                fatia = (len(a) - achado.start()) / len(achado.group(0))
                corte = min(max(1, round(len(palavras) * fatia)), len(palavras) - 1)
                antes = self._concordar_anterior(novos, i, a[:achado.start()], genero, lugar)
                espaco_a = novos[i][len(a):]
                espaco_b = novos[i + 1][:len(novos[i + 1]) - len(b)]
                novos[i] = antes + ' '.join(palavras[:corte]) + espaco_a
                novos[i + 1] = espaco_b + ' '.join(palavras[corte:]) + junto[achado.end():]
                break


def reajustar(tokens: list, originais: list[str], segmentos: list[str],
              limite: float = 17.0) -> list[str]:
    """Move palavras entre linhas vizinhas para que nenhuma passe do limite."""
    limite = max(limite, max(map(largura, diagramar(tokens, originais))))
    if all(largura(l) <= limite for l in diagramar(tokens, segmentos)):
        return segmentos

    caixas = [{'linhas': [[]], 'menu': False, 'ligados': set()}]
    indice = 0
    comandos: list[int] = []
    for token in tokens:
        caixa = caixas[-1]
        if token.kind == 'text':
            if comandos == [0x01] and indice:
                caixa['ligados'].add((indice - 1, indice))
            caixa['menu'] |= bool(separar(segmentos[indice])[0] or separar(segmentos[indice])[2])
            caixa['linhas'][-1].append(indice)
            indice += 1
            comandos = []
            continue
        comando = token.value[0]
        comandos.append(comando)
        if comando == 0x02:
            caixas.append({'linhas': [[]], 'menu': False, 'ligados': set()})
            continue
        caixa['menu'] |= comando in ESCOLHA
        if comando == 0x01:
            caixa['linhas'].append([])
        elif comando in RESERVA:
            caixa['linhas'][-1].append('\x01' + chr(comando))

    novos = list(segmentos)
    for caixa in caixas:
        if not caixa['menu']:
            _reajustar_caixa(caixa, novos, limite)
    return novos


def _reajustar_caixa(caixa: dict, segmentos: list[str], limite: float) -> None:
    def montar(linha, textos):
        return ''.join(textos.get(p, segmentos[p]) if isinstance(p, int) else p for p in linha)

    if all(largura(montar(l, {})) <= limite for l in caixa['linhas']):
        return

    grupos: list[list[int]] = []
    for a, b in sorted(caixa['ligados']):
        if not (segmentos[a].strip() and segmentos[b].strip()):
            continue
        if grupos and grupos[-1][-1] == a:
            grupos[-1].append(b)
        else:
            grupos.append([a, b])

    opcoes = []
    total = 1
    for grupo in grupos:
        partes = [re.fullmatch(r'(\s*)(.*?)(\s*)', segmentos[i], re.S).groups() for i in grupo]
        palavras = [p for _, nucleo, _ in partes for p in nucleo.split(' ')]
        atual = [len(nucleo.split(' ')) for _, nucleo, _ in partes]
        total *= math.comb(len(palavras) - 1, len(grupo) - 1)
        if total > 100_000:
            return
        variantes = []
        for cortes in itertools.combinations(range(1, len(palavras)), len(grupo) - 1):
            limites = (0, *cortes, len(palavras))
            textos = {i: partes[n][0] + ' '.join(palavras[limites[n]:limites[n + 1]]) + partes[n][2]
                      for n, i in enumerate(grupo)}
            movidas = sum(abs(limites[n + 1] - limites[n] - atual[n]) for n in range(len(grupo)))
            variantes.append((movidas, textos))
        opcoes.append(variantes)

    melhor = None
    for escolha in itertools.product(*opcoes):
        textos = {i: t for _, parte in escolha for i, t in parte.items()}
        medidas = [largura(montar(l, textos)) for l in caixa['linhas']]
        nota = (sum(max(0, m - limite) for m in medidas), sum(c for c, _ in escolha),
                max(medidas))
        if melhor is None or nota < melhor[0]:
            melhor = (nota, textos)
    if melhor:
        for i, texto in melhor[1].items():
            segmentos[i] = texto
