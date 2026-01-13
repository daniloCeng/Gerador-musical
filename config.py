"""Módulo de configuração contendo definições de domínio e estruturas de dados compartilhadas."""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Dict, List


# ---------------------------------------------------------------------------
# Constantes numéricas compartilhadas
# ---------------------------------------------------------------------------

MIDI_VALOR_MINIMO = 0
MIDI_VALOR_MAXIMO = 127
MIDI_TOTAL_NOTAS = 128
MIDI_TOTAL_CANAIS = 16
MIDI_CANAL_PADRAO = 0
MIDI_TOTAL_TRILHAS = 1
MIDI_TRILHA_PADRAO = 0
MIDI_DISPOSITIVO_INVALIDO = -1
MIDI_DISPOSITIVO_ALTERNATIVO = 1
DISPOSITIVOS_MINIMOS_PARA_ALTERNATIVO = 1
CONTROL_CHANGE_ALL_NOTES_OFF = 123
NOTA_MIDI_PADRAO = 60

MIDI_INSTRUMENTO_PADRAO = 0
MIDI_INSTRUMENTO_TELEFONE = 125
MIDI_INSTRUMENTO_IMPARES = 15
MIDI_INSTRUMENTO_VOGAIS = 109
MIDI_INSTRUMENTO_EXCLAMACAO = 24
MIDI_INSTRUMENTO_VIRGULA = 114
MIDI_INSTRUMENTO_LINHA = 123
MIDI_INSTRUMENTO_PONTO_E_VIRGULA = 15
MIDI_INSTRUMENTO_DESCONHECIDO = -1

INSTRUMENTO_PIANO_ACUSTICO = 0
INSTRUMENTO_PIANO_ELETRICO = 4
INSTRUMENTO_CRAVO = 6
INSTRUMENTO_MARIMBA = 12
INSTRUMENTO_SINO_TUBULAR = 14
INSTRUMENTO_ORGAO = 19
INSTRUMENTO_GUITARRA_NYLON = 24
INSTRUMENTO_GUITARRA_JAZZ = 27
INSTRUMENTO_BAIXO_ACUSTICO = 32
INSTRUMENTO_VIOLINO = 40
INSTRUMENTO_VIOLA = 41
INSTRUMENTO_HARPA = 46
INSTRUMENTO_CORDAS = 48
INSTRUMENTO_VOZES_AAHS = 52
INSTRUMENTO_TROMPETE = 56
INSTRUMENTO_FLAUTA = 73
INSTRUMENTO_LEAD_SYNTH = 88
INSTRUMENTO_GAITA = 109
INSTRUMENTO_AGOGO = 114
INSTRUMENTO_FLAUTA_PA = 123

FATOR_DOBRO_VOLUME = 2
VOLUME_MINIMO = 0
VOLUME_MAXIMO = 127
VOLUME_PADRAO = 100
VOLUME_BASE_MINIMO = 1
VOLUME_RELATIVO_PADRAO = 1.0

BATIDAS_PADRAO = 1.0
TEMPO_INICIAL_MIDI = 0.0
SEGUNDOS_POR_MINUTO = 60.0
DURACAO_MINIMA_EVENTO = 0.01
INTERVALO_EXECUCAO_FATIA = 0.02
INTERVALO_ESPERA_RETORNO = 0.05

BPM_MINIMO = 40
BPM_MAXIMO = 320
BPM_PADRAO = 120
BPM_INCREMENTO_COMANDO = 80

OITAVA_PADRAO = 4
OITAVA_MINIMA = 1
OITAVA_MAXIMA = 8
SEMITONS_POR_OITAVA = 12
OITAVA_OFFSET_INICIAL = 0
AJUSTE_OITAVA_UNITARIO = 1

INDICE_INICIAL_PROCESSAMENTO = 0
INDICE_PRIMEIRO_ITEM = 0
SALTO_PADRAO_PROCESSAMENTO = 1

DIVISOR_PARIDADE = 2

TEXTO_TAMANHO_MAXIMO = 500

JANELA_LARGURA_INICIAL = 1150
JANELA_ALTURA_INICIAL = 700
JANELA_LARGURA_MINIMA = 1000
JANELA_ALTURA_MINIMA = 620

