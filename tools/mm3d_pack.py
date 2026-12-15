"""Patch seguro de mensagens GMSG do MM3D (para tradução PT-BR).

- Decodifica cada mensagem em tokens (texto UTF-8 + comandos de controle).
- Substitui apenas o texto, preservando TODOS os comandos e sua ordem.
- Realoca o payload no fim do arquivo e atualiza offset/length da entrada,
  como o importador do DekUI faz (nunca sobrescreve outro payload).
- Valida o resultado re-parseando e decodificando todas as mensagens.

Uso como biblioteca:
    archive = GmsgFile.load(path)
    archive.translate({22300: 'Novo Jogo', 22313: 'Jogo salvo.'})
    archive.save(destino)

Regra: não traduza sequências de controle; a ferramenta as copia intactas.
"""
from __future__ import annotations

import json
import struct
from pathlib import Path

import gmsg
import gmsg_text


class GmsgFile:
    def __init__(self, archive: gmsg.Archive):
        self.archive = archive
        self.changed: set[int] = set()

    @classmethod
    def load(cls, path: str | Path) -> 'GmsgFile':
        return cls(gmsg.Archive.parse(Path(path).read_bytes()))

    def message(self, message_id: int) -> gmsg.Entry | None:
        for entry in self.archive.entries:
            if entry.message_id == message_id:
                return entry
        return None

    def translate(self, translations: dict[int, str | list[str]]) -> list[int]:
        """Aplica traduções e devolve os IDs efetivamente alterados.

        O valor pode ser uma string (distribuída entre os segmentos) ou uma
        lista com um texto por segmento de texto original, o que mantém cada
        destaque (cor, sublinhado, nome próprio) sobre o termo correto.
        """
        changed = []
        for message_id, text in translations.items():
            entry = self.message(message_id)
            if entry is None:
                raise KeyError(f'mensagem {message_id} inexistente')
            tokens = gmsg_text.decode(entry.payload)
            # Mantém a ordem dos comandos e distribui o texto novo entre os
            # segmentos de texto originais, para preservar quebras de linha.
            positions = [i for i, token in enumerate(tokens) if token.kind == 'text']
            if isinstance(text, list):
                if len(text) != len(positions):
                    raise ValueError(f'{message_id}: esperados {len(positions)} segmentos, recebidos {len(text)}')
                out = []
                segment = 0
                for token in tokens:
                    if token.kind == 'text':
                        out.append(gmsg_text.Token('text', text[segment]))
                        segment += 1
                    else:
                        out.append(token)
            elif len(positions) <= 1:
                out = [gmsg_text.Token('text', text) if token.kind == 'text' else token
                       for token in tokens]
                if not positions:
                    out.insert(0, gmsg_text.Token('text', text))
            else:
                weights = [max(1, len(tokens[i].value)) for i in positions]
                total = sum(weights)
                words = text.split(' ')
                chunks, used = [], 0
                for index, weight in enumerate(weights):
                    remaining = len(weights) - index - 1
                    take = max(1, round(len(words) * weight / total))
                    if remaining == 0:
                        take = len(words) - used
                    take = min(take, len(words) - used - remaining)
                    chunks.append(' '.join(words[used:used + take]))
                    used += take
                out = []
                segment = 0
                for token in tokens:
                    if token.kind == 'text':
                        out.append(gmsg_text.Token('text', chunks[segment]))
                        segment += 1
                    else:
                        out.append(token)
            capacity = max(entry.length, len(gmsg_text.encode(out)))
            capacity = (capacity + 3) & ~3
            payload = gmsg_text.encode(out, capacity)
            if payload != entry.payload:
                entry.payload = payload
                entry.length = capacity
                self.changed.add(message_id)
                changed.append(message_id)
        return changed

    def rebuild(self) -> bytes:
        """Reescreve a tabela e realoca payloads alterados ao fim do arquivo."""
        data = bytearray(self.archive.original)
        for index, entry in enumerate(self.archive.entries):
            if entry.message_id not in self.changed:
                continue
            while len(data) % 4:
                data.append(0)
            offset = len(data)
            data += entry.payload
            struct.pack_into('<II', data, 16 + index * 20 + 12, offset, len(entry.payload))
        return bytes(data)

    def validate(self) -> dict:
        rebuilt = self.rebuild()
        check = gmsg.Archive.parse(rebuilt)
        if [e.message_id for e in check.entries] != [e.message_id for e in self.archive.entries]:
            raise ValueError('IDs alterados no rebuild')
        for before, after in zip(self.archive.entries, check.entries):
            if (before.metadata, before.flags) != (after.metadata, after.flags):
                raise ValueError(f'atributos alterados em {before.message_id}')
            if before.message_id in self.changed:
                gmsg_text.decode(after.payload)
            elif after.payload != before.payload:
                raise ValueError(f'mensagem não alterada mudou: {before.message_id}')
        return {'messages': len(check.entries), 'changed': len(self.changed),
                'bytes': len(rebuilt)}

    def save(self, path: str | Path) -> dict:
        result = self.validate()
        Path(path).write_bytes(self.rebuild())
        return result


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('translations', help='JSON {id: texto}')
    parser.add_argument('output')
    args = parser.parse_args()
    file = GmsgFile.load(args.source)
    translations = {int(k): v for k, v in json.loads(Path(args.translations).read_text()).items()}
    changed = file.translate(translations)
    result = file.save(args.output)
    print(f'traduzidas: {changed}')
    print(f'validação: {result}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
