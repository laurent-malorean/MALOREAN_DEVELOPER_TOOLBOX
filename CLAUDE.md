# MALOREAN_DEVELOPER_TOOLBOX

Boîte à outils centrale pour **développer mes projets avec une équipe d'agents IA**. C'est son but : tout projet travaille avec l'équipe d'agents (`developer/ai-agent/agent-team.md`). Ce repo ne contient pas d'application : fiches, définitions d'agents, modèles et contrôles que les projets copient et appliquent.

## Rôle de ce repo

Ce repo définit les bonnes pratiques ; les projets de développement les appliquent. Chaque projet a sa propre stack.

- **Ici** : le *quoi* et le *pourquoi* (méthodes, formats, règles, seuils), et les **contrôles communs** quand ils ne dépendent pas de la stack (`tools/toolbox-checks/` : ils ne lisent que du Markdown et des annotations de test). Ils sont écrits une seule fois, testés, et copiés tels quels dans les projets.
- **Dans chaque projet** : uniquement ce qui dépend de sa stack (commande de tests, couverture, test de mutation, CI), avec les seuils fixés ici.
- Avant de renvoyer une implémentation aux projets, vérifier si elle dépend vraiment de la stack ; sinon, elle appartient à ce repo.
- **Python pour la structure, le LLM pour le sens.** Les contrôles en code ne vérifient que ce qui est vrai ou faux sans interprétation (un fichier existe, une case est cochée, un identifiant cité existe, un mot précis de la liste est présent). Toute vérification qui demande d'interpréter (complétude d'une spécification, pertinence, synonymes, cohérence métier) va dans la liste de contrôle d'un agent, jamais dans le code. Ne pas faire grossir les contrôles en code avec des règles au cas par cas.
- Rédiger chaque fiche pour qu'un projet puisse l'appliquer sans autre contexte : règles explicites, seuils chiffrés, modèles à copier.

## Utiliser ce repo dans un projet

- Un projet n'a pas accès à ce repo : il en reçoit une **copie**, installée et mise à jour par `tools/install/toolbox_install.py` (voir `tools/install/README.md`). Agents dans `.claude/agents/`, commande `/change` dans `.claude/commands/`, modèles dans `doc/changes/_templates/`, contrôles dans `tools/toolbox-checks/`, fiches dans `doc/toolbox/`, révision et empreintes dans `doc/toolbox/VERSION.json`. Le projet ne modifie jamais une copie.
- Démarrage ou reprise d'un projet : suivre `developer/driven-development/project-bootstrap.md`.
- Le `CLAUDE.md` du projet est son manifeste (`developer/ai-agent/agent-context.md`), créé depuis `tools/templates/project/CLAUDE.md` : il renvoie vers les fiches copiées dans `doc/toolbox/` et décrit comment le projet implémente la partie propre à sa stack (commandes de tests, de couverture et de mutation, seuils, emplacement des constantes de design).
- Exception assumée à « une information, un seul endroit » : les définitions d'agents et la commande `/change` sont autonomes. Un agent lancé avec un contexte neuf ne lit pas les fiches : sa définition reprend les règles dont il a besoin. La commande `/change` est le seul endroit qui décrit l'ordre du pipeline.

## Versions

- Toute modification d'un fichier copié dans les projets ajoute une entrée à `CHANGELOG.md`, avec les **actions à faire dans les projets**, puis une étiquette `vX.Y.Z` sur le commit.
- Version majeure : un projet doit agir pour que ses contrôles passent encore (format, configuration obligatoire). Version mineure : règle, fiche ou contrôle ajouté. Correctif : précision sans effet sur les projets.
- Tests à faire passer avant chaque commit : `python3 -m unittest discover tools/toolbox-checks/tests` et `python3 -m unittest discover tools/install/tests` (la CI les relance).

## Contenu

- **Architecture** — patterns, structures de projet, choix techniques de référence.
- **Bonnes pratiques**
  - **Dev** — conventions de code, tests, revue, outillage.
  - **Design** — lois UX/UI, principes d'interface, accessibilité.
- **Constantes** — valeurs réutilisables telles quelles d'un projet à l'autre (ex. palettes de couleurs, typographies, espacements, breakpoints).

## Organisation

```
developer/
  archi/              Architecture, robustesse et performance
  driven-development/ Flux de développement, méthodes « pilotées par » (ontologie, spécification), démarrage, bugs, exceptions, dérive, audits, capitalisation
  security/           Sécurité du code et des dépendances
  testing/            Qualité des tests
  operations/         Observabilité et diagnostic
  ai-agent/           Comportement de l'agent IA, contexte des agents, équipe d'agents séquentielle
design/
  ux-ui/          Lois UI et architecture de l'interface
tools/
  agents/         Définitions des agents de l'équipe (QA, architecte, designer, développeur, juge) → .claude/agents/
  commands/       Commande /change, qui mène l'équipe d'agents dans un projet → .claude/commands/
  templates/      Modèles : fichiers d'une PR (change/ → doc/changes/_templates/), manifeste et configuration du projet (project/)
  toolbox-checks/ Contrôles communs indépendants de la stack (Python 3.9+, sans dépendance), avec leurs tests
  install/        Installation, mise à jour et vérification de la copie dans un projet, avec ses tests
CHANGELOG.md      Journal des versions et actions à faire dans les projets
constants/        Constantes (palettes, tokens…) — à créer au besoin
```

Ajouter un nouveau thème dans le dossier qui correspond à sa catégorie ; créer un sous-dossier quand un thème regroupe plusieurs fichiers.

## Conventions communes à mes projets

- `doc/` : documentation du produit développé.
  - `doc/ontology/ontology.md` : ontologie (ce que sont les choses) ; fichiers par domaine à côté.
  - `doc/specs/<fonction>.md` : spécification de référence (ce que fait le système).
  - `doc/architecture.md` et `doc/lots.md` : architecture et découpage en lots, validés avant le premier code.
  - `doc/changes/<nom>/` : changement en cours, une PR (proposition, extrait généré, plans, plan de test, tâches, revue du juge) ; `doc/changes/_templates/` : modèles ; `doc/changes/archive/` une fois livré.
- Les projets suivent un flux unique, en TDD, avec seuils de couverture et contrôles : `developer/driven-development/development-workflow.md`. Il s'appuie sur :
  - `developer/driven-development/ontology-driven-development.md` (contenu de l'ontologie, règles du vocabulaire) ;
  - `developer/driven-development/spec-driven-development.md` (format des spécifications, des changements et des identifiants).
- Toute bibliothèque ajoutée est vérifiée (maintenance, sécurité, licence, dépendances indirectes) avant l'ajout, puis surveillée en continu : voir `developer/security/dependencies.md`.

## Conventions de rédaction

- Documents en français, en Markdown.
- En-tête YAML en tête de fichier quand le document vient d'une source externe : `source`, `date_analyse`, `type`, puis les métadonnées utiles (catégories, nombre d'éléments…).
- Un fichier = un sujet. Titres hiérarchisés (`##`, `###`) pour rester lisible et indexable.
- Contenu actionnable : énoncé, principe, exemples, bonnes pratiques, erreurs à éviter.
- Constantes : stockées dans un format directement réutilisable (Markdown avec valeurs exactes, et si utile JSON/CSS à côté).

## Fichiers privés

- `CLAUDE.local.md` et `_SECRET/` sont ignorés par git : ne jamais en copier le contenu ailleurs ni le committer.
