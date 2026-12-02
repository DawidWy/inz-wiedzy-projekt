# -*- coding: utf-8 -*-
"""Ładuje oryginalny notebook `inz_wiedzy.py` bez jego modyfikowania.

Plik pochodzi z Colaba i zawiera komendy powłoki IPython (np. `!pip install simpful`),
które nie są poprawnym Pythonem. Tutaj czytamy źródło, wyłączamy takie linie
i wykonujemy resztę jako zwykły moduł. Wykresy matplotlib renderowane są w trybie
bez okna (Agg) i od razu zamykane.
"""
import os
import re
import types
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SOURCE = Path(__file__).resolve().parent.parent / "inz_wiedzy.py"

_SHELL_LINE = re.compile(r"^(\s*)[!%](.*)$", re.MULTILINE)


def load_module() -> types.ModuleType:
    code = SOURCE.read_text(encoding="utf-8")
    code = _SHELL_LINE.sub(r"\1pass  # (colab) \2", code)

    module = types.ModuleType("inz_wiedzy")
    module.__file__ = str(SOURCE)
    exec(compile(code, str(SOURCE), "exec"), module.__dict__)
    plt.close("all")
    return module
