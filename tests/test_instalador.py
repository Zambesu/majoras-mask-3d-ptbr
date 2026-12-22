"""python -m unittest discover tests"""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import instalador  # noqa: E402


class TestInstalador(unittest.TestCase):
    def test_acha_o_use_gmsg_a_partir_de_pastas_acima(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = Path(pasta) / 'Dekui'
            arquivo = raiz / 'user/setup/original/romfs/message/us/use.gmsg'
            arquivo.parent.mkdir(parents=True)
            arquivo.write_bytes(b'x')
            for escolha in (Path(pasta), raiz, raiz / 'user', raiz / 'user/setup/original',
                            arquivo.parent, arquivo):
                self.assertEqual(instalador.localizar_gmsg(escolha), arquivo, escolha)
            self.assertIsNone(instalador.localizar_gmsg(raiz / 'outra'))

    def test_recusa_arquivo_que_nao_e_o_original(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / 'use.gmsg'
            arquivo.write_bytes(b'original')
            patch = {'source_sha256': hashlib.sha256(b'original').hexdigest()}
            self.assertTrue(instalador.conferir_original(arquivo, patch))
            arquivo.write_bytes(b'traduzido')
            self.assertFalse(instalador.conferir_original(arquivo, patch))


if __name__ == '__main__':
    unittest.main()
