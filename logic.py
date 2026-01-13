"""Módulo de lógica responsável pelo processamento de texto, controle de eventos musicais e geração de arquivos MIDI."""
from __future__ import annotations

import random
import threading
import time
from typing import Any, Dict, List, Optional

import pygame
import pygame.midi
from midiutil import MIDIFile

import config as cfg
from config import (
    NOTAS_PADRAO,
    RF2_NotaMusical,
    RF5_MapeamentoInstrumento,
    RF9_Configuracao,
    Volume,
    rf1_processar_texto,
)

COMANDO_BPM_TEXTO = "BPM+"

Evento = Dict[str, Any]


# ---------------------------------------------------------------------------
# Funções auxiliares de eventos musicais
# ---------------------------------------------------------------------------

def _registrar_evento_nota(
    midi: int,
    contexto: Dict[str, Any],
    eventos: List[Evento],
    *,
    instrumento_forcado: Optional[int] = None,
    batidas: float = cfg.BATIDAS_PADRAO,
) -> None:
    volume_base = contexto["volume_base"]
    volume_relativo = contexto["volume_atual"].value / max(cfg.VOLUME_BASE_MINIMO, volume_base)
    eventos.append(
        {
            "tipo": "nota",
            "nota": midi,
            "instrumento": instrumento_forcado if instrumento_forcado is not None else contexto["instrumento_atual"],
            "batidas": batidas,
            "volume_relativo": volume_relativo,
        }
    )
    contexto["ultima_nota"] = midi
    contexto["ultima_acao"] = "nota"


def _registrar_evento_pausa(
    contexto: Dict[str, Any], eventos: List[Evento], batidas: float = cfg.BATIDAS_PADRAO
) -> None:
    eventos.append({"tipo": "pausa", "batidas": batidas})
    contexto["ultima_nota"] = None
    contexto["ultima_acao"] = "pausa"


def _atualizar_offset(contexto: Dict[str, Any]) -> None:
    contexto["oitava_offset"] = (contexto["oitava_atual"] - cfg.OITAVA_PADRAO) * cfg.SEMITONS_POR_OITAVA

# ---------------------------------------------------------------------------
# Processadores de caracteres
# ---------------------------------------------------------------------------

class ProcessadorCaractere:
    """Contrato base para os processadores em cadeia."""

    def processar(self, caractere: str, contexto: Dict[str, Any], eventos: List[Evento]) -> Optional[int]:
        return None


class ProcessadorBPM(ProcessadorCaractere):
    """Detecta 'BPM+' e eleva o andamento em 80 BPM."""

    def processar(self, caractere: str, contexto: Dict[str, Any], eventos: List[Evento]) -> Optional[int]:
        texto = contexto.get("texto", "")
        indice = contexto.get("indice_atual", cfg.INDICE_INICIAL_PROCESSAMENTO)
        if texto.startswith(COMANDO_BPM_TEXTO, indice):
            contexto["bpm_atual"] = min(
                cfg.BPM_MAXIMO,
                contexto["bpm_atual"] + cfg.BPM_INCREMENTO_COMANDO,
            )
            eventos.append({"tipo": "bpm", "valor": contexto["bpm_atual"]})
            return len(COMANDO_BPM_TEXTO)
        return None


class ProcessadorNotas(ProcessadorCaractere):
    """Converte letras A-H em notas MIDI."""

    def __init__(self, mapa_notas: Dict[str, RF2_NotaMusical]) -> None:
        self.mapa_notas = mapa_notas

    def processar(self, caractere: str, contexto: Dict[str, Any], eventos: List[Evento]) -> Optional[int]:
        nota = self.mapa_notas.get(caractere.upper())
        if not nota:
            return None
        midi = nota.numero_midi(contexto["oitava_offset"])
        _registrar_evento_nota(midi, contexto, eventos)
        return cfg.SALTO_PADRAO_PROCESSAMENTO


class ProcessadorNotaAleatoria(ProcessadorCaractere):
    """Sorteia notas quando encontra '?'"""

    def __init__(self, mapa_notas: Dict[str, RF2_NotaMusical]) -> None:
        self._notas_validas = [mapa_notas[ch] for ch in "ABCDEFG" if ch in mapa_notas]

    def processar(self, caractere: str, contexto: Dict[str, Any], eventos: List[Evento]) -> Optional[int]:
        if caractere != "?" or not self._notas_validas:
            return None
        nota = random.choice(self._notas_validas)
        midi = nota.numero_midi(contexto["oitava_offset"])
        _registrar_evento_nota(midi, contexto, eventos)
        return cfg.SALTO_PADRAO_PROCESSAMENTO


