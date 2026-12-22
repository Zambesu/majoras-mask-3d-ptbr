#!/usr/bin/env python3
"""Instalador com janela da Edição Amanhecer.

Windows: dê dois cliques em Instalar.bat. Linux e macOS: python3 instalador.py
"""
from __future__ import annotations

import hashlib
import os
import queue
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tools'))
import mm3d_pack  # noqa: E402

PACOTE = ROOT / 'Traducao-Amanhecer'
SAIDA = PACOTE / 'romfs' / 'message' / 'us' / 'use.gmsg'
CAMINHO_DEKUI = os.path.join('Dekui', 'user', 'setup', 'original', 'romfs', 'message', 'us',
                             'use.gmsg')
# onde o use.gmsg pode estar em relação à pasta escolhida
SUBPASTAS = ('', 'user/setup/original/romfs/message/us',
             'recompdata/user/setup/original/romfs/message/us',
             'setup/original/romfs/message/us', 'original/romfs/message/us',
             'romfs/message/us', 'message/us', 'us')

AJUDA_TKINTER = """Falta o tkinter, a parte do Python que desenha janelas.

  Fedora:         sudo dnf install python3-tkinter
  Ubuntu/Debian:  sudo apt install python3-tk
  Arch:           sudo pacman -S tk

Ou use o instalador de terminal: python3 install.py"""


def localizar_gmsg(escolha: Path) -> Path | None:
    """Acha o use.gmsg a partir de um arquivo ou de qualquer pasta acima dele."""
    if escolha.is_file():
        return escolha if escolha.name.lower() == 'use.gmsg' else None
    for base in (escolha, escolha / 'dekui', escolha / 'Dekui'):
        for subpasta in SUBPASTAS:
            candidato = base / subpasta / 'use.gmsg'
            if candidato.is_file():
                return candidato
    return None


def conferir_original(caminho: Path, patch: dict) -> bool:
    """Se é exatamente o arquivo para o qual a tradução foi feita."""
    return hashlib.sha256(caminho.read_bytes()).hexdigest() == patch['source_sha256']


def abrir_pasta(pasta: Path) -> None:
    if sys.platform == 'win32':
        os.startfile(pasta)
    else:
        subprocess.Popen(['open' if sys.platform == 'darwin' else 'xdg-open', str(pasta)])


