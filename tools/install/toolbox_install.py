#!/usr/bin/env python3
"""Installe ou met à jour la boîte à outils dans un projet, et vérifie la copie.

  install <projet> [--force]   copie (ou met à jour) les fichiers de la boîte à outils dans le projet
  check <projet>               compare la copie du projet à son manifeste et à la boîte à outils

Ce qui est copié (fichiers suivis par git uniquement) :
  tools/agents/*.md (sauf README)  -> .claude/agents/
  tools/commands/*.md              -> .claude/commands/
  tools/templates/change/*.md      -> doc/changes/_templates/
  tools/toolbox-checks/            -> tools/toolbox-checks/
  fiches (*.md de developer/, design/, tools/, README.md, CHANGELOG.md ; jamais un CLAUDE.md) -> doc/toolbox/
Créés seulement s'ils n'existent pas (ils appartiennent ensuite au projet) :
  tools/templates/project/CLAUDE.md            -> CLAUDE.md
  tools/templates/project/toolbox-checks.json  -> toolbox-checks.json
  tools/templates/project/settings.json        -> .claude/settings.json (garde des commandes longues)

Le manifeste doc/toolbox/VERSION.json note la révision installée et l'empreinte de chaque
fichier copié. Une copie modifiée dans le projet bloque la mise à jour (sauf --force).

Python 3.9+, bibliothèque standard uniquement. Ne modifie jamais la configuration git du projet.
"""
import argparse
import datetime
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path, PurePosixPath
from typing import Dict, List, Optional

MANIFEST = "doc/toolbox/VERSION.json"
DOC_COPY = "doc/toolbox"
DOC_ROOTS = ("developer/", "design/", "tools/")
DOC_FILES = ("README.md", "CHANGELOG.md")
PROJECT_TEMPLATES = {
    "tools/templates/project/CLAUDE.md": "CLAUDE.md",
    "tools/templates/project/toolbox-checks.json": "toolbox-checks.json",
    "tools/templates/project/settings.json": ".claude/settings.json",
}
GUARD = "long_commands_guard.py"


class InstallError(Exception):
    pass


