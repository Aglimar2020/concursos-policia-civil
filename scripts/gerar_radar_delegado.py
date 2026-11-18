#!/usr/bin/env python3
"""Atalho: gera só o Radar Delegado. O gerador único é scripts/gerar_radar.py."""
import os
import subprocess
import sys

aqui = os.path.dirname(os.path.abspath(__file__))
sys.exit(subprocess.run([sys.executable, "-I", os.path.join(aqui, "gerar_radar.py"), "delegado"]).returncode)
