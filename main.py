from __future__ import annotations
from pathlib import Path
from typing import Dict
import customtkinter as ctk
from PIL import Image
from tkinter import filedialog, messagebox
import config as cfg
from config import RF5_MapeamentoInstrumento, RF9_Configuracao
from logic import GeradorMusical, ReprodutorMidi


# ---------------------------------------------------------------------------
# Interface Modernizada
# ---------------------------------------------------------------------------
class InterfaceUsuario:
    DIRETORIO_ICONES = Path(__file__).parent / "assets" / "icons"

    def __init__(
        self,
        janela_raiz: ctk.CTk,
        gerador: GeradorMusical,
        reprodutor: ReprodutorMidi,
        mapeamento: RF5_MapeamentoInstrumento,
    ) -> None:
        """
        Interface principal responsável pela usabilidade e feedback visual.
        Recebe as dependências de lógica via injeção para manter baixo acoplamento.
        """
        # (fatores externos) ao abrir a janela definimos
        # aparência/tema para sustentar a qualidade percebida pelos usuários sem tocar na
        # lógica musical interna.
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.janela_raiz = janela_raiz
        self.gerador = gerador
        self.reprodutor = reprodutor
        self.mapeamento = mapeamento

        self.janela_raiz.title("Gerador Musical")
        self.janela_raiz.geometry(f"{cfg.JANELA_LARGURA_INICIAL}x{cfg.JANELA_ALTURA_INICIAL}")
        self.janela_raiz.minsize(cfg.JANELA_LARGURA_MINIMA, cfg.JANELA_ALTURA_MINIMA)

        self.icones = self._carregar_icones()

        self._construir_cabecalho_configuracoes()
        self._construir_area_trabalho()
        self._construir_barra_inferior()

    # --------------------- Auxiliares de layout ---------------------
    def _construir_cabecalho_configuracoes(self) -> None:
        self.quadro_superior = ctk.CTkFrame(self.janela_raiz, fg_color="transparent")
        self.quadro_superior.pack(
            fill="x",
            padx=cfg.PADDING_JANELA_HORIZONTAL,
            pady=cfg.PADDING_JANELA_VERTICAL,
        )
        for coluna in cfg.COLUNAS_CABECALHO:
            self.quadro_superior.grid_columnconfigure(coluna, weight=cfg.PESO_GRID_PADRAO, uniform="cfg")

        self.controlador_bpm = self._construir_cartao_controle(
            column=cfg.COLUNA_CONTROLE_BPM,
            title="BPM",
            icon_key="onda",
            builder=lambda parent: ctk.CTkSlider(
                parent,
                from_=cfg.SLIDER_BPM_MINIMO,
                to=cfg.SLIDER_BPM_MAXIMO,
                number_of_steps=cfg.SLIDER_BPM_PASSOS,
                command=self.ao_alterar_bpm,
            ),
        )
        self.controlador_bpm.set(self.gerador.configuracao.bpm)

        self.opcao_instrumento = self._construir_cartao_controle(
            column=cfg.COLUNA_CONTROLE_INSTRUMENTO,
            title="Instrumento",
            icon_key="instrumento",
            builder=lambda parent: ctk.CTkOptionMenu(parent, values=self.mapeamento.option_list, command=self.ao_alterar_instrumento),
        )
        default_name = self.mapeamento.option_list[cfg.INDICE_PRIMEIRO_ITEM]
        self.opcao_instrumento.set(default_name)
        self.gerador.configuracao.atualizar_instrumento(self.mapeamento.programa_por_nome(default_name))

        def volume_e_oitava(parent: ctk.CTkFrame) -> ctk.CTkFrame:
            envoltorio = ctk.CTkFrame(parent, fg_color="transparent")
            self.controlador_volume = ctk.CTkSlider(
                envoltorio,
                from_=cfg.VOLUME_MINIMO,
                to=cfg.VOLUME_MAXIMO,
                command=self.ao_alterar_volume,
            )
            self.controlador_volume.set(self.gerador.configuracao.volume)
            self.controlador_volume.pack(
                fill="x",
                padx=cfg.PADDING_VOLUME_HORIZONTAL,
                pady=(
                    cfg.PADDING_VOLUME_VERTICAL_SUPERIOR,
                    cfg.PADDING_VOLUME_VERTICAL_INFERIOR,
                ),
            )
            self.opcao_oitava = ctk.CTkOptionMenu(
                envoltorio,
                values=[
                    str(i)
                    for i in range(
                        cfg.OITAVA_MINIMA,
                        cfg.OITAVA_MAXIMA + cfg.AJUSTE_OITAVA_UNITARIO,
                    )
                ],
                command=self.ao_alterar_oitava,
                width=cfg.LARGURA_OPCAO_OITAVA,
            )
            self.opcao_oitava.set(str(self.gerador.configuracao.oitava))
            self.opcao_oitava.pack(padx=cfg.PADDING_VOLUME_HORIZONTAL)
            return envoltorio

        self._construir_cartao_controle(
            column=cfg.COLUNA_CONTROLE_VOLUME_OITAVA,
            title="Volume & Oitava",
            icon_key="volume",
            builder=volume_e_oitava,
        )

    def _construir_area_trabalho(self) -> None:
        # Estrutura o editor como um fluxo visual: editor em destaque e legenda ao lado,
        # apoiando o modelo mental de texto e comandos musicais.
        container = ctk.CTkFrame(self.janela_raiz, fg_color="transparent")
        container.pack(
            fill="both",
            expand=True,
            padx=cfg.PADDING_CONTEUDO_HORIZONTAL,
            pady=(cfg.PADDING_CARTAO_CONTEUDO_SUPERIOR, cfg.PADDING_CONTEUDO_INFERIOR),
        )
        container.grid_columnconfigure(cfg.COLUNA_EDITOR, weight=cfg.PESO_GRID_EDITOR)
        container.grid_columnconfigure(cfg.COLUNA_LEGENDA, weight=cfg.PESO_GRID_LEGENDA)
        container.grid_rowconfigure(cfg.LINHA_UNICA, weight=cfg.PESO_GRID_PADRAO)

        quadro_editor = ctk.CTkFrame(container, corner_radius=cfg.CORNER_RAIO_PADRAO)
        quadro_editor.grid(
            row=cfg.LINHA_UNICA,
            column=cfg.COLUNA_EDITOR,
            sticky="nsew",
            padx=(cfg.PADDING_CARTAO_CONTEUDO_SUPERIOR, cfg.PADDING_EDITOR_COLUNA_DIREITA),
        )

        titulo_editor = ctk.CTkLabel(
            quadro_editor,
            text="Caixa de Texto",
            font=("Roboto", cfg.FONTE_EDITOR_TITULO_TAMANHO, "bold"),
            anchor="w",
        )
        titulo_editor.pack(
            fill="x",
            padx=cfg.PADDING_EDITOR_HORIZONTAL,
            pady=(cfg.PADDING_EDITOR_TITULO_SUPERIOR, cfg.PADDING_EDITOR_TITULO_INFERIOR),
        )
        self.caixa_texto = ctk.CTkTextbox(
            quadro_editor,
            font=("Consolas", cfg.FONTE_TEXTO_AREA_TAMANHO),
            corner_radius=cfg.CORNER_RAIO_CAIXA_TEXTO,
            border_width=cfg.BORDA_SEM_LINHA,
        )
        self.caixa_texto.pack(
            fill="both",
            expand=True,
            padx=cfg.PADDING_EDITOR_HORIZONTAL,
            pady=(cfg.PADDING_EDITOR_TEXTO_SUPERIOR, cfg.PADDING_EDITOR_TEXTO_INFERIOR),
        )

        quadro_legenda = ctk.CTkFrame(container, corner_radius=cfg.CORNER_RAIO_LEGENDA)
        quadro_legenda.grid(row=cfg.LINHA_UNICA, column=cfg.COLUNA_LEGENDA, sticky="nsew")
        ctk.CTkLabel(
            quadro_legenda,
            text="Legenda Musical",
            font=("Roboto", cfg.FONTE_LEGENDA_TITULO_TAMANHO, "bold"),
            anchor="w",
        ).pack(
            fill="x",
            padx=cfg.PADDING_LEGENDA_TITULO_HORIZONTAL,
            pady=(cfg.PADDING_LEGENDA_TITULO_SUPERIOR, cfg.PADDING_LEGENDA_TITULO_INFERIOR),
        )
        self.quadro_legenda = ctk.CTkScrollableFrame(
            quadro_legenda,
            corner_radius=cfg.CORNER_RAIO_LEGENDA_SCROLL,
            height=cfg.ALTURA_SCROLL_LEGENDA,
        )
        self.quadro_legenda.pack(
            fill="both",
            expand=True,
            padx=cfg.PADDING_LEGENDA_FRAME_HORIZONTAL,
            pady=(cfg.PADDING_LEGENDA_FRAME_SUPERIOR, cfg.PADDING_LEGENDA_FRAME_INFERIOR),
        )
        self._construir_legenda_notas()

    def _construir_barra_inferior(self) -> None:
        # Os botões expõem ações críticas (carregar, salvar, tocar, parar) e também servem para
        # acionar testes manuais ou fluxos guiados durante ajustes de interface.
        self.quadro_botoes = ctk.CTkFrame(self.janela_raiz, height=cfg.ALTURA_BARRA_BOTOES, fg_color="#151515")
        self.quadro_botoes.pack(fill="x", side="bottom")

        self.botao_carregar = self._criar_botao(self.quadro_botoes, "Carregar TXT", "abrir", self.carregar_txt, side="left")
        self.botao_salvar = self._criar_botao(self.quadro_botoes, "Salvar TXT", "salvar", self.salvar_txt, side="left")
        self.botao_exportar = self._criar_botao(
            self.quadro_botoes,
            "Exportar MIDI",
            "seta_direita",
            self.exportar_midi,
            side="left",
            fg_color="#1F6AA5",
            hover_color="#174F7C",
        )
        self.botao_parar = self._criar_botao(
            self.quadro_botoes,
            "Parar",
            "parar",
            self.parar,
            side="right",
            fg_color="#C0392B",
            hover_color="#922B21",
        )
        self.botao_tocar = self._criar_botao(
            self.quadro_botoes,
            "Tocar",
            "tocar",
            self.tocar,
            side="right",
            fg_color="#1F6AA5",
            hover_color="#174F7C",
        )
        self.botao_pausar = self._criar_botao(
            self.quadro_botoes,
            "⏸ Pausar",
            "tocar",
            self.alternar_pausa,
            side="right",
            fg_color="#F39C12",
            hover_color="#D68910",
        )

    def _construir_cartao_controle(self, column: int, title: str, icon_key: str, builder) -> ctk.CTkBaseClass:
        card = ctk.CTkFrame(self.quadro_superior, corner_radius=cfg.CORNER_RAIO_PADRAO)
        card.grid(row=cfg.LINHA_UNICA, column=column, padx=cfg.PADDING_CARTAO_ENTRE, sticky="nsew")
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(
            fill="x",
            padx=cfg.PADDING_CARTAO_HEADER_HORIZONTAL,
            pady=(cfg.PADDING_CARTAO_HEADER_SUPERIOR, cfg.PADDING_CARTAO_HEADER_INFERIOR),
        )
        icon = self.icones.get(icon_key)
        if icon:
            ctk.CTkLabel(header, image=icon, text="").pack(side="left")
        ctk.CTkLabel(
            header,
            text=title,
            font=("Roboto", cfg.FONTE_CARTAO_TITULO_TAMANHO, "bold"),
            anchor="w",
        ).pack(side="left", padx=(cfg.PADDING_CARTAO_TITULO_LABEL, cfg.PADDING_CARTAO_CONTEUDO_SUPERIOR))
        widget = builder(card)
        widget.pack(
            fill="x",
            padx=cfg.PADDING_CARTAO_CONTEUDO_HORIZONTAL,
            pady=(cfg.PADDING_CARTAO_CONTEUDO_SUPERIOR, cfg.PADDING_CARTAO_CONTEUDO_INFERIOR),
        )
        return widget

    def _construir_legenda_notas(self) -> None:
        dados_legenda = [
            ("nota_a", "A-G / a-g", "Geram notas conforme a oitava atual"),
            ("nota_ponto_virgula", ";", "Cria pausas seguindo o BPM"),
            ("nota_espaco", "Espaço", "Dobra o volume e repete a última nota"),
            ("nota_interrogacao", "?", "Sorteia uma nota aleatória"),
            ("nota_h", "O / I / U", "Repete a última nota ou aciona o telefone"),
            ("nota_nova_linha", "Enter", "Escolhe um instrumento aleatório"),
            ("nota_mais", "+ / -", "Ajusta a oitava em tempo real"),
            ("nota_bpm", "BPM+", "Aumenta o andamento (tempo)"),
        ]
        for chave, rotulo, descricao in dados_legenda:
            linha = ctk.CTkFrame(self.quadro_legenda, fg_color="#1F1F1F", corner_radius=cfg.CORNER_RAIO_LEGENDA_ITEM)
            linha.pack(
                fill="x",
                padx=cfg.PADDING_LEGENDA_ITEM_HORIZONTAL,
                pady=cfg.PADDING_LEGENDA_ITEM_VERTICAL,
            )
            icone = self.icones.get(chave)
            if icone:
                ctk.CTkLabel(linha, image=icone, text="").pack(
                    side="left",
                    padx=cfg.PADDING_LEGENDA_ICONE,
                    pady=cfg.PADDING_LEGENDA_ICONE,
                )
            quadro_texto = ctk.CTkFrame(linha, fg_color="transparent")
            quadro_texto.pack(
                side="left",
                fill="both",
                expand=True,
                padx=cfg.PADDING_LEGENDA_TEXTO_HORIZONTAL,
                pady=cfg.PADDING_LEGENDA_TEXTO_VERTICAL,
            )
            ctk.CTkLabel(
                quadro_texto,
                text=rotulo,
                font=("Roboto", cfg.FONTE_LEGENDA_ROTULO_TAMANHO, "bold"),
                anchor="w",
            ).pack(anchor="w")
            ctk.CTkLabel(
                quadro_texto,
                text=descricao,
                font=("Roboto", cfg.FONTE_LEGENDA_DESCRICAO_TAMANHO),
                text_color="#B0B0B0",
                anchor="w",
                wraplength=cfg.LEGENDA_WRAP_LENGTH,
            ).pack(anchor="w")

    def _carregar_icones(self) -> Dict[str, ctk.CTkImage]:
        especificacoes = {
            "tocar": cfg.TAMANHO_ICONE_MEDIO,
            "parar": cfg.TAMANHO_ICONE_MEDIO,
            "abrir": cfg.TAMANHO_ICONE_PEQUENO,
            "salvar": cfg.TAMANHO_ICONE_PEQUENO,
            "midi": cfg.TAMANHO_ICONE_PEQUENO,
            "onda": cfg.TAMANHO_ICONE_PEQUENO,
            "instrumento": cfg.TAMANHO_ICONE_PEQUENO,
            "volume": cfg.TAMANHO_ICONE_PEQUENO,
            "seta_direita": cfg.TAMANHO_ICONE_PEQUENO,
            "nota_a": cfg.TAMANHO_ICONE_GRANDE,
            "nota_b": cfg.TAMANHO_ICONE_GRANDE,
            "nota_c": cfg.TAMANHO_ICONE_GRANDE,
            "nota_d": cfg.TAMANHO_ICONE_GRANDE,
            "nota_e": cfg.TAMANHO_ICONE_GRANDE,
            "nota_f": cfg.TAMANHO_ICONE_GRANDE,
            "nota_g": cfg.TAMANHO_ICONE_GRANDE,
            "nota_h": cfg.TAMANHO_ICONE_GRANDE,
            "nota_ponto_virgula": cfg.TAMANHO_ICONE_GRANDE,
            "nota_espaco": cfg.TAMANHO_ICONE_GRANDE,
            "nota_mais": cfg.TAMANHO_ICONE_GRANDE,
            "nota_menos": cfg.TAMANHO_ICONE_GRANDE,
            "nota_interrogacao": cfg.TAMANHO_ICONE_GRANDE,
            "nota_nova_linha": cfg.TAMANHO_ICONE_GRANDE,
            "nota_bpm": cfg.TAMANHO_ICONE_GRANDE,
        }
        mapa_arquivos = {
            "tocar": "play",
            "parar": "stop",
            "abrir": "open",
            "salvar": "save",
            "midi": "midi",
            "onda": "wave",
            "instrumento": "instrument",
            "volume": "volume",
            "seta_direita": "arrow_right",
            "nota_a": "note_a",
            "nota_b": "note_b",
            "nota_c": "note_c",
            "nota_d": "note_d",
            "nota_e": "note_e",
            "nota_f": "note_f",
            "nota_g": "note_g",
            "nota_h": "note_h",
            "nota_ponto_virgula": "note_semicolon",
            "nota_espaco": "note_space",
            "nota_mais": "note_plus",
            "nota_menos": "note_minus",
            "nota_interrogacao": "note_question",
            "nota_nova_linha": "note_newline",
            "nota_bpm": "note_bpm",
        }
        icones: Dict[str, ctk.CTkImage] = {}
        for chave, tamanho in especificacoes.items():
            nome_arquivo = mapa_arquivos.get(chave, chave)
            caminho = self.DIRETORIO_ICONES / f"{nome_arquivo}.png"
            if caminho.exists():
                icones[chave] = ctk.CTkImage(Image.open(caminho), size=tamanho)
        if not icones:
            print("Aviso: ícones não encontrados em assets/icons. Execute play_sample_cli.py para gerá-los.")
        return icones

    def _criar_botao(
        self,
        master: ctk.CTkFrame,
        text: str,
        icon_key: str,
        command,
        side: str = "left",
        fg_color: str | None = None,
        hover_color: str | None = None,
    ) -> ctk.CTkButton:
        image = self.icones.get(icon_key)
        botao = ctk.CTkButton(
            master,
            text=text,
            command=command,
            image=image,
            compound="left",
            height=cfg.ALTURA_BOTAO_PADRAO,
            font=("Roboto", cfg.FONTE_BOTAO_TAMANHO, "bold"),
            cursor="hand2",
        )
        if fg_color:
            botao.configure(fg_color=fg_color)
        if hover_color:
            botao.configure(hover_color=hover_color)
        botao.pack(side=side, padx=cfg.PADDING_BOTAO_HORIZONTAL, pady=cfg.PADDING_BOTAO_VERTICAL)
        return botao

    # --------------------- Callbacks da interface ---------------------
    def ao_alterar_bpm(self, valor: float) -> None:
        self.gerador.configuracao.atualizar_bpm(int(float(valor)))

    def ao_alterar_instrumento(self, valor: str) -> None:
        self.gerador.configuracao.atualizar_instrumento(self.mapeamento.programa_por_nome(valor))

    def ao_alterar_volume(self, valor: float) -> None:
        self.gerador.configuracao.atualizar_volume(int(float(valor)))

    def ao_alterar_oitava(self, valor: str) -> None:
        try:
            self.gerador.configuracao.atualizar_oitava(int(valor))
        except ValueError:
            pass

    def carregar_txt(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("Arquivos de texto", "*.txt"), ("Todos os arquivos", "*.*")])
        if path:
            with open(path, "r", encoding="utf-8") as file:
                content = file.read()
            self.caixa_texto.delete("0.0", "end")
            self.caixa_texto.insert("0.0", content)

    def salvar_txt(self) -> None:
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Arquivos de texto", "*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as file:
                file.write(self._obter_texto_editor())
            messagebox.showinfo("Salvo", f"Texto salvo em {path}")

    def exportar_midi(self) -> None:
        texto = self._obter_texto_editor()
        eventos = self.gerador.processar_texto(texto)
        path = filedialog.asksaveasfilename(defaultextension=".mid", filetypes=[("Arquivos MIDI", "*.mid")])
        if path:
            try:
                if not eventos:
                    messagebox.showinfo("Sem eventos", "Não há eventos MIDI para exportar.")
                    return
                self.gerador.exportar_midi(eventos, path)
                messagebox.showinfo("Exportado", f"MIDI salvo em {path}")
            except Exception as exc:  
                messagebox.showerror("Erro", f"Erro ao exportar MIDI: {exc}")

    def tocar(self) -> None:
        texto = self._obter_texto_editor()
        eventos = self.gerador.processar_texto(texto)
        if not eventos:
            return
        self.reprodutor.tocar(eventos)
        if hasattr(self, "botao_pausar"):
            self.botao_pausar.configure(text="⏸ Pausar")

    def parar(self) -> None:
        self.reprodutor.parar()
        if hasattr(self, "botao_pausar"):
            self.botao_pausar.configure(text="⏸ Pausar")

    def alternar_pausa(self) -> None:
        if not self.reprodutor.tocando:
            return
        self.reprodutor.pausar()
        if self.reprodutor.pausado:
            self.botao_pausar.configure(text="▶ Retomar")
        else:
            self.botao_pausar.configure(text="⏸ Pausar")

    def _obter_texto_editor(self) -> str:
        """Obtém o texto sem o newline automático do Tkinter."""

        return self.caixa_texto.get("0.0", "end-1c") if hasattr(self, "caixa_texto") else ""


# ---------------------------------------------------------------------------
# Inicialização
# ---------------------------------------------------------------------------
def main() -> None:
    """Função de inicialização que instancia as camadas separadas (Configuração, Lógica e Interface) e inicia o loop da aplicação."""
    configuracao = RF9_Configuracao()
    mapeamento = RF5_MapeamentoInstrumento()
    gerador = GeradorMusical(configuracao, mapeamento)
    reprodutor = ReprodutorMidi(configuracao)

    janela = ctk.CTk()
    InterfaceUsuario(janela, gerador, reprodutor, mapeamento)
    janela.mainloop()





if __name__ == "__main__":
    main()
