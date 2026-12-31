# toolbox-checks

Contrôles communs, **indépendants de la stack** du projet, qui implémentent ceux décrits dans [development-workflow.md](../../developer/driven-development/development-workflow.md). Ils ne lisent que du Markdown (`doc/`) et des annotations dans les fichiers de test.

Prérequis : Python 3.9 ou plus, aucune dépendance.

## Ce qui est contrôlé

| Commande | Contrôle | Bloque |
|---|---|---|
| `vocabulary` | Aucun mot refusé de l'ontologie dans le dépôt (y compris dans les noms : `ContactService`, `contact_id`). Exemptés : `doc/changes/archive/`, `doc/toolbox/` (copie des fiches), les `proposal.md` des changements (ils expliquent les renommages), les `spec-extract.md` générés, et dans l'ontologie la table « Mots refusés » et les lignes contenant « Autrefois ». | Oui |
| `traceability` | Identifiants en double ; exigence sans critère ; test qui cite un identifiant inconnu ou une exigence au lieu d'un critère ; `test_paths` absent, ou ne désignant aucun fichier lisible, alors que le projet a une spécification ou une règle (un contrôle qui n'a rien lu ne passe pas pour vert) — simple avertissement tant que le projet n'a aucun code, pour pouvoir commiter les spécifications avant le premier test. Seules les annotations des fichiers de test (`test_paths`) comptent. Avec `mutation_paths` : règle critique appliquée hors du périmètre muté, ou « Appliquée où » sans chemin entre accents graves. Critères et règles testables sans test : avertissement. | Oui (sauf avertissements) |
| `traceability --strict` | Idem, et tout critère ou règle testable sans test bloque. | Oui |
| `traceability --write` | Régénère la ligne « Test » sous chaque critère et la section « Couverture » des fiches. | — |
| `extract` | Génère `spec-extract.md` dans chaque changement en cours, à partir des « Exigences touchées » de sa proposition : exigences, critères, règles de l'ontologie citées. | Oui (identifiant inconnu, rubrique absente) |
| `exceptions` | Chaque ligne `exception: <règle> — <motif> — revoir: AAAA-MM-JJ`, placée juste après un marqueur de commentaire, a une règle et un motif ; la date de réexamen (omise si l'exception est permanente) n'est ni dépassée ni à plus de 90 jours. Affiche le nombre d'exceptions par règle. Fichiers Markdown et `doc/` exclus. | Oui |
| `decisions` | Index des décisions de l'ontologie : chaque ligne cite un changement archivé (`archive/<dossier>`) qui existe, et un même changement n'est cité qu'une fois. Colonne « Statut » (si présente) : « En vigueur » ou « Remplacée par `archive/<dossier>` », ce dossier étant lui-même indexé. Un changement archivé absent de l'index : avertissement. | Oui (sauf avertissement) |
| `startup` | Préparation avant le premier code : `doc/architecture.md` rempli ; `doc/lots.md` avec au moins un lot et la ligne « Validée le : AAAA-MM-JJ » ; chaque exigence citée dans un lot existe et n'est que dans un seul. Exigence sans lot : avertissement. | Oui (sauf avertissement) |
| `commit` | `vocabulary` + `traceability` + `exceptions` + `decisions` ; régénère les lignes « Test » des spécifications et les extraits (un fichier régénéré bloque : l'ajouter au commit) ; puis les `commit_commands` du projet, lancés sans les variables `GIT_*` du hook. Avec `--stage` (option du hook fourni), les fichiers régénérés sont ajoutés à l'index au lieu de bloquer le commit. | Oui |
| `release <dossier>` | Limité aux exigences touchées du changement : chaque critère et chaque règle citée testable a un test ; chaque critère figure au bilan de `tasks.md` ; `proposal.md`, `tasks.md` et `review.md` présents ; dernier verdict du juge « Accepté », son passage cite la révision jugée (`Révision : <commit>`), et aucun fichier hors de `doc/` et des fichiers Markdown de la racine (README.md…) n'a changé depuis (commit, modification non commitée ou nouveau fichier) ; avertissement « rouge non prouvé » pour chaque critère ou règle dont le premier commit de test contient aussi du code ; aucune tâche ni vérification manuelle de `test-plan.md` non cochée ; aucun « À clarifier : » dans les exigences touchées ni dans le dossier ; aucune hypothèse restante dans leurs fiches. Un autre changement en cours ne bloque pas. | Oui |
| `release <dossier> --archive` | Idem, puis déplace le dossier vers `doc/changes/archive/AAAA-MM-JJ-<nom>/`. | Oui |
| `release <dossier> --decision [--archive]` | Décision sans code : `proposal.md` seul, aucune exigence touchée, rubrique « Décision » remplie, ligne « Validée le : AAAA-MM-JJ », aucun « À clarifier : ». Ni `tasks.md` ni `review.md` exigés. | Oui |

Ce qui reste **au projet**, car dépendant de la stack : la commande de tests, la couverture (lignes, branches) et le test de mutation avec les seuils du flux commun. On les branche via `commit_commands` et la CI.

## Installer dans un projet

1. Installer la boîte à outils avec `tools/install/toolbox_install.py` : il copie ce dossier entier dans le projet, sous `tools/toolbox-checks/`. L'outil n'analyse jamais son propre dossier : ses exemples et ses tests ne déclenchent aucun contrôle dans le projet.
2. Activer le hook :
   ```sh
   chmod +x tools/toolbox-checks/pre-commit
   git config core.hooksPath tools/toolbox-checks
   ```
   `core.hooksPath` remplace le dossier des hooks du projet ; pour que ses gardes locales ne disparaissent pas, `pre-commit` et `pre-push` lancent d'abord les hooks du même nom de `.git/hooks/` (un échec bloque). Un projet qui garde ses hooks dans un autre dossier appelle `tools/toolbox-checks/pre-commit` depuis le sien.
3. Remplir `toolbox-checks.json` à la racine du projet (créé à l'installation) : au minimum `test_paths`.
4. En CI : lancer `python3 tools/toolbox-checks/toolbox_checks.py commit`, et `release` avant l'intégration d'un changement.

## Configuration : `toolbox-checks.json`

Tout est optionnel, sauf `test_paths` dès que le projet a une spécification ou une règle.

```json
{
  "doc_dir": "doc",
  "test_paths": ["tests"],
  "exclude_dirs": ["generated"],
  "exclude_globs": ["*.min.js", "public/legacy/*"],
  "commit_commands": [
    "npm test -- --coverage"
  ]
}
```

| Clé | Rôle | Défaut |
|---|---|---|
| `doc_dir` | Dossier de documentation | `doc` |
| `test_paths` | Fichiers de test, seuls lus pour les annotations `@spec` / `@rule` : dossiers, fichiers, ou motifs (`src/*.test.ts` ; un `*` couvre aussi les sous-dossiers). Une annotation hors de ces chemins ne compte pas | **obligatoire** dès qu'il y a une spécification ou une règle |
| `exclude_dirs` | Dossiers ignorés, en plus de `.git`, `node_modules`, `vendor`, `dist`, `build`, `target`, `.venv`, `venv`, `coverage`, `workingtree`… | — |
| `exclude_globs` | Fichiers ignorés (chemin relatif à la racine) | — |
| `mutation_paths` | Motifs des fichiers que la mutation modifie (`src/domain/*.ts`). Si renseigné, chaque règle critique cite dans « Appliquée où », entre accents graves, des chemins de code, et chacun doit être dans ce périmètre | — (contrôle inactif) |
| `startup_check` | `true` : dès que le projet contient du code, `commit` lance aussi `startup` et refuse le commit si la préparation manque. Est du code tout fichier de l'index git hors `doc/`, chemins cachés, `tools/toolbox-checks/`, `toolbox-checks.json` et Markdown de la racine | `false` ; `true` dans le modèle des nouveaux projets |
| `long_commands` | Commandes longues du projet (`"./scripts/ci.sh --full"`), refusées à l'agent pendant une correction (voir « Garde des commandes longues ») | aucune (garde inactive) |
| `long_commands_branches` | Branches où elles sont refusées | `main`, `master`, `fix/*` |
| `commit_commands` | Commandes du projet lancées par `commit` (tests, couverture, lint) | aucune |

## Garde des commandes longues

`long_commands_guard.py` est un crochet `PreToolUse` de Claude Code, branché dans `.claude/settings.json` (créé à l'installation ; dans un projet qui a déjà ce fichier, y ajouter le crochet de `tools/templates/project/settings.json`). Sur les branches où l'on corrige, il refuse à l'agent les commandes de `long_commands` : une correction se vérifie par ce qui échouait, puis par les contrôles du commit ([bug-fixing.md](../../developer/driven-development/bug-fixing.md)). Sur la branche d'une fonction (`change/<nom>`), tout reste permis ; l'humain n'est jamais bloqué dans son terminal.

Une commande est reconnue si elle lance le même programme avec au moins les mêmes mots, dans n'importe quel ordre. La citer n'est pas la lancer. C'est un garde-fou contre l'oubli, pas une sécurité : une commande lancée par un autre script n'est pas vue.

Vérifier une fois qu'il agit : demander à l'agent `true || <commande longue>` sur la branche principale. La commande doit être refusée ; sans la garde, elle ne lancerait rien.

## Annoter un test

Un commentaire, dans la syntaxe du langage, n'importe où dans le fichier de test — idéalement juste au-dessus du test :

```python
# @spec facturation.refuser-modification-validee.ligne
def test_validated_invoice_refuses_line_edit(): ...
```

```ts
// @rule facture.validee-non-modifiable
it("refuses any edit on a validated invoice", () => { ... });
```

```php
/** @spec facturation.creer-facture.nominal */
public function testCreatesDraftInvoice(): void { ... }
```

- `@spec` cite un **critère d'acceptation** (`##### <id>` dans `doc/specs/`).
- `@rule` cite une **règle** de l'ontologie (table « Règles »).
- Un test peut porter plusieurs annotations.

## Formats lus

- Ontologie (`doc/ontology/*.md`) : tables des sections `## Règles` (identifiant, règle, testable « Oui » / « Non… » ; les colonnes suivantes, comme « Appliquée où », sont ignorées) et `## Mots refusés` (mot refusé, mot retenu) ; table de la section `## Index des décisions` (colonnes Date, Décision, Changement, Statut ; « Changement » cite `archive/<dossier>`, en texte ou en lien ; un index sans colonne « Statut » est toléré).
- Spécifications (`doc/specs/*.md`) : exigences en `### <id>`, critères en `##### <id>`, section `## Couverture`, section `## Hypothèses`. Les blocs de code sont ignorés.
- Changement (`doc/changes/<nom>/`, modèles dans `tools/templates/change/`) : `proposal.md` avec une rubrique `## Exigences touchées` (identifiants d'exigences), `tasks.md` avec cases `- [ ]` / `- [x]` et une section `## Bilan` en tableau, `review.md` avec des lignes `Verdict : Accepté` / `Verdict : À reprendre` seules sur leur ligne (la dernière compte) et, dans le dernier passage (`## Passage <n>`), une ligne `Révision : <commit>`, `test-plan.md` avec ses cases. Les dossiers dont le nom commence par `_` (comme `_templates`) ne sont pas des changements.

Formats détaillés : [spec-driven-development.md](../../developer/driven-development/spec-driven-development.md) et [ontology-driven-development.md](../../developer/driven-development/ontology-driven-development.md).

## Développer ces contrôles

```sh
python3 -m unittest discover tools/toolbox-checks/tests
```

Toute modification passe ses tests et ajoute une entrée au `CHANGELOG.md` de la boîte à outils.
