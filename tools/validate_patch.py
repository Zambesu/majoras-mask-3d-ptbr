#!/usr/bin/env python3
"""Valida patch.json + traducoes/*.json contra o use.gmsg original antes de instalar.

ERROS (código de saída 1): contagem de trechos, códigos binários alterados,
plural desalinhado, caractere sem suporte, linha larga demais e falha na
simulação de aplicação.
AVISOS: linha no limite, rótulo curto que cresceu e palavras coladas.

A largura é uma ESTIMATIVA feita com as métricas da Arial, não com a fonte do
jogo. O limite padrão (17 em) vem do texto original em inglês. Uma linha só é
acusada se também for mais larga que a maior linha da mensagem original.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gmsg_text  # noqa: E402
import mm3d_pack  # noqa: E402
from ajustes import (DESCRICOES, RESERVA, diagramar, largura,  # noqa: E402
                     limite_da_mensagem, separar, visivel)

ROOT = Path(__file__).resolve().parent.parent

PERMITIDOS = set(map(chr, range(32, 127))) | set('©ªºÀÁÂÃÇÉÊÍÓÔÕÚàáâãçèéêíóôõöú')

TITULOS = {
    'inexistente': 'ID do patch não existe no original',
    'contagem': 'Contagem de trechos diferente (o instalador ignora a mensagem)',
    'binario': 'Códigos binários alterados',
    'plural': 'Plural desalinhado',
    'caractere': 'Caractere sem suporte',
    'largura': 'Linha larga demais',
    'simulacao': 'Falha na simulação de aplicação',
    'limite': 'Linha no limite',
    'rotulo': 'Rótulo curto que cresceu muito',
    'colado': 'Palavras coladas',
}
ERROS = ('inexistente', 'contagem', 'binario', 'plural', 'caractere', 'largura', 'simulacao')
AVISOS = ('limite', 'rotulo', 'colado')


def checar_trecho(original: str, novo: str) -> list[tuple[str, str]]:
    problemas = []
    prefixo_o, _, plural_o = separar(original)
    prefixo_n, resto, plural_n = separar(novo)
    if prefixo_o != prefixo_n:
        problemas.append(('binario', f'prefixo {prefixo_o!r} virou {prefixo_n!r}'))
    textos = [resto]
    if plural_o:
        if not plural_n:
            problemas.append(('binario', f'bloco de plural perdido: {original!r} -> {novo!r}'))
            return problemas
        singular, fim1, plural, fim2, cauda = plural_n.groups()
        for palavra, fim in ((singular, fim1), (plural, fim2)):
            if (len(palavra.encode('utf-8')) + len(fim)) % 2:
                certo = '\\x00' if len(palavra.encode('utf-8')) % 2 else '\\x00\\x00'
                problemas.append(('plural', f'"{palavra}" deve terminar em {certo}'))
        textos = [singular, plural, cauda]
    invalidos = sorted({c for t in textos for c in t if c not in PERMITIDOS})
    if invalidos:
        problemas.append(('caractere', f'{", ".join(map(repr, invalidos))} em {novo!r}'))
    return problemas


def legivel(linha: str) -> str:
    return re.sub('\x01.', '{*}', linha, flags=re.S)


def palavras_coladas(tokens: list, originais: list[str], novos: list[str]) -> list[str]:
    achados = []
    indice = 0
    anterior = None  # índice do trecho anterior na mesma linha
    for token in tokens:
        if token.kind == 'text':
            if anterior is not None:
                a, b = visivel(originais[anterior]), visivel(originais[indice])
                c, d = visivel(novos[anterior]), visivel(novos[indice])
                havia_espaco = a.endswith(' ') or b.startswith(' ')
                # len > 1: ignora efeitos de cor letra por letra
                if (havia_espaco and len(c) + len(d) > 2
                        and c[-1:].isalnum() and d[:1].isalnum()):
                    achados.append(f'"{c}" + "{d}"')
            anterior = indice
            indice += 1
        elif token.value[0] in (0x01, 0x02) or token.value[0] in RESERVA:
            anterior = None
    return achados


def validar(patch: dict, arquivo: mm3d_pack.GmsgFile, limite: float):
    """Devolve (problemas por categoria, pendências)."""
    problemas: dict[str, list[tuple[int, str]]] = {chave: [] for chave in TITULOS}
    entradas = {e.message_id: e for e in arquivo.archive.entries}
    mensagens = mm3d_pack.preparar(arquivo, patch, limite)
    aplicaveis = {}
    identicos = []
    ausentes = []

    for numero, entrada in entradas.items():
        tokens = gmsg_text.decode(entrada.payload)
        originais = [t.value for t in tokens if t.kind == 'text']
        novos = mensagens.get(numero)
        if novos is None:
            if any(re.search('[A-Za-z]{2}', visivel(s)) for s in originais):
                ausentes.append((numero, ' | '.join(map(visivel, originais))))
            continue
        if len(novos) != len(originais):
            problemas['contagem'].append(
                (numero, f'original tem {len(originais)} trechos, patch tem {len(novos)}'))
            continue

        estrutura = []
        for original, novo in zip(originais, novos):
            estrutura += checar_trecho(original, novo)
            if original == novo and re.search('[A-Za-z]{2}', visivel(original)):
                identicos.append((numero, visivel(original)))
        for categoria, texto in estrutura:
            problemas[categoria].append((numero, texto))
        if any(c in ('binario', 'caractere') for c, _ in estrutura):
            continue
        aplicaveis[numero] = novos

        antes = diagramar(tokens, originais)
        depois = diagramar(tokens, novos)
        maior_original = max(map(largura, antes))
        maximo = limite_da_mensagem(numero, limite)
        # descrições não têm folga: a caixa é estreita
        folga = 0 if numero in DESCRICOES else 1
        for linha in depois:
            medida = largura(linha)
            texto = f'{medida:.1f} em: {legivel(linha.rstrip(" "))}'
            if medida > max(maximo + folga, maior_original):
                problemas['largura'].append((numero, texto))
            elif medida > max(maximo, maior_original):
                problemas['limite'].append((numero, texto))
        if len(antes) == 1 and len(depois) == 1 and maior_original < 8:
            medida = largura(depois[0])
            if medida > maior_original * 1.6 and medida - maior_original > 2:
                problemas['rotulo'].append(
                    (numero, f'"{legivel(antes[0])}" -> "{legivel(depois[0])}"'))
        for texto in palavras_coladas(tokens, originais, novos):
            problemas['colado'].append((numero, texto))

    for numero in mensagens.keys() - entradas.keys():
        problemas['inexistente'].append((numero, ''))

    simular(arquivo, aplicaveis, problemas)
    return problemas, {'ausentes': ausentes, 'identicos': identicos}


def simular(arquivo, aplicaveis, problemas) -> None:
    """Aplica em memória e confere que os comandos do original sobreviveram."""
    def comandos(payload):
        return [t.value for t in gmsg_text.decode(payload) if t.kind == 'cmd']

    antes = {e.message_id: e.payload for e in arquivo.archive.entries}
    try:
        arquivo.translate(aplicaveis)
        arquivo.validate()
        for entrada in arquivo.archive.entries:
            if entrada.message_id in arquivo.changed:
                if comandos(entrada.payload) != comandos(antes[entrada.message_id]):
                    problemas['simulacao'].append((entrada.message_id, 'comandos alterados'))
    except (ValueError, KeyError) as erro:
        problemas['simulacao'].append((0, str(erro)))


def mostrar_mensagem(numero: int, patch: dict, arquivo: mm3d_pack.GmsgFile) -> None:
    entrada = arquivo.message(numero)
    if entrada is None:
        raise SystemExit(f'mensagem {numero} não existe')
    tokens = gmsg_text.decode(entrada.payload)
    originais = [t.value for t in tokens if t.kind == 'text']
    novos = mm3d_pack.preparar(arquivo, patch).get(numero)
    for nome, segmentos in (('Original', originais), ('Patch', novos)):
        print(f'{nome}:')
        if segmentos is None:
            print('  (não está no patch)')
            continue
        print(f'  trechos: {segmentos!r}')
        if len(segmentos) == len(originais):
            for linha in diagramar(tokens, segmentos):
                print(f'  {largura(linha):5.1f} | {legivel(linha)}')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('patch', nargs='?', default=ROOT / 'patch.json')
    parser.add_argument('gmsg', nargs='?', default=ROOT / 'use.gmsg')
    parser.add_argument('--largura', type=float, default=17.0, help='limite de linha em em')
    parser.add_argument('--tudo', action='store_true', help='listar todas as ocorrências')
    parser.add_argument('--pendentes', action='store_true', help='listar o que falta traduzir')
    parser.add_argument('--id', type=int, help='mostrar uma mensagem, linha a linha')
    args = parser.parse_args()
    sys.stdout.reconfigure(errors='replace')

    patch = mm3d_pack.load_patch(args.patch)
    arquivo = mm3d_pack.GmsgFile.load(args.gmsg)
    if args.id is not None:
        mostrar_mensagem(args.id, patch, arquivo)
        return 0

    esperado = patch.get('source_sha256')
    if esperado and hashlib.sha256(arquivo.archive.original).hexdigest() != esperado:
        print('AVISO: o use.gmsg não é o arquivo para o qual o patch foi feito.\n')

    problemas, pendencias = validar(patch, arquivo, args.largura)
    totais = {}
    for tipo, categorias in (('ERRO', ERROS), ('AVISO', AVISOS)):
        totais[tipo] = 0
        for categoria in categorias:
            itens = sorted(problemas[categoria])
            if not itens:
                continue
            totais[tipo] += len(itens)
            print(f'{tipo}: {TITULOS[categoria]} - {len(itens)} ocorrência(s) '
                  f'em {len({n for n, _ in itens})} mensagem(ns)')
            for numero, texto in itens if args.tudo else itens[:5]:
                print(f'  {numero}: {texto}')

    if args.pendentes:
        for chave, titulo in (('ausentes', 'Mensagens fora do patch'),
                              ('identicos', 'Trechos iguais ao inglês')):
            itens = pendencias[chave]
            print(f'PENDENTE: {titulo} - {len(itens)}')
            for numero, texto in itens if args.tudo else itens[:5]:
                print(f'  {numero}: {texto}')

    print(f'\n{totais["ERRO"]} erro(s), {totais["AVISO"]} aviso(s). '
          f'Fora do patch: {len(pendencias["ausentes"])}; '
          f'trechos iguais ao inglês: {len(pendencias["identicos"])}.')
    return 1 if totais['ERRO'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