PADDING_JANELA_HORIZONTAL = 24
PADDING_JANELA_VERTICAL = 18
PADDING_CONTEUDO_HORIZONTAL = 18
PADDING_CONTEUDO_INFERIOR = 12
PADDING_CARTAO_ENTRE = 8
PADDING_CARTAO_HEADER_HORIZONTAL = 16
PADDING_CARTAO_HEADER_SUPERIOR = 14
PADDING_CARTAO_HEADER_INFERIOR = 4
PADDING_CARTAO_CONTEUDO_HORIZONTAL = 16
PADDING_CARTAO_CONTEUDO_SUPERIOR = 0
PADDING_CARTAO_CONTEUDO_INFERIOR = 16
PADDING_CARTAO_TITULO_LABEL = 8
PADDING_EDITOR_HORIZONTAL = 20
PADDING_EDITOR_TITULO_SUPERIOR = 18
PADDING_EDITOR_TITULO_INFERIOR = 0
PADDING_EDITOR_TEXTO_SUPERIOR = 12
PADDING_EDITOR_TEXTO_INFERIOR = 20
PADDING_EDITOR_COLUNA_DIREITA = 10
PADDING_LEGENDA_TITULO_HORIZONTAL = 14
PADDING_LEGENDA_TITULO_SUPERIOR = 16
PADDING_LEGENDA_TITULO_INFERIOR = 4
PADDING_LEGENDA_FRAME_HORIZONTAL = 12
PADDING_LEGENDA_FRAME_SUPERIOR = 0
PADDING_LEGENDA_FRAME_INFERIOR = 12
PADDING_LEGENDA_ITEM_HORIZONTAL = 6
PADDING_LEGENDA_ITEM_VERTICAL = 4
PADDING_LEGENDA_ICONE = 4
PADDING_LEGENDA_TEXTO_HORIZONTAL = 4
PADDING_LEGENDA_TEXTO_VERTICAL = 4
PADDING_VOLUME_HORIZONTAL = 12
PADDING_VOLUME_VERTICAL_SUPERIOR = 0
PADDING_VOLUME_VERTICAL_INFERIOR = 8
PADDING_BOTAO_HORIZONTAL = 12
PADDING_BOTAO_VERTICAL = 20

PESO_GRID_PADRAO = 1
PESO_GRID_EDITOR = 5
PESO_GRID_LEGENDA = 2
COLUNAS_CABECALHO = (0, 1, 2)
COLUNA_CONTROLE_BPM = 0
COLUNA_CONTROLE_INSTRUMENTO = 1
COLUNA_CONTROLE_VOLUME_OITAVA = 2
COLUNA_EDITOR = 0
COLUNA_LEGENDA = 1
LINHA_UNICA = 0

CORNER_RAIO_PADRAO = 16
CORNER_RAIO_CAIXA_TEXTO = 10
CORNER_RAIO_LEGENDA = 16
CORNER_RAIO_LEGENDA_SCROLL = 12
CORNER_RAIO_LEGENDA_ITEM = 8

ALTURA_SCROLL_LEGENDA = 360
ALTURA_BARRA_BOTOES = 90
ALTURA_BOTAO_PADRAO = 44
LARGURA_OPCAO_OITAVA = 90

SLIDER_BPM_MINIMO = 60
SLIDER_BPM_MAXIMO = 220
SLIDER_BPM_PASSOS = 160

FONTE_EDITOR_TITULO_TAMANHO = 14
FONTE_MONO_TAMANHO = 14
FONTE_PADRAO_TITULO_TAMANHO = 15
FONTE_CARTAO_TITULO_TAMANHO = 13
FONTE_LEGENDA_TITULO_TAMANHO = 15
FONTE_LEGENDA_ROTULO_TAMANHO = 11
FONTE_LEGENDA_DESCRICAO_TAMANHO = 10
FONTE_TEXTO_AREA_TAMANHO = 14
FONTE_BOTAO_TAMANHO = 13

BORDA_SEM_LINHA = 0

LEGENDA_WRAP_LENGTH = 150

TAMANHO_ICONE_PEQUENO = (22, 22)
TAMANHO_ICONE_MEDIO = (24, 24)
TAMANHO_ICONE_GRANDE = (26, 26)

FREQUENCIA_NOTA_A = 440.00
FREQUENCIA_NOTA_B = 493.88
FREQUENCIA_NOTA_C = 261.63
FREQUENCIA_NOTA_D = 293.66
FREQUENCIA_NOTA_E = 329.63
FREQUENCIA_NOTA_F = 349.23
FREQUENCIA_NOTA_G = 392.00
FREQUENCIA_NOTA_H = 466.16

NUMERO_MIDI_NOTA_A = 69
NUMERO_MIDI_NOTA_B = 71
NUMERO_MIDI_NOTA_C = 60
NUMERO_MIDI_NOTA_D = 62
NUMERO_MIDI_NOTA_E = 64
NUMERO_MIDI_NOTA_F = 65
NUMERO_MIDI_NOTA_G = 67
NUMERO_MIDI_NOTA_H = 70


