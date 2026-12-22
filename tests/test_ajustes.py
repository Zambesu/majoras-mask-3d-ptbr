"""python -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import ajustes  # noqa: E402
import mm3d_pack  # noqa: E402
import gmsg_text  # noqa: E402
from gmsg_text import Token  # noqa: E402

TERMOS = ajustes.Termos([
    ['Great Bay', 'Grande Baía', 'f', True],
    ['Clock Tower', 'Torre do Relógio', 'f', True],
])


def montar(*partes):
    """Trechos viram texto; inteiros viram comandos."""
    return [Token('text', p) if isinstance(p, str) else Token('cmd', (p, ())) for p in partes]


class TestAjustes(unittest.TestCase):
    def test_plural_traduzido_fica_alinhado(self):
        bloco = '\x07\x00Rupee\x00Rupees\x00\x00, certo?'
        self.assertEqual(ajustes.traduzir_plural(bloco),
                         '\x07\x00Rúpia\x00\x00Rúpias\x00, certo?')

    def test_artigo_concorda_mesmo_no_trecho_anterior(self):
        self.assertEqual(TERMOS.aplicar(['Volte ao mar em ', 'Great Bay', '!']),
                         ['Volte ao mar na ', 'Grande Baía', '!'])

    def test_nome_partido_entre_dois_trechos(self):
        self.assertEqual(TERMOS.aplicar(['no topo do Clock', ' Tower']),
                         ['no topo da Torre', ' do Relógio'])

    def test_quebra_so_move_palavras_em_quebra_simples(self):
        longa = 'uma frase comprida demais para caber nesta linha'
        original = ['x' * 10, 'y']
        novo = [longa, 'sim']
        simples = ajustes.reajustar(montar(original[0], 1, original[1], 0), original, novo)
        self.assertEqual(' '.join(simples), f'{longa} sim')
        self.assertLessEqual(max(map(ajustes.largura, simples)), 17)
        troca_de_cor = montar(original[0], 0x3a, 1, original[1], 0)
        self.assertEqual(ajustes.reajustar(troca_de_cor, original, novo), novo)

    def test_descricao_de_item_usa_caixa_mais_estreita(self):
        linha = 'A espada confiável que você conhece.'
        self.assertGreater(ajustes.largura(linha), ajustes.limite_da_mensagem(6020))
        self.assertLess(ajustes.largura(linha), ajustes.limite_da_mensagem(1563) + 0.5)

    def test_menu_de_escolha_nao_e_reorganizado(self):
        segmentos = ['\x02\x00uma opção comprida demais para caber na linha', 'Não']
        tokens = montar(0x2f, segmentos[0], 1, segmentos[1], 0)
        self.assertEqual(ajustes.reajustar(tokens, ['a', 'b'], segmentos), segmentos)

    def test_pos_ajustes_aplicados_depois_da_preparacao(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            traducoes = raiz / 'traducoes'
            pos_ajustes = traducoes / 'pos-ajustes'
            pos_ajustes.mkdir(parents=True)
            (raiz / 'patch.json').write_text(
                json.dumps({'messages': {'1': ['base']}}), encoding='utf-8')
            (raiz / 'termos.json').write_text('[]', encoding='utf-8')
            (traducoes / '01-base.json').write_text(
                json.dumps({'1': {'0': 'intermediário'}}), encoding='utf-8')
            (pos_ajustes / '01-final.json').write_text(
                json.dumps({'1': {
                    '0': 'frase final muito comprida que não deve ser redistribuída'
                }}), encoding='utf-8')

            patch = mm3d_pack.load_patch(raiz / 'patch.json')
            tokens = montar('x' * 10, 1, 'y', 0)
            entrada = SimpleNamespace(message_id=1, payload=gmsg_text.encode(tokens))
            arquivo = SimpleNamespace(archive=SimpleNamespace(entries=[entrada]))
            resultado = mm3d_pack.preparar(arquivo, patch)

        self.assertEqual(resultado[1][0],
                         'frase final muito comprida que não deve ser redistribuída')


if __name__ == '__main__':
    unittest.main()
