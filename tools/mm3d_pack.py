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

import ajustes
import gmsg
import gmsg_text


def _sem_repetidos(pares: list) -> dict:
    resultado = dict(pares)
    if len(resultado) != len(pares):
        chaves = [chave for chave, _ in pares]
        raise ValueError(f'chave repetida: {next(c for c in chaves if chaves.count(c) > 1)}')
    return resultado


def load_patch(path: str | Path) -> dict:
    """patch.json com as correções de traducoes/*.json (em ordem de nome) por cima.

    Cada correção é `"id": [todos os trechos]` ou `"id": {"índice": "trecho"}`.
    Correções em traducoes/pos-ajustes/*.json são aplicadas depois dos termos e
    das quebras automáticas. A tabela de nomes em termos.json vem na chave 'termos'.
    """
    path = Path(path)
    patch = json.loads(path.read_text(encoding='utf-8'))
    termos = path.parent / 'termos.json'
    patch['termos'] = json.loads(termos.read_text(encoding='utf-8')) if termos.exists() else []
    messages = patch['messages']
    for extra in sorted(path.parent.glob('traducoes/*.json')):
        changes = json.loads(extra.read_text(encoding='utf-8'), object_pairs_hook=_sem_repetidos)
        for key, change in changes.items():
            if isinstance(change, list):
                messages[key] = change
                continue
            if key not in messages:
                raise ValueError(f'{extra.name}: {key} não está no patch; informe todos os trechos')
            segments = list(messages[key])
            for index, text in change.items():
                if not 0 <= int(index) < len(segments):
                    raise ValueError(f'{extra.name}: {key} não tem o trecho {index}')
                segments[int(index)] = text
            messages[key] = segments
    patch['pos_ajustes'] = [
        json.loads(extra.read_text(encoding='utf-8'), object_pairs_hook=_sem_repetidos)
        for extra in sorted((path.parent / 'traducoes' / 'pos-ajustes').glob('*.json'))
    ]
    return patch


def preparar(arquivo: 'GmsgFile', patch: dict, limite: float = 17.0) -> dict[int, list[str]]:
    """Traduções prontas para aplicar: com os termos e as quebras ajustados."""
    termos = ajustes.Termos(patch.get('termos', []))
    entradas = {e.message_id: e for e in arquivo.archive.entries}
    mensagens = {}
    for chave, segmentos in patch['messages'].items():
        numero = int(chave)
        mensagens[numero] = segmentos
        if numero not in entradas:
            continue
        tokens = gmsg_text.decode(entradas[numero].payload)
        originais = [t.value for t in tokens if t.kind == 'text']
        if len(originais) != len(segmentos):
            continue
        mensagens[numero] = ajustes.reajustar(tokens, originais, termos.aplicar(segmentos),
                                              ajustes.limite_da_mensagem(numero, limite))
    for correcao in patch.get('pos_ajustes', []):
        for chave, mudancas in correcao.items():
            numero = int(chave)
            if numero not in mensagens:
                raise ValueError(f'correção pós-ajustes para mensagem ausente: {numero}')
            segmentos = mensagens[numero]
            for indice, texto in mudancas.items():
                posicao = int(indice)
                if not 0 <= posicao < len(segmentos):
                    raise ValueError(f'{numero}: não tem o trecho {indice}')
                segmentos[posicao] = texto
    return mensagens


def montar(gmsg: str | Path, saida: str | Path, patch: dict) -> dict:
    """Aplica a tradução sobre o use.gmsg e grava o resultado."""
    arquivo = GmsgFile.load(gmsg)
    mensagens = preparar(arquivo, patch)
    validas = {}
    for numero, segmentos in mensagens.items():
        entrada = arquivo.message(numero)
        if entrada is None:
            continue
        try:
            total = sum(1 for t in gmsg_text.decode(entrada.payload) if t.kind == 'text')
        except Exception:
            continue
        if len(segmentos) == total:
            validas[numero] = segmentos
    alteradas = arquivo.translate(validas)
    resultado = arquivo.save(saida)
    return {'alteradas': len(alteradas), 'validadas': resultado['messages'],
            'ignoradas': sorted(mensagens.keys() - validas.keys())}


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
    parser.add_argument('translations', help='patch.json ou JSON {id: texto}')
    parser.add_argument('output')
    args = parser.parse_args()
    file = GmsgFile.load(args.source)
    data = json.loads(Path(args.translations).read_text(encoding='utf-8'))
    if 'messages' in data:
        data = preparar(file, load_patch(args.translations))
    changed = file.translate({int(k): v for k, v in data.items()})
    result = file.save(args.output)
    print(f'traduzidas: {changed}')
    print(f'validação: {result}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
