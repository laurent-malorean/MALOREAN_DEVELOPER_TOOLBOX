#!/usr/bin/env python3
"""Garde des commandes longues : crochet PreToolUse de Claude Code sur l'outil Bash.

Refuse à l'agent les commandes longues du projet sur les branches où l'on corrige. Une correction
se vérifie par ce qui échouait, puis par les contrôles du commit, rien de plus
(developer/driven-development/bug-fixing.md). L'humain n'est pas concerné : son terminal ne passe
pas par ce crochet.

Configuration, dans toolbox-checks.json à la racine du projet :
  long_commands           commandes longues (["./scripts/ci.sh --full", "npm run test:mutation"]) ;
                          absente ou vide : la garde ne refuse rien
  long_commands_branches  branches où elles sont refusées (défaut : main, master, fix/*)

Une commande correspond si elle lance le même programme et contient tous les autres mots, dans
n'importe quel ordre. La citer (grep, message de commit) n'est pas la lancer.
C'est un garde-fou contre l'oubli, pas une sécurité : ce qu'elle ne sait pas lire passe.

Lit le JSON de Claude Code sur l'entrée ; un refus est un JSON sur la sortie ; rend toujours 0.
Python 3.9+, bibliothèque standard uniquement.
"""
import fnmatch
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Iterator, List, Optional, Tuple

CONFIG_NAME = "toolbox-checks.json"
DEFAULT_BRANCHES = ["main", "master", "fix/*"]
SEPARATORS = ";&|()\n"
# Mots qui précèdent un programme sans en être un.
WRAPPERS = {"{", "then", "do", "else", "time", "nohup", "exec", "env", "bash", "sh", "!"}
ASSIGNMENT = re.compile(r"^[A-Za-z_]\w*=")
REASON = (
    "Commande longue refusée sur la branche « {branch} » : {command}. Une correction se vérifie par ce qui "
    "échouait (ciblé), puis par les contrôles du commit, rien de plus. Une commande longue se lance à la fin "
    "d'une nouvelle fonction, sur sa branche. Si l'humain l'a demandée, lui donner la commande à lancer dans "
    "son terminal ; ne pas contourner ce refus."
)


def _tokens(text: str) -> List[str]:
    lexer = shlex.shlex(text, posix=True, punctuation_chars=SEPARATORS)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    return list(lexer)


def simple_commands(text: str) -> Iterator[List[str]]:
    """Les commandes simples de `text`, chacune en mots, sans variables ni mots d'enrobage."""
    try:
        tokens = _tokens(text)
    except ValueError:  # guillemet isolé (commentaire, texte joint) : lire ce qui se lit, ligne à ligne
        tokens = []
        for line in text.split("\n"):
            try:
                tokens += _tokens(line) + ["\n"]
            except ValueError:
                continue
    words: List[str] = []
    for token in tokens + ["\n"]:
        if token and all(c in SEPARATORS for c in token):
            if words:
                yield words
            words = []
        elif words or not (token in WRAPPERS or ASSIGNMENT.match(token)):
            words.append(token)


def _same_program(launched: str, configured: str) -> bool:
    wanted = configured[2:] if configured.startswith("./") else configured
    return launched == wanted or launched.endswith("/" + wanted)


def matches(words: List[str], long_command: str) -> bool:
    wanted = shlex.split(long_command)
    return bool(wanted) and _same_program(words[0], wanted[0]) and all(w in words[1:] for w in wanted[1:])


def _git(folder: Path, *args: str) -> str:
    try:
        result = subprocess.run(["git", *args], cwd=folder, capture_output=True, text=True)
    except OSError:  # dossier absent
        return ""
    return result.stdout.strip() if result.returncode == 0 else ""


def _config(folder: Path) -> Tuple[List[str], List[str]]:
    root = _git(folder, "rev-parse", "--show-toplevel")
    path = Path(root) / CONFIG_NAME
    if not root or not path.is_file():
        return [], []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("long_commands", []), data.get("long_commands_branches", DEFAULT_BRANCHES)


def refusal(command: str, cwd: str) -> Optional[str]:
    """Le motif du refus de `command`, lancée depuis `cwd` ; rien si elle est permise."""
    folder = Path(cwd)
    for words in simple_commands(command):
        if words[0] == "cd" and len(words) > 1:
            folder = folder / words[1]
            continue
        # Un script lancé par le chemin d'une autre copie de travail agit sur cette copie.
        launched = folder / words[0]
        place = launched.parent if "/" in words[0] and launched.is_file() else folder
        long_commands, branches = _config(place)
        for long_command in long_commands:
            if matches(words, long_command):
                branch = _git(place, "branch", "--show-current")
                if any(fnmatch.fnmatchcase(branch, pattern) for pattern in branches):
                    return REASON.format(branch=branch, command=long_command)
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
        reason = refusal(data["tool_input"]["command"], data.get("cwd") or ".")
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"garde des commandes longues : entrée ou configuration illisible ({error})", file=sys.stderr)
        return 0
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