class ProcessadorVogaisTelefone(ProcessadorCaractere):
    """Vogais O/I/U repetem a última nota ou acionam o telefone."""

    TELEFONE = cfg.MIDI_INSTRUMENTO_TELEFONE

    def processar(self, caractere: str, contexto: Dict[str, Any], eventos: List[Evento]) -> Optional[int]:
        if caractere not in "OoIiUu":
            return None
        if contexto.get("ultima_acao") == "nota" and contexto.get("ultima_nota") is not None:
            _registrar_evento_nota(contexto["ultima_nota"], contexto, eventos)
            return cfg.SALTO_PADRAO_PROCESSAMENTO
        midi = NOTAS_PADRAO["C"].numero_midi(contexto["oitava_offset"])
        _registrar_evento_nota(midi, contexto, eventos, instrumento_forcado=self.TELEFONE)
        contexto["instrumento_atual"] = self.TELEFONE
        return cfg.SALTO_PADRAO_PROCESSAMENTO


class ProcessadorPausa(ProcessadorCaractere):
    """';' cria uma pausa com a duração básica."""

    def processar(self, caractere: str, contexto: Dict[str, Any], eventos: List[Evento]) -> Optional[int]:
        if caractere != ";":
            return None
        _registrar_evento_pausa(contexto, eventos)
        return cfg.SALTO_PADRAO_PROCESSAMENTO


class ProcessadorVolumeEspaco(ProcessadorCaractere):
    """Espaços dobram o volume e repetem a última nota."""

    def processar(self, caractere: str, contexto: Dict[str, Any], eventos: List[Evento]) -> Optional[int]:
        if caractere != " ":
            return None
        contexto["volume_atual"] = contexto["volume_atual"].dobrar()
        if contexto.get("ultima_nota") is not None:
            _registrar_evento_nota(contexto["ultima_nota"], contexto, eventos)
        return cfg.SALTO_PADRAO_PROCESSAMENTO


class ProcessadorInstrumentoEspecial(ProcessadorCaractere):
    """Aplica o RF5 para caracteres diferentes de nova linha."""

    def __init__(self, mapeamento: RF5_MapeamentoInstrumento) -> None:
        self.mapeamento = mapeamento

    def processar(self, caractere: str, contexto: Dict[str, Any], eventos: List[Evento]) -> Optional[int]:
        if caractere in {"\n", "\r"}:
            return None
        novo = self.mapeamento.obter_instrumento_por_char(caractere, contexto["instrumento_atual"])
        if novo == contexto["instrumento_atual"]:
            return None
        contexto["instrumento_atual"] = novo
        eventos.append({"tipo": "instrumento", "instrumento": novo})
        contexto["ultima_acao"] = "instrumento"
        return cfg.SALTO_PADRAO_PROCESSAMENTO


class ProcessadorTrocaInstrumento(ProcessadorCaractere):
    """Enter sorteia um instrumento aleatório válido."""

    def __init__(self, mapeamento: RF5_MapeamentoInstrumento) -> None:
        self.mapeamento = mapeamento

    def processar(self, caractere: str, contexto: Dict[str, Any], eventos: List[Evento]) -> Optional[int]:
        if caractere not in {"\n", "\r"}:
            return None
        novo = self.mapeamento.programa_aleatorio()
        contexto["instrumento_atual"] = novo
        eventos.append({"tipo": "instrumento", "instrumento": novo})
        contexto["ultima_acao"] = "instrumento"
        return cfg.SALTO_PADRAO_PROCESSAMENTO


class ProcessadorOitava(ProcessadorCaractere):
    """Controla oitavas com '+' e '-'."""

    def processar(self, caractere: str, contexto: Dict[str, Any], eventos: List[Evento]) -> Optional[int]:
        if caractere == "+" and contexto["oitava_atual"] < cfg.OITAVA_MAXIMA:
            contexto["oitava_atual"] += cfg.AJUSTE_OITAVA_UNITARIO
            _atualizar_offset(contexto)
            return cfg.SALTO_PADRAO_PROCESSAMENTO
        if caractere == "-" and contexto["oitava_atual"] > cfg.OITAVA_MINIMA:
            contexto["oitava_atual"] -= cfg.AJUSTE_OITAVA_UNITARIO
            _atualizar_offset(contexto)
            return cfg.SALTO_PADRAO_PROCESSAMENTO
        return None


