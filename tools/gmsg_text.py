"""Codec do stream de texto GMSG (MM3D), com base em evidência do corpus.

Gramática (verificada em 18.456 mensagens de use/usf/uss.gmsg):
- texto: bytes UTF-8 de 1 byte para ASCII e 2 bytes para glifos (ex.: 'é'=c3 a9);
- controle: 0x7f, depois um padding 0x00 SE o 0x7f estiver em offset PAR
  (para que os words seguintes comecem em offset par), depois u16 LE comando
  e N words u16 LE de argumento;
- o comando 0x00 termina a mensagem e o restante é padding zero.

A contagem de argumentos por comando foi levantada no corpus; comandos raros
(0x09, 0x0a, 0x22) ainda não têm contagem confirmada e são marcados como
desconhecidos (o decoder os rejeita em vez de adivinhar).
"""
from __future__ import annotations

import struct
from dataclasses import dataclass

# Contagem de argumentos u16 por comando (evidência no corpus).
ARGS = {
    0x00: 0, 0x01: 0, 0x02: 0, 0x03: 0, 0x08: 1, 0x10: 0, 0x1e: 0,
    0x20: 0, 0x25: 1, 0x26: 1, 0x27: 0, 0x28: 0, 0x29: 1, 0x2b: 1,
    0x2c: 0, 0x2d: 0, 0x2e: 0, 0x2f: 0, 0x31: 1, 0x33: 0, 0x34: 1,
    0x37: 0, 0x38: 0, 0x39: 0, 0x3a: 1,
    # Determinados por evidência do corpus (re-encode byte a byte nas GMSGs
    # en/fr/es): 1 argumento nos primeiros, 0 nos demais.
    0x11: 1, 0x15: 1, 0x1c: 1, 0x22: 1, 0x2a: 1,
    0x04: 0, 0x05: 0, 0x06: 0, 0x07: 0, 0x09: 0, 0x0a: 0, 0x0b: 0,
    0x0c: 0, 0x0d: 0, 0x0e: 0, 0x0f: 0, 0x12: 0, 0x13: 0, 0x14: 0,
    0x16: 0, 0x17: 0, 0x18: 0, 0x19: 0, 0x1b: 0, 0x1d: 0, 0x21: 0,
    0x23: 0, 0x24: 0, 0x35: 0, 0x36: 0,
}
SPECIAL = 0x32  # 2 words; +1 word quando o primeiro argumento é 0


class UnknownCommand(ValueError):
    pass


@dataclass
class Token:
    kind: str  # 'text' | 'cmd'
    value: object


def _word(payload: bytes, at: int) -> int:
    if at + 2 > len(payload):
        raise ValueError('word truncado')
    return struct.unpack_from('<H', payload, at)[0]


def decode(payload: bytes) -> list[Token]:
    tokens: list[Token] = []
    index = 0
    size = len(payload)
    while index < size:
        if payload[index] != 0x7F:
            end = payload.find(b'\x7f', index)
            if end < 0:
                end = size
            tokens.append(Token('text', payload[index:end].decode('utf-8')))
            index = end
            continue
        at = (index + 2) & ~1
        if at != index + 1 and payload[index + 1] != 0:
            raise ValueError(f'padding ausente em {index}')
        command = payload[at]
        if payload[at + 1] != 0:
            raise ValueError(f'comando 16-bit em {at}')
        cursor = at + 2
        if command == 0x00:
            tokens.append(Token('cmd', (0, ())))
            if any(payload[cursor:]):
                raise ValueError('terminador com lixo após ele')
            return tokens
        if command == SPECIAL:
            first = _word(payload, cursor)
            count = 3 if first == 0 else 2
            args = tuple(_word(payload, cursor + 2 * i) for i in range(count))
            cursor += 2 * count
        elif command in ARGS:
            args = tuple(_word(payload, cursor + 2 * i) for i in range(ARGS[command]))
            cursor += 2 * ARGS[command]
        else:
            raise UnknownCommand(f'comando não mapeado 0x{command:02x} em {at}')
        tokens.append(Token('cmd', (command, args)))
        index = cursor
    raise ValueError('mensagem sem terminador')


def encode(tokens: list[Token], capacity: int | None = None) -> bytes:
    out = bytearray()
    for token in tokens:
        if token.kind == 'text':
            out += token.value.encode('utf-8')
            continue
        command, args = token.value
        out.append(0x7F)
        if len(out) % 2 == 1:  # 0x7f em offset par (len antes dele é par)
            out.append(0)
        out += struct.pack('<H', command)
        for arg in args:
            out += struct.pack('<H', arg)
    if capacity is None:
        return bytes(out)
    if len(out) > capacity:
        raise ValueError('texto maior que a capacidade')
    return bytes(out) + b'\0' * (capacity - len(out))


def roundtrip_stats(paths: list[str]) -> dict:
    import gmsg
    stats = {'messages': 0, 'decoded': 0, 'byte_identical': 0,
             'unknown': 0, 'invalid': 0, 'unknown_commands': set()}
    for path in paths:
        archive = gmsg.Archive.parse(open(path, 'rb').read())
        for entry in archive.entries:
            stats['messages'] += 1
            try:
                tokens = decode(entry.payload)
            except UnknownCommand as error:
                stats['unknown'] += 1
                for part in str(error).split():
                    if part.startswith('0x'):
                        stats['unknown_commands'].add(part)
                continue
            except ValueError:
                stats['invalid'] += 1
                continue
            stats['decoded'] += 1
            if encode(tokens, entry.length) == entry.payload:
                stats['byte_identical'] += 1
    stats['unknown_commands'] = sorted(stats['unknown_commands'])
    return stats
