"""Ferramenta utilitária para gerar um executável standalone via PyInstaller.

Execute este script após instalar as dependências (inclusive `pyinstaller`).
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

DIRETORIO_BASE = Path(__file__).parent
DIRETORIO_ASSETS = DIRETORIO_BASE / "assets"
NOME_EXECUTAVEL = "GeradorMusicalFase3"


def verificar_pyinstaller() -> None:
    try:
        import PyInstaller  # noqa: F401
    except ImportError as exc:  # pragma: no cover
        raise SystemExit(
            "PyInstaller não instalado. Execute 'pip install pyinstaller' antes de gerar o executável."
        ) from exc


def construir_executavel() -> None:
    verificar_pyinstaller()

    separador_dados = ";" if os.name == "nt" else ":"
    argumento_recursos = f"{DIRETORIO_ASSETS.as_posix()}{separador_dados}assets"

    with tempfile.TemporaryDirectory() as caminho_isolado:
        comando = [
            "pyinstaller",
            "--noconfirm",
            "--clean",
            "--onefile",
            "--name",
            NOME_EXECUTAVEL,
            "--specpath",
            caminho_isolado,
            "--workpath",
            caminho_isolado,
            "--add-data",
            argumento_recursos,
            "main.py",
        ]

        print("Executando:", " ".join(comando))
        subprocess.run(comando, check=True)

    sufixo = ".exe" if os.name == "nt" else ""
    print(f"\nConcluído. O executável estará em dist/{NOME_EXECUTAVEL}{sufixo}")


if __name__ == "__main__":
    construir_executavel()