class Instalador:
    FUNDO = '#231a3a'
    CLARO = '#f4f1fa'

    def __init__(self, janela):
        import tkinter as tk
        from tkinter import ttk
        self.tk, self.ttk = tk, ttk
        self.janela = janela
        self.gmsg: Path | None = None
        self.patch = mm3d_pack.load_patch(ROOT / 'patch.json')
        self.fila: queue.Queue = queue.Queue()
        self.escala = janela.winfo_fpixels('1i') / 96
        self.largura = int(560 * self.escala)

        from tkinter import font
        familia = font.nametofont('TkDefaultFont').actual('family')

        janela.title("Majora's Mask 3D - Edição Amanhecer")
        janela.resizable(False, False)
        estilo = ttk.Style(janela)
        if sys.platform != 'win32' and 'clam' in estilo.theme_names():
            estilo.theme_use('clam')
        estilo.configure('Passo.TLabel', font=(familia, 12, 'bold'))
        estilo.configure('Ok.TLabel', foreground='#1b6e2a')
        estilo.configure('Erro.TLabel', foreground='#a4161a')

        cabecalho = tk.Frame(janela, background=self.FUNDO, padx=self.px(20), pady=self.px(14))
        cabecalho.pack(fill='x')
        for texto, fonte in (("Majora's Mask 3D - Edição Amanhecer", (familia, 16, 'bold')),
                             ('Tradução para português do Brasil', (familia, 10))):
            tk.Label(cabecalho, text=texto, font=fonte, background=self.FUNDO,
                     foreground=self.CLARO).pack(anchor='w')
        # mantém a mesma largura em todas as telas
        tk.Frame(cabecalho, width=self.largura, background=self.FUNDO).pack()

        self.corpo = ttk.Frame(janela, padding=self.px(20))
        self.corpo.pack(fill='both', expand=True)
        self.montar_inicio()

    def px(self, valor: int) -> int:
        return int(valor * self.escala)

    def texto(self, pai, conteudo: str, estilo: str = 'TLabel', topo: int = 4):
        rotulo = self.ttk.Label(pai, text=conteudo, style=estilo, justify='left',
                                wraplength=self.largura)
        rotulo.pack(anchor='w', pady=(self.px(topo), 0))
        return rotulo

    def montar_inicio(self) -> None:
        ttk, corpo = self.ttk, self.corpo
        self.texto(corpo, '1. Escolha onde está o seu use.gmsg', 'Passo.TLabel', 0)
        self.texto(corpo, 'Pode escolher a pasta do DekUI inteira: o instalador procura o '
                          'arquivo sozinho. No DekUI ele fica em:')
        caminho = ttk.Entry(corpo)
        caminho.insert(0, CAMINHO_DEKUI)
        caminho.configure(state='readonly')
        caminho.pack(fill='x', pady=(self.px(4), 0))
        self.texto(corpo, 'Não achou? Abra o jogo no DekUI pelo menos uma vez para essa pasta '
                          'ser criada.')
        botoes = ttk.Frame(corpo)
        botoes.pack(anchor='w', pady=(self.px(10), 0))
        self.botao_pasta = ttk.Button(botoes, text='Escolher pasta...', command=self.pedir_pasta)
        self.botao_pasta.pack(side='left')
        self.botao_arquivo = ttk.Button(botoes, text='Escolher arquivo...',
                                        command=self.pedir_arquivo)
        self.botao_arquivo.pack(side='left', padx=(self.px(8), 0))
        self.situacao = self.texto(corpo, 'Nenhum arquivo escolhido.', topo=8)

        ttk.Separator(corpo).pack(fill='x', pady=self.px(16))
        self.texto(corpo, '2. Gere a tradução', 'Passo.TLabel', 0)
        self.texto(corpo, 'Seu arquivo original não é alterado.')
        self.botao_aplicar = ttk.Button(corpo, text='Aplicar tradução', command=self.aplicar,
                                        state='disabled')
        self.botao_aplicar.pack(anchor='w', pady=(self.px(10), 0))
        self.progresso = ttk.Progressbar(corpo, mode='indeterminate', length=self.largura)

    def pedir_pasta(self) -> None:
        from tkinter import filedialog
        pasta = filedialog.askdirectory(parent=self.janela,
                                        title='Pasta do DekUI ou do use.gmsg')
        if pasta:
            self.usar(Path(pasta))

    def pedir_arquivo(self) -> None:
        from tkinter import filedialog
        arquivo = filedialog.askopenfilename(parent=self.janela, title='Escolha o use.gmsg',
                                             filetypes=[('Mensagens do jogo', '*.gmsg'),
                                                        ('Todos os arquivos', '*')])
        if arquivo:
            self.usar(Path(arquivo))

    def usar(self, escolha: Path) -> None:
        self.gmsg = None
        self.botao_aplicar.configure(state='disabled')
        try:
            encontrado = localizar_gmsg(escolha)
            if encontrado is None:
                self.avisar(f'Não encontrei um use.gmsg em:\n{escolha}\nEscolha a pasta do DekUI '
                            'ou o próprio arquivo.', 'Erro.TLabel')
            elif not conferir_original(encontrado, self.patch):
                self.avisar(f'Este arquivo não é o original da versão USA:\n{encontrado}\nEle '
                            'pode ser de outra região ou já estar traduzido.', 'Erro.TLabel')
            else:
                self.gmsg = encontrado
                self.avisar(f'✓ Arquivo original encontrado:\n{encontrado}', 'Ok.TLabel')
                self.botao_aplicar.configure(state='normal')
        except OSError as erro:
            self.avisar(f'Não consegui ler o arquivo: {erro}', 'Erro.TLabel')

    def avisar(self, mensagem: str, estilo: str = 'TLabel') -> None:
        self.situacao.configure(text=mensagem, style=estilo)

    def aplicar(self) -> None:
        for botao in (self.botao_aplicar, self.botao_pasta, self.botao_arquivo):
            botao.configure(state='disabled')
        self.avisar('Gerando a tradução, aguarde alguns segundos...')
        self.progresso.pack(pady=(self.px(10), 0))
        self.progresso.start(12)
        threading.Thread(target=self.gerar, args=(self.gmsg,), daemon=True).start()
        self.janela.after(100, self.aguardar)

    def gerar(self, gmsg: Path) -> None:
        # roda fora da thread da janela: só conversa com ela pela fila
        try:
            SAIDA.parent.mkdir(parents=True, exist_ok=True)
            self.fila.put(mm3d_pack.montar(gmsg, SAIDA, self.patch))
        except Exception as erro:
            self.fila.put(erro)

    def aguardar(self) -> None:
        try:
            resultado = self.fila.get_nowait()
        except queue.Empty:
            self.janela.after(100, self.aguardar)
            return
        self.progresso.stop()
        if isinstance(resultado, Exception):
            self.progresso.pack_forget()
            self.avisar(f'Não deu certo: {resultado}', 'Erro.TLabel')
            for botao in (self.botao_aplicar, self.botao_pasta, self.botao_arquivo):
                botao.configure(state='normal')
            return
        self.montar_fim(resultado)

    def montar_fim(self, resultado: dict) -> None:
        ttk = self.ttk
        for antigo in self.corpo.winfo_children():
            antigo.destroy()
        corpo = self.corpo
        self.texto(corpo, f'✓ Tradução pronta: {resultado["alteradas"]} mensagens.',
                   'Passo.TLabel', 0)
        if resultado['ignoradas']:
            self.texto(corpo, f'{len(resultado["ignoradas"])} mensagens ficaram de fora por '
                              'serem incompatíveis.', 'Erro.TLabel')
        self.texto(corpo, '3. Agora é só colocar no jogo. A pasta gerada é:', 'Passo.TLabel', 14)
        caminho = ttk.Entry(corpo)
        caminho.insert(0, str(PACOTE))
        caminho.configure(state='readonly')
        caminho.pack(fill='x', pady=(self.px(6), 0))
        botoes = ttk.Frame(corpo)
        botoes.pack(anchor='w', pady=(self.px(8), 0))
        ttk.Button(botoes, text='Abrir pasta', command=self.mostrar_pasta).pack(side='left')
        self.botao_copiar = ttk.Button(botoes, text='Copiar caminho', command=self.copiar)
        self.botao_copiar.pack(side='left', padx=(self.px(8), 0))

        abas = ttk.Notebook(corpo)
        abas.pack(fill='x', pady=(self.px(14), 0))
        for titulo, passos in (
                ('DekUI 2.0 ou mais novo', (
                    'a) Abra o DekUI e aperte F1 (no Mac, Fn+F1).',
                    'b) Vá em General > Fan translation > Import translation folder...',
                    'c) Escolha a pasta Traducao-Amanhecer mostrada acima.',
                    'd) Feche e abra o jogo de novo.',
                    'Algumas mensagens de funções do próprio DekUI, como o Classic Saving, '
                    'continuam em inglês.')),
                ('Citra, Azahar ou DekUI 1.x', (
                    'a) No emulador, clique com o botão direito no jogo e abra a pasta de mods.',
                    'b) Copie a pasta romfs de dentro de Traducao-Amanhecer para lá.',
                    'c) O arquivo deve ficar em load/mods/0004000000125500/romfs/message/us/',
                    'd) Abra o jogo.'))):
            aba = ttk.Frame(abas, padding=self.px(12))
            abas.add(aba, text=titulo)
            for passo in passos:
                rotulo = self.texto(aba, passo)
                rotulo.configure(wraplength=self.largura - self.px(30))

    def mostrar_pasta(self) -> None:
        try:
            abrir_pasta(PACOTE)
        except OSError as erro:
            from tkinter import messagebox
            messagebox.showinfo('Abrir pasta', f'Abra manualmente:\n{PACOTE}\n\n({erro})',
                                parent=self.janela)

    def copiar(self) -> None:
        self.janela.clipboard_clear()
        self.janela.clipboard_append(str(PACOTE))
        self.botao_copiar.configure(text='Copiado!')


def main() -> int:
    try:
        import tkinter as tk
        from tkinter import messagebox
    except ImportError:
        print(AJUDA_TKINTER)
        return 1
    if sys.platform == 'win32':
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)  # evita texto borrado
        except (AttributeError, OSError):
            pass
    janela = tk.Tk()
    try:
        Instalador(janela)
    except Exception as erro:
        janela.withdraw()
        messagebox.showerror('Instalador', f'Não consegui abrir o instalador:\n{erro}\n\n'
                                           'Baixe o projeto de novo e extraia todos os arquivos.')
        return 1
    janela.mainloop()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