# ---------------------------------------------------------------------------
# Objetos de valor MIDI
# ---------------------------------------------------------------------------


class Volume:
    """Objeto que garante volumes MIDI válidos entre 0 e 127."""

    def __init__(self, value: int) -> None:
        if not isinstance(value, int) or not MIDI_VALOR_MINIMO <= value <= MIDI_VALOR_MAXIMO:
            raise ValueError(f"Volume deve ser int entre 0-127, recebido: {value}")
        self._value = value

    @property
    def value(self) -> int:
        return self._value

    def dobrar(self) -> "Volume":
        return Volume(min(VOLUME_MAXIMO, self._value * FATOR_DOBRO_VOLUME))


# ---------------------------------------------------------------------------
# Requisitos Funcionais e configurações
# ---------------------------------------------------------------------------


def rf1_processar_texto(texto: str) -> List[str]:
    """Converte o texto em lista de caracteres válidos."""

    if not isinstance(texto, str):
        raise TypeError(f"Entrada deve ser string, recebido: {type(texto)}")
    if len(texto) > TEXTO_TAMANHO_MAXIMO:
        raise ValueError(f"Texto muito longo (máx {TEXTO_TAMANHO_MAXIMO} chars), recebido: {len(texto)}")
    return list(texto)


@dataclass
class RF2_NotaMusical:
    """RF2: classe atribuída à nota musical completa."""

    letra: str
    nome: str
    frequencia: float
    midi_num: int

    def __post_init__(self) -> None:
        if not isinstance(self.letra, str) or len(self.letra) != 1:
            raise ValueError(f"Letra deve ser um caractere, recebido: {self.letra}")
        if not MIDI_VALOR_MINIMO <= self.midi_num <= MIDI_VALOR_MAXIMO:
            raise ValueError(f"Número MIDI deve estar entre 0-127, recebido: {self.midi_num}")

    def numero_midi(self, oitava_offset: int) -> int:
        return max(MIDI_VALOR_MINIMO, min(MIDI_VALOR_MAXIMO, self.midi_num + oitava_offset))


@dataclass
class RF9_Configuracao:
    """RF9: configurações padrão do gerador musical."""

    bpm: int = BPM_PADRAO
    volume: int = VOLUME_PADRAO
    oitava: int = OITAVA_PADRAO
    instrumento: int = MIDI_INSTRUMENTO_PADRAO

    def __post_init__(self) -> None:
        self.atualizar_bpm(self.bpm)
        self.atualizar_volume(self.volume)
        self.atualizar_oitava(self.oitava)
        self.atualizar_instrumento(self.instrumento)

    def atualizar_bpm(self, valor: int) -> None:
        if not BPM_MINIMO <= int(valor) <= BPM_MAXIMO:
            raise ValueError(f"BPM deve estar entre {BPM_MINIMO}-{BPM_MAXIMO}, recebido: {valor}")
        self.bpm = int(valor)

    def atualizar_volume(self, valor: int) -> None:
        if not VOLUME_MINIMO <= int(valor) <= VOLUME_MAXIMO:
            raise ValueError(f"Volume deve estar entre {VOLUME_MINIMO}-{VOLUME_MAXIMO}, recebido: {valor}")
        self.volume = int(valor)

    def atualizar_oitava(self, valor: int) -> None:
        if not OITAVA_MINIMA <= int(valor) <= OITAVA_MAXIMA:
            raise ValueError(f"Oitava deve estar entre {OITAVA_MINIMA}-{OITAVA_MAXIMA}, recebido: {valor}")
        self.oitava = int(valor)

    def atualizar_instrumento(self, programa: int) -> None:
        if not MIDI_VALOR_MINIMO <= int(programa) <= MIDI_VALOR_MAXIMO:
            raise ValueError(f"Instrumento inválido: {programa}")
        self.instrumento = int(programa)


# ---------------------------------------------------------------------------
# Mapeamentos de instrumentos
# ---------------------------------------------------------------------------

