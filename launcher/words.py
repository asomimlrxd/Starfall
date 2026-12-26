# Orbitals PC Recomp, a work based on SwitchRecomp by MZ Labs. GNU AGPL v3.0 with the additional terms of NOTICE.txt (LICENSE.txt).
"""The launcher's languages. The code keeps its English texts; each is looked up where it is drawn (look.label, neo.py, dialogs.py), in
assets/languages/<code>.json: {"English": "translation"}. In a text with values `{}` stands for each of them ({#} if it is a number, so
that a short text does not take part of another), and the translation takes them in the same order, or numbered: {1} {0}. A text that is
not in the file stays in English: errors from the tools do, so that a report can be read by everyone."""

import ctypes
import json
import locale
import os
import re
import tkinter as tk
from functools import lru_cache
from pathlib import Path

FOLDER = Path(__file__).with_name("assets") / "languages"
LANGUAGES = {"auto": "Automatic", "en": "English", "pt": "Português", "es": "Español", "fr": "Français", "zh": "简体中文"}
exact, patterns = {}, []


def system():
    """The language of the player's system, or English."""
    if os.name == "nt":
        name = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(), "")
    else:
        name = os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or ""
    if name.startswith("zh") and not name.startswith(("zh_CN", "zh_SG")):   # only simplified characters here
        return "en"
    return name[:2] if name[:2] in LANGUAGES else "en"


def read(code):
    return json.loads((FOLDER / f"{code}.json").read_text(encoding="utf-8"))


def use(code):
    """Take a language of LANGUAGES from now on; what is on screen already has to be drawn again."""
    code = system() if code not in LANGUAGES or code == "auto" else code
    exact.clear(); patterns.clear(); tr.cache_clear()
    for english, own in ({} if code == "en" else read(code)).items():
        for key, value in ((english, own), (english.upper(), own.upper())):   # titles are drawn in capitals
            if "{" in key:
                find = re.escape(key).replace(r"\{\}", "(.+?)").replace(r"\{\#\}", r"(\d[\d\s.,]*)")
                patterns.append((re.compile(find, re.DOTALL), value))
            else:
                exact.setdefault(key, value)
    patterns.sort(key=lambda pattern: -len(pattern[0].pattern))   # the most particular first


def whole(text):
    if text in exact:
        return exact[text]
    for pattern, own in patterns:
        match = pattern.fullmatch(text)
        if match:
            return own.format(*map(tr, match.groups()))
    return None


@lru_cache(4096)
def tr(text):
    """text in the player's language: as a whole, else line by line, else by its sentences."""
    if not exact or not text or not isinstance(text, str):
        return text
    found = whole(text)
    if found is not None:
        return found
    parts = re.split(r"(\n+|\s*·\s*)", text)
    if len(parts) > 1:
        return "".join(part if n % 2 else tr(part) for n, part in enumerate(parts))
    sentences, out, at = re.split(r"(?<=[.!?]) ", text), [], 0
    while len(sentences) > 1 and at < len(sentences):
        for end in range(len(sentences), at, -1):
            found = whole(" ".join(sentences[at:end]))
            if found is not None:
                break
        out.append(sentences[at] if found is None else found)
        at = end
    return " ".join(out) or text


def said(options):
    return {**options, "text": tr(options["text"])} if "text" in options else options


class Label(tk.Label):
    """A label that says its text in the player's language."""

    def __init__(self, parent, **options):
        super().__init__(parent, **said(options))

    def configure(self, cnf=None, **options):
        return super().configure(cnf, **said(options))

    config = configure


class Said(tk.StringVar):
    """The text of a status line."""

    def __init__(self, master=None, value=None, name=None):
        super().__init__(master, tr(value), name)

    def set(self, value):
        super().set(tr(value))