class ProcessadorRepeticao(ProcessadorCaractere):
    """Repete a última nota para caracteres desconhecidos."""

    _validos = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!?;:+- \n\r")

    def processar(self, caractere: str, contexto: Dict[str, Any], eventos: List[Evento]) -> Optional[int]:
        if caractere in self._validos or contexto.get("ultima_nota") is None:
            return None
        _registrar_evento_nota(contexto["ultima_nota"], contexto, eventos)
        return cfg.SALTO_PADRAO_PROCESSAMENTO

# ---------------------------------------------------------------------------
# Classe principal do gerador musical
# ---------------------------------------------------------------------------

class GeradorMusical:
    """Classe responsável por interpretar o texto e gerar os eventos/MIDI."""

    def __init__(
        self,
        configuracao: RF9_Configuracao,
        mapeamento: RF5_MapeamentoInstrumento,
        mapa_notas: Optional[Dict[str, RF2_NotaMusical]] = None,
    ) -> None:
        self.configuracao = configuracao
        self.mapeamento = mapeamento
        self.mapa_notas = mapa_notas or NOTAS_PADRAO
        self.processadores: List[ProcessadorCaractere] = [
            ProcessadorBPM(),
            ProcessadorVogaisTelefone(),
            ProcessadorNotaAleatoria(self.mapa_notas),
            ProcessadorNotas(self.mapa_notas),
            ProcessadorPausa(),
            ProcessadorVolumeEspaco(),
            ProcessadorOitava(),
            ProcessadorTrocaInstrumento(self.mapeamento),
            ProcessadorInstrumentoEspecial(self.mapeamento),
            ProcessadorRepeticao(),
        ]

    def processar_texto(self, texto: str) -> List[Evento]:
        caracteres = rf1_processar_texto(texto)
        texto_validado = "".join(caracteres)
        eventos: List[Evento] = []
        contexto: Dict[str, Any] = {
            "volume_atual": Volume(self.configuracao.volume),
            "volume_base": max(
                cfg.VOLUME_BASE_MINIMO,
                self.configuracao.volume or cfg.VOLUME_BASE_MINIMO,
            ),
            "instrumento_atual": self.configuracao.instrumento,
            "oitava_atual": self.configuracao.oitava,
            "oitava_offset": cfg.OITAVA_OFFSET_INICIAL,
            "bpm_atual": self.configuracao.bpm,
            "texto": texto_validado,
            "indice_atual": cfg.INDICE_INICIAL_PROCESSAMENTO,
            "ultima_nota": None,
            "ultima_acao": None,
        }
        _atualizar_offset(contexto)

        indice = cfg.INDICE_INICIAL_PROCESSAMENTO
        while indice < len(texto_validado):
            contexto["indice_atual"] = indice
            caractere = texto_validado[indice]
            avancou = False
            for processador in self.processadores:
                salto = processador.processar(caractere, contexto, eventos)
                if salto:
                    indice += salto
                    avancou = True
                    break
            if not avancou:
                indice += cfg.SALTO_PADRAO_PROCESSAMENTO
        return eventos

    def exportar_midi(self, eventos: List[Evento], caminho_arquivo: str) -> None:
        midi = MIDIFile(cfg.MIDI_TOTAL_TRILHAS)
        trilha = cfg.MIDI_TRILHA_PADRAO
        tempo_atual = cfg.TEMPO_INICIAL_MIDI
        midi.addTrackName(trilha, tempo_atual, "Gerador Musical Fase 3")
        bpm_atual = max(cfg.BPM_MINIMO, min(cfg.BPM_MAXIMO, self.configuracao.bpm))
        midi.addTempo(trilha, tempo_atual, bpm_atual)
        canal = cfg.MIDI_CANAL_PADRAO
        instrumento_corrente = self.configuracao.instrumento
        midi.addProgramChange(trilha, canal, tempo_atual, instrumento_corrente)

        for evento in eventos:
            tipo = evento.get("tipo")
            if tipo == "bpm":
                bpm_atual = max(
                    cfg.BPM_MINIMO,
                    min(cfg.BPM_MAXIMO, int(evento.get("valor", bpm_atual))),
                )
                midi.addTempo(trilha, tempo_atual, bpm_atual)
                continue
            if tipo == "instrumento":
                instrumento_corrente = int(evento.get("instrumento", instrumento_corrente))
                midi.addProgramChange(trilha, canal, tempo_atual, instrumento_corrente)
                continue
            batidas = float(evento.get("batidas", cfg.BATIDAS_PADRAO))
            if tipo == "pausa":
                tempo_atual += batidas
                continue
            if tipo == "nota":
                volume_rel = float(evento.get("volume_relativo", cfg.VOLUME_RELATIVO_PADRAO))
                volume_base = max(
                    cfg.VOLUME_BASE_MINIMO,
                    min(cfg.VOLUME_MAXIMO, self.configuracao.volume),
                )
                volume = int(
                    max(
                        cfg.VOLUME_BASE_MINIMO,
                        min(cfg.VOLUME_MAXIMO, volume_base * volume_rel),
                    )
                )
                midi.addNote(
                    trilha,
                    canal,
                    int(evento.get("nota", cfg.NOTA_MIDI_PADRAO)),
                    tempo_atual,
                    batidas,
                    volume,
                )
                tempo_atual += batidas

        with open(caminho_arquivo, "wb") as saida:
            midi.writeFile(saida)


