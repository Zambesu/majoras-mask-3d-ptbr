"""Codec do container GMSG (MM3D) e análise do stream de texto.

O container (validado nos três arquivos reais use/usf/uss.gmsg):
  magic 'GMSG' u32 | version u32 (=1) | count u32 | language u32
  count entradas de 20 bytes: key u32 (id nos 16 bits baixos), metadata u32,
  flags u32, offset u32, length u32
  payloads de `length` bytes; offset/length pares.

O texto NÃO é UTF-16 puro: é um stream misto onde
- bytes < 0x80 (exceto 0x7f) são caracteres de texto de 1 byte;
- bytes >= 0x80 iniciam um code unit de 2 bytes (glifo);
- 0x7f inicia uma sequência de controle.

A gramática exata das sequências de controle está implementada em
`gmsg_text.py` (evidência do corpus): `7f` + padding 0x00 quando o `7f` está em
offset PAR + u16 LE comando + N words u16 LE de argumento; comando 0x00 termina
a mensagem. O texto é UTF-8 (ASCII de 1 byte; glifos de 2 bytes). O codec
decodifica e re-encoda 18.246 das 18.456 mensagens byte a byte; as 210
restantes usam comandos raros ainda não mapeados.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, field

MAGIC = 0x47534D47  # 'GMSG'
VERSION = 1
ENTRY = struct.Struct('<IIIII')


@dataclass
class Entry:
    key: int
    metadata: int
    flags: int
    offset: int
    length: int
    payload: bytes = b''

    @property
    def message_id(self) -> int:
        return self.key & 0xFFFF


@dataclass
class Archive:
    language: int
    entries: list[Entry] = field(default_factory=list)
    original: bytes = b''

    @classmethod
    def parse(cls, data: bytes) -> 'Archive':
        if len(data) < 16:
            raise ValueError('GMSG truncado')
        magic, version, count, language = struct.unpack_from('<IIII', data, 0)
        if magic != MAGIC or version != VERSION:
            raise ValueError('Container GMSG não suportado')
        if count == 0 or 16 + count * ENTRY.size > len(data):
            raise ValueError('Tabela de mensagens inválida')
        archive = cls(language=language, original=data)
        for index in range(count):
            key, metadata, flags, offset, length = ENTRY.unpack_from(data, 16 + index * ENTRY.size)
            if offset + length > len(data):
                raise ValueError('Payload fora dos limites')
            archive.entries.append(Entry(key, metadata, flags, offset, length,
                                         data[offset:offset + length]))
        return archive

    def serialize(self) -> bytes:
        """Recria o arquivo preservando ordem, chaves, atributos e payloads."""
        count = len(self.entries)
        table = bytearray(16 + count * ENTRY.size)
        struct.pack_into('<IIII', table, 0, MAGIC, VERSION, count, self.language)
        body = bytearray()
        base = len(table)
        for index, entry in enumerate(self.entries):
            offset = base + len(body)
            payload = entry.payload
            if len(payload) != entry.length:
                raise ValueError(f'Payload {entry.message_id} com tamanho divergente')
            if offset % 2 or len(payload) % 2:
                raise ValueError('GMSG exige offsets e tamanhos pares')
            ENTRY.pack_into(table, 16 + index * ENTRY.size, entry.key, entry.metadata,
                            entry.flags, offset, len(payload))
            body += payload
        return bytes(table + body)


def alignment_stats(payload: bytes) -> tuple[int, int]:
    """(escapes em offset ímpar, quantos deles têm 0x00 como próximo byte)."""
    odd = padded = 0
    for index, value in enumerate(payload):
        if value != 0x7F or index % 2 == 0:
            continue
        odd += 1
        if index + 1 < len(payload) and payload[index + 1] == 0:
            padded += 1
    return odd, padded


def ascii_runs(payload: bytes, minimum: int = 3) -> list[tuple[int, int]]:
    """Runs de ASCII imprimível com pelo menos `minimum` bytes (offset, len)."""
    runs = []
    start = None
    for index, value in enumerate(payload + b'\0'):
        printable = 0x20 <= value <= 0x7E
        if printable and start is None:
            start = index
        elif not printable and start is not None:
            if index - start >= minimum:
                runs.append((start, index - start))
            start = None
    return runs


def corpus_stats(paths: list[str]) -> dict:
    result = {'archives': 0, 'messages': 0, 'odd_escapes': 0, 'odd_padded': 0,
              'roundtrip_ok': 0, 'text_only': 0}
    for path in paths:
        archive = Archive.parse(open(path, 'rb').read())
        result['archives'] += 1
        result['messages'] += len(archive.entries)
        for entry in archive.entries:
            odd, padded = alignment_stats(entry.payload)
            result['odd_escapes'] += odd
            result['odd_padded'] += padded
            if 0x7F not in entry.payload:
                result['text_only'] += 1
        if archive.serialize() == archive.original:
            result['roundtrip_ok'] += 1
    return result
