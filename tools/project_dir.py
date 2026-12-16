# -*- coding: utf-8 -*-
"""Cartella del progetto: le build stanno fuori dal repository, in
N:\\py-PortaPack Project (o nella cartella della variabile d'ambiente
PYPORTAPACK_PROJECT), divise come su SourceForge:

    py-Launch\\              py-Launch.exe, py-IconExtract.exe, zip di release
    py-Launch\\tools\\       strumenti compilati per i pacchetti (build_app.exe)
    py-Software\\py-<Nome>\\  pacchetti di build_custom

Se la cartella non c'e' (altro PC, GitHub Action) valgono le dist\\ del
repository, come prima.
"""
from __future__ import annotations

import os

PROJECT_ENV = 'PYPORTAPACK_PROJECT'
PROJECT_DEFAULT = r'N:\py-PortaPack Project'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def project_dir() -> str | None:
    """Cartella del progetto, se esiste."""
    path = os.environ.get(PROJECT_ENV) or PROJECT_DEFAULT
    return path if os.path.isdir(path) else None


def output_dir(project_path: tuple[str, ...], dist_path: tuple[str, ...]) -> str:
    """project_path dentro la cartella del progetto, altrimenti dist_path
    dentro dist\\ del repository."""
    project = project_dir()
    if project:
        return os.path.join(project, *project_path)
    return os.path.join(REPO, 'dist', *dist_path)