# ---------------------------------------------------------------------------
# Infraestrutura de reprodução MIDI
# ---------------------------------------------------------------------------

class ReprodutorMidi:
    """Executa eventos MIDI lendo BPM e volume atuais da configuração."""

    def __init__(self, configuracao: RF9_Configuracao, dispositivo_preferido: Optional[int] = None) -> None:
        self.configuracao = configuracao
        pygame.init()
        if not pygame.midi.get_init():
            pygame.midi.init()
        dispositivo = (
            dispositivo_preferido
            if dispositivo_preferido is not None
            else pygame.midi.get_default_output_id()
        )
        if dispositivo == cfg.MIDI_DISPOSITIVO_INVALIDO and pygame.midi.get_count() > cfg.DISPOSITIVOS_MINIMOS_PARA_ALTERNATIVO:
            dispositivo = cfg.MIDI_DISPOSITIVO_ALTERNATIVO
        self.saida_midi = (
            pygame.midi.Output(dispositivo)
            if dispositivo != cfg.MIDI_DISPOSITIVO_INVALIDO
            else None
        )
        self._eventos: List[Evento] = []
        self._thread: Optional[threading.Thread] = None
        self._evento_parada = threading.Event()
        self.tocando = False
        self.pausado = False
        self._canal = cfg.MIDI_CANAL_PADRAO

    def tocar(self, eventos: List[Evento]) -> None:
        self.parar()
        if not eventos:
            return
        self._eventos = list(eventos)
        self._evento_parada.clear()
        self.tocando = True
        self.pausado = False
        self._thread = threading.Thread(target=self._executar, daemon=True)
        self._thread.start()

    def pausar(self) -> None:
        if self.tocando:
            self.pausado = not self.pausado
            if self.pausado:
                self._modo_panico()

    def parar(self) -> None:
        if self._thread and self._thread.is_alive():
            self._evento_parada.set()
            self._thread.join()
        self._thread = None
        self.tocando = False
        self.pausado = False
        self._evento_parada.clear()
        self._modo_panico()

    def fechar(self) -> None:
        self.parar()
        if self.saida_midi:
            self.saida_midi.close()
        if pygame.midi.get_init():
            pygame.midi.quit()

    def _executar(self) -> None:
        instrumento_padrao = int(self.configuracao.instrumento)
        instrumento_atual = cfg.MIDI_INSTRUMENTO_DESCONHECIDO
        bpm_execucao = max(cfg.BPM_MINIMO, min(cfg.BPM_MAXIMO, self.configuracao.bpm))

        
        self._alterar_programa(instrumento_padrao)
        for evento in self._eventos:
            if self._evento_parada.is_set():
                break
            if not self._aguardar_retomada():
                break
            tipo = evento.get("tipo")
            if tipo == "bpm":
                try:
                    self.configuracao.atualizar_bpm(int(evento.get("valor", bpm_execucao)))
                except ValueError:
                    pass
                bpm_execucao = self.configuracao.bpm
                continue
            if tipo == "instrumento":
                instrumento_atual = int(evento.get("instrumento", instrumento_padrao))
                self._alterar_programa(instrumento_atual)
                continue
            duracao = self._calcular_duracao(evento)
            if tipo == "pausa":
                self._aguardar_intervalo(duracao)
                continue
            if tipo == "nota":
                fallback_instrumento = (
                    instrumento_atual
                    if instrumento_atual != cfg.MIDI_INSTRUMENTO_DESCONHECIDO
                    else instrumento_padrao
                )
                instrumento_evento = int(evento.get("instrumento", fallback_instrumento))
                if instrumento_evento != instrumento_atual:
                    instrumento_atual = instrumento_evento
                    self._alterar_programa(instrumento_atual)
                volume = self._calcular_volume(evento)
                if not self._executar_nota(int(evento.get("nota", cfg.NOTA_MIDI_PADRAO)), volume, duracao):
                    break
        self.tocando = False
        self.pausado = False
        self._modo_panico()

    def _calcular_duracao(self, evento: Evento) -> float:
        batidas = float(evento.get("batidas", cfg.BATIDAS_PADRAO))
        bpm_atual = max(cfg.BPM_MINIMO, min(cfg.BPM_MAXIMO, self.configuracao.bpm))
        return max(
            cfg.DURACAO_MINIMA_EVENTO,
            batidas * cfg.SEGUNDOS_POR_MINUTO / bpm_atual,
        )

    def _calcular_volume(self, evento: Evento) -> int:
        volume_rel = float(evento.get("volume_relativo", cfg.VOLUME_RELATIVO_PADRAO))
        volume_config = max(
            cfg.VOLUME_BASE_MINIMO,
            min(cfg.VOLUME_MAXIMO, self.configuracao.volume),
        )
        return int(
            max(
                cfg.VOLUME_BASE_MINIMO,
                min(cfg.VOLUME_MAXIMO, volume_config * volume_rel),
            )
        )

    def _aguardar_intervalo(self, duracao: float) -> bool:
        restante = duracao
        while restante > 0 and not self._evento_parada.is_set() and self.tocando:
            fatia = min(cfg.INTERVALO_EXECUCAO_FATIA, restante)
            time.sleep(fatia)
            restante -= fatia
            if self.pausado:
                if not self._aguardar_retomada():
                    return False
        return not self._evento_parada.is_set()

    def _aguardar_retomada(self) -> bool:
        while self.pausado and not self._evento_parada.is_set():
            time.sleep(cfg.INTERVALO_ESPERA_RETORNO)
        return not self._evento_parada.is_set()

    def _executar_nota(self, nota: int, volume: int, duracao: float) -> bool:
        if not self._acionar_nota(nota, volume, self._canal):
            return False
        restante = duracao
        tocando = True
        while restante > 0 and not self._evento_parada.is_set() and self.tocando:
            fatia = min(cfg.INTERVALO_EXECUCAO_FATIA, restante)
            time.sleep(fatia)
            restante -= fatia
            if self.pausado:
                if tocando:
                    self._silenciar_nota(nota, volume, self._canal)
                    tocando = False
                if not self._aguardar_retomada():
                    break
                if not tocando:
                    if not self._acionar_nota(nota, volume, self._canal):
                        break
                    tocando = True
        if tocando:
            self._silenciar_nota(nota, volume, self._canal)
        return not self._evento_parada.is_set()

    def _alterar_programa(self, programa: int) -> None:
        if not self.saida_midi or not hasattr(self.saida_midi, "set_instrument"):
            return
        try:
            self.saida_midi.set_instrument(
                max(cfg.MIDI_VALOR_MINIMO, min(cfg.MIDI_VALOR_MAXIMO, programa)),
                self._canal,
            )
        except TypeError:
            self.saida_midi.set_instrument(
                max(cfg.MIDI_VALOR_MINIMO, min(cfg.MIDI_VALOR_MAXIMO, programa))
            )

    def _modo_panico(self) -> None:
        if not self.saida_midi:
            return
        if hasattr(self.saida_midi, "control_change"):
            try:
                for canal in range(cfg.MIDI_TOTAL_CANAIS):
                    self.saida_midi.control_change(
                        canal,
                        cfg.CONTROL_CHANGE_ALL_NOTES_OFF,
                        cfg.VOLUME_MINIMO,
                    )
                return
            except AttributeError:
                pass
        for canal in range(cfg.MIDI_TOTAL_CANAIS):
            for nota in range(cfg.MIDI_TOTAL_NOTAS):
                if not self._silenciar_nota(nota, cfg.VOLUME_MINIMO, canal):
                    break

    def _acionar_nota(self, nota: int, volume: int, canal: int) -> bool:
        if not self.saida_midi or not hasattr(self.saida_midi, "note_on"):
            return False
        try:
            self.saida_midi.note_on(nota, volume, canal)
            return True
        except TypeError:
            try:
                self.saida_midi.note_on(nota, volume)
                return True
            except Exception:
                return False
        except AttributeError:
            return False

    def _silenciar_nota(self, nota: int, volume: int, canal: int) -> bool:
        if not self.saida_midi or not hasattr(self.saida_midi, "note_off"):
            return False
        try:
            self.saida_midi.note_off(nota, volume, canal)
            return True
        except TypeError:
            try:
                self.saida_midi.note_off(nota, volume)
                return True
            except Exception:
                return False
        except AttributeError:
            return False