def _git(cwd: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        raise InstallError(f"git {' '.join(args)} : {result.stderr.strip()}")
    return result.stdout


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def toolbox_revision(toolbox: Path, allow_dirty: bool = False) -> str:
    """Révision de la boîte à outils (étiquette de version si elle existe). Refuse un
    dépôt modifié : la révision notée dans le projet ne correspondrait à rien."""
    if _git(toolbox, "status", "--porcelain", "--untracked-files=no").strip() and not allow_dirty:
        raise InstallError("la boîte à outils a des modifications non commitées : commiter d'abord")
    return _git(toolbox, "describe", "--tags", "--always", "--dirty").strip()


def planned_files(toolbox: Path) -> Dict[str, Path]:
    """{chemin dans le projet : fichier source} pour tout ce qui est copié."""
    tracked = [PurePosixPath(p) for p in _git(toolbox, "ls-files").split("\n") if p]
    plan: Dict[str, Path] = {}
    for rel in tracked:
        text = rel.as_posix()
        source = toolbox / text
        if not source.is_file():
            continue  # supprimé dans la copie de travail
        if text.startswith("tools/agents/") and rel.suffix == ".md" and rel.name != "README.md" and len(rel.parts) == 3:
            plan[f".claude/agents/{rel.name}"] = source
        if text.startswith("tools/commands/") and rel.suffix == ".md" and len(rel.parts) == 3:
            plan[f".claude/commands/{rel.name}"] = source
        if text.startswith("tools/templates/change/") and rel.suffix == ".md":
            plan[f"doc/changes/_templates/{rel.name}"] = source
        if text.startswith("tools/toolbox-checks/"):
            plan[text] = source
        # Un CLAUDE.md copié serait chargé comme instructions par l'agent : jamais copié.
        if rel.suffix == ".md" and rel.name != "CLAUDE.md" and (text.startswith(DOC_ROOTS) or text in DOC_FILES):
            plan[f"{DOC_COPY}/{text}"] = source
    return plan


def read_manifest(project: Path) -> Optional[dict]:
    path = project / MANIFEST
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def guard_is_connected(project: Path) -> bool:
    """La garde des commandes longues est-elle citée dans les réglages Claude Code du projet ?"""
    settings = project / ".claude/settings.json"
    return settings.is_file() and GUARD in settings.read_text(encoding="utf-8")


def local_changes(project: Path, manifest: dict) -> Dict[str, List[str]]:
    """Copies modifiées ou supprimées dans le projet depuis l'installation."""
    modified, missing = [], []
    for rel, digest in sorted(manifest["files"].items()):
        path = project / rel
        if not path.exists():
            missing.append(rel)
        elif _sha256(path) != digest:
            modified.append(rel)
    return {"modified": modified, "missing": missing}


def install(toolbox: Path, project: Path, force: bool = False, allow_dirty: bool = False,
            today: Optional[str] = None) -> Dict[str, List[str]]:
    """Installe ou met à jour. Renvoie les fichiers ajoutés, mis à jour, retirés et créés."""
    toolbox, project = toolbox.resolve(), project.resolve()
    if not project.is_dir():
        raise InstallError(f"projet introuvable : {project}")
    if project == toolbox:
        raise InstallError("le projet et la boîte à outils sont le même dossier")
    revision = toolbox_revision(toolbox, allow_dirty)
    previous = read_manifest(project)
    if previous and not force:
        changes = local_changes(project, previous)
        touched = changes["modified"] + changes["missing"]
        if touched:
            raise InstallError(
                "copies modifiées dans le projet (une copie ne se modifie pas : adapter le manifeste "
                "du projet, ou remonter la correction dans la boîte à outils) :\n  "
                + "\n  ".join(touched)
                + "\nRelancer avec --force pour les écraser."
            )
    plan = planned_files(toolbox)
    report: Dict[str, List[str]] = {"added": [], "updated": [], "removed": [], "created": []}
    old_files = previous["files"] if previous else {}
    for rel, source in sorted(plan.items()):
        target = project / rel
        if rel not in old_files and not target.exists():
            report["added"].append(rel)
        elif not target.exists() or _sha256(target) != _sha256(source):
            report["updated"].append(rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        if source.stat().st_mode & 0o111:
            target.chmod(target.stat().st_mode | 0o111)
    for rel in sorted(set(old_files) - set(plan)):
        target = project / rel
        if target.exists():
            target.unlink()
        report["removed"].append(rel)
    for source_rel, target_rel in PROJECT_TEMPLATES.items():
        source, target = toolbox / source_rel, project / target_rel
        if source.is_file() and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            report["created"].append(target_rel)
    manifest = {
        "revision": revision,
        "installed": today or datetime.date.today().isoformat(),
        "files": {rel: _sha256(project / rel) for rel in sorted(plan)},
    }
    (project / MANIFEST).write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def check(toolbox: Path, project: Path) -> Dict[str, object]:
    """État de la copie : modifications locales, et écarts avec la boîte à outils actuelle."""
    toolbox, project = toolbox.resolve(), project.resolve()
    manifest = read_manifest(project)
    if manifest is None:
        raise InstallError(f"boîte à outils non installée dans {project} ({MANIFEST} absent)")
    plan = planned_files(toolbox)
    files = manifest["files"]
    return {
        "installed": manifest["revision"],
        "available": _git(toolbox, "describe", "--tags", "--always", "--dirty").strip(),
        **local_changes(project, manifest),
        "outdated": sorted(r for r in plan if r in files and _sha256(plan[r]) != files[r]),
        "new": sorted(set(plan) - set(files)),
        "withdrawn": sorted(set(files) - set(plan)),
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Installer ou vérifier la boîte à outils dans un projet.")
    parser.add_argument("--toolbox", default=str(Path(__file__).resolve().parents[2]),
                        help="racine de la boîte à outils (défaut : celle qui contient ce script)")
    sub = parser.add_subparsers(dest="command", required=True)
    i = sub.add_parser("install", help="installer ou mettre à jour")
    i.add_argument("project")
    i.add_argument("--force", action="store_true", help="écraser les copies modifiées dans le projet")
    i.add_argument("--allow-dirty", action="store_true", help="accepter une boîte à outils non commitée (essai)")
    c = sub.add_parser("check", help="comparer la copie du projet à la boîte à outils")
    c.add_argument("project")
    args = parser.parse_args(argv)
    toolbox, project = Path(args.toolbox), Path(args.project)
    try:
        if args.command == "install":
            report = install(toolbox, project, force=args.force, allow_dirty=args.allow_dirty)
            labels = {"added": "ajouté", "updated": "mis à jour", "removed": "retiré", "created": "créé (à remplir)"}
            for key, label in labels.items():
                for rel in report[key]:
                    print(f"  {label} : {rel}")
            print(f"[Installation] OK — révision {read_manifest(project)['revision']}")
            print("  Hook à activer une fois : git config core.hooksPath tools/toolbox-checks")
            print("  (les hooks pre-commit et pre-push de .git/hooks/ restent lancés en premier)")
            if not guard_is_connected(project):
                print("  ! Garde des commandes longues non branchée : ajouter à .claude/settings.json le crochet de "
                      "tools/templates/project/settings.json (boîte à outils)")
            return 0
        state = check(toolbox, project)
        problems = state["modified"] + state["missing"]
        for key, label in (("modified", "copie modifiée"), ("missing", "copie supprimée")):
            for rel in state[key]:
                print(f"  ✗ {label} : {rel}")
        for key, label in (("outdated", "différent de la boîte à outils"), ("new", "nouveau dans la boîte à outils"),
                           ("withdrawn", "retiré de la boîte à outils")):
            for rel in state[key]:
                print(f"  ! {label} : {rel}")
        behind = len(state["outdated"]) + len(state["new"]) + len(state["withdrawn"])
        print(f"[Copie] installée : {state['installed']} ; disponible : {state['available']} ; "
              f"{len(problems)} modification(s) locale(s), {behind} écart(s) avec la boîte à outils")
        return 1 if problems else 0
    except InstallError as error:
        print(f"  ✗ {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