INSTRUMENTOS_INTERFACE: List[tuple[int, str]] = [
    (INSTRUMENTO_PIANO_ACUSTICO, "Piano Acústico"),
    (INSTRUMENTO_PIANO_ELETRICO, "Piano Elétrico"),
    (INSTRUMENTO_CRAVO, "Cravo"),
    (INSTRUMENTO_MARIMBA, "Marimba"),
    (INSTRUMENTO_SINO_TUBULAR, "Sino Tubular"),
    (INSTRUMENTO_ORGAO, "Órgão"),
    (INSTRUMENTO_GUITARRA_NYLON, "Guitarra Nylon"),
    (INSTRUMENTO_GUITARRA_JAZZ, "Guitarra Jazz"),
    (INSTRUMENTO_BAIXO_ACUSTICO, "Baixo Acústico"),
    (INSTRUMENTO_VIOLINO, "Violino"),
    (INSTRUMENTO_VIOLA, "Viola"),
    (INSTRUMENTO_HARPA, "Harpa"),
    (INSTRUMENTO_CORDAS, "Cordas"),
    (INSTRUMENTO_VOZES_AAHS, "Vozes Aahs"),
    (INSTRUMENTO_TROMPETE, "Trompete"),
    (INSTRUMENTO_FLAUTA, "Flauta"),
    (INSTRUMENTO_LEAD_SYNTH, "Lead Synth"),
    (INSTRUMENTO_GAITA, "Gaita"),
    (INSTRUMENTO_AGOGO, "Agogô"),
    (INSTRUMENTO_FLAUTA_PA, "Flauta de Pã"),
    (MIDI_INSTRUMENTO_TELEFONE, "Telefone"),
]


@dataclass
class RF5_MapeamentoInstrumento:
    """RF5: classe responsável pelo mapeamento dos instrumentos MIDI."""

    instrumentos_fixos: Dict[str, int] = field(
        default_factory=lambda: {
            "!": MIDI_INSTRUMENTO_EXCLAMACAO,
            ",": MIDI_INSTRUMENTO_VIRGULA,
            "\n": MIDI_INSTRUMENTO_LINHA,
            ";": MIDI_INSTRUMENTO_PONTO_E_VIRGULA,
        }
    )
    vogais_especiais: str = "OoIiUu"
    instrumento_vogais: int = MIDI_INSTRUMENTO_VOGAIS
    instrumento_impares: int = MIDI_INSTRUMENTO_IMPARES

    def __post_init__(self) -> None:
        for char, programa in self.instrumentos_fixos.items():
            if not MIDI_VALOR_MINIMO <= programa <= MIDI_VALOR_MAXIMO:
                raise ValueError(f"Instrumento inválido para '{char}': {programa}")
        self._nome_para_programa: Dict[str, int] = {nome: prog for prog, nome in INSTRUMENTOS_INTERFACE}
        self.lista_opcoes: List[str] = list(self._nome_para_programa.keys())

    @property
    def option_list(self) -> List[str]:
        """Compatibilidade com chamadas antigas na interface."""
        return self.lista_opcoes

    def programa_por_nome(self, nome: str) -> int:
        return self._nome_para_programa.get(nome, MIDI_INSTRUMENTO_PADRAO)

    def programa_aleatorio(self) -> int:
        return random.choice(list(self._nome_para_programa.values())) if self._nome_para_programa else MIDI_INSTRUMENTO_PADRAO

    def obter_instrumento_por_char(self, char: str, atual: int) -> int:
        if char in self.instrumentos_fixos:
            return self.instrumentos_fixos[char]
        if char in self.vogais_especiais:
            return self.instrumento_vogais
        if char.isdigit():
            valor = int(char)
            if valor % DIVISOR_PARIDADE == 0:
                return min(MIDI_VALOR_MAXIMO, atual + valor)
            return self.instrumento_impares
        return atual


NOTAS_PADRAO: Dict[str, RF2_NotaMusical] = {
    "A": RF2_NotaMusical("A", "Lá", FREQUENCIA_NOTA_A, NUMERO_MIDI_NOTA_A),
    "B": RF2_NotaMusical("B", "Si", FREQUENCIA_NOTA_B, NUMERO_MIDI_NOTA_B),
    "C": RF2_NotaMusical("C", "Dó", FREQUENCIA_NOTA_C, NUMERO_MIDI_NOTA_C),
    "D": RF2_NotaMusical("D", "Ré", FREQUENCIA_NOTA_D, NUMERO_MIDI_NOTA_D),
    "E": RF2_NotaMusical("E", "Mi", FREQUENCIA_NOTA_E, NUMERO_MIDI_NOTA_E),
    "F": RF2_NotaMusical("F", "Fá", FREQUENCIA_NOTA_F, NUMERO_MIDI_NOTA_F),
    "G": RF2_NotaMusical("G", "Sol", FREQUENCIA_NOTA_G, NUMERO_MIDI_NOTA_G),
    "H": RF2_NotaMusical("H", "Si♭", FREQUENCIA_NOTA_H, NUMERO_MIDI_NOTA_H),
}


__all__ = [
    "Volume",
    "RF2_NotaMusical",
    "RF5_MapeamentoInstrumento",
    "RF9_Configuracao",
    "NOTAS_PADRAO",
    "INSTRUMENTOS_INTERFACE",
    "rf1_processar_texto",
]
