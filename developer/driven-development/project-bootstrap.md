---
type: bonne_pratique
sujet: demarrage_de_projet
date: 2026-12-04
origine: protocole d'amorçage tiré d'audits de projets développés par agents (2026)
voir_aussi:
  - development-workflow.md
  - ../ai-agent/agent-team.md
  - ../ai-agent/agent-context.md
  - ../../tools/install/README.md
---

# Démarrer ou reprendre un projet

## L'idée

Installer les protections **avant** de multiplier les fonctions : un défaut de structure corrigé à la première fonction coûte peu, à la vingtième il coûte une refonte. Cette fiche donne l'ordre. Chaque étape renvoie vers sa fiche ; elle ne la recopie pas. Les étapes se suivent dans l'ordre, sans en sauter : une étape sans objet est notée « non applicable » avec sa raison. Ensuite, le développement courant suit simplement le flux de développement et l'équipe d'agents.

## Projet existant : inventaire d'abord

Avant de proposer quoi que ce soit : lister l'architecture et les dépendances, les points d'entrée, le stockage et ses formats, les tests et contrôles **réellement exécutés**, la sécurité, le diagnostic, la documentation, les exceptions aux contrôles. Classer chaque protection de la boîte à outils : déjà prouvée, présente sans preuve, absente, non applicable (avec raison), décision requise. On garde les conventions qui marchent ; on ne repart pas d'un squelette neuf et on n'installe pas un mécanisme concurrent.

L'ontologie s'extrait du code existant, puis se confronte à l'intention : méthode dans `ontology-driven-development.md`, section « Écrire l'ontologie d'un projet existant ». Ce qui diverge va dans ses « Écarts », jamais dans le corps.

## Les étapes

1. **Cadrer** (humain) : mission, utilisateurs, résultats attendus, hors périmètre, données manipulées et leur sensibilité, exposition (locale, réseau, publique), actions irréversibles. Un élément inconnu est noté comme hypothèse ; on ne bloque que ce qui en dépend.
2. **Choisir le profil**, cumulable :
   - outil local simple ;
   - application interactive (interface et données utilisateur) → + `../../design/ux-ui/ui-architecture.md` ;
   - service exposé ou permanent → + `../operations/observability.md` ;
   - données sensibles ou effets irréversibles → + revue humaine renforcée de la sécurité.
   Un petit projet garde toutes les règles de sécurité et d'intégrité.
3. **Installer la boîte à outils** avec `tools/install/toolbox_install.py install <projet>` (`../../tools/install/README.md`) : agents, commande `/change`, modèles, contrôles communs, fiches dans `doc/toolbox/` ; la révision installée est notée dans `doc/toolbox/VERSION.json`. Activer le hook. Remplir le manifeste du projet, `CLAUDE.md`, créé à partir de son modèle (`../ai-agent/agent-context.md`), et `toolbox-checks.json` (`test_paths` obligatoire).
4. **Vocabulaire et spécifications** : l'ontologie, puis les spécifications de la première version, avec leurs hypothèses visibles (`ontology-driven-development.md`, `spec-driven-development.md`). Elles se commitent avant tout test : le contrôle de traçabilité le tolère tant que le projet n'a aucun code.
5. **Essai technique jetable** (si la faisabilité d'une technique n'est pas prouvée) : voir plus bas.
6. **Maquette** (si interface) : l'écran principal et ses états importants (vide, en cours, erreur), montrés à l'humain sans code de production.
7. **Architecture** : `doc/architecture.md` (`../archi/architecture.md`), avec les volumes visés et les budgets de performance (`../archi/performance.md`).
8. **Découpage en lots** : `doc/lots.md`, voir plus bas.
9. **Validation humaine de la préparation** : spécifications et hypothèses, maquette, architecture, lots. La date est notée dans `doc/lots.md`. **Aucun code de production avant.** Vérification : `python3 tools/toolbox-checks/toolbox_checks.py startup`. Avec `startup_check` à `true` dans `toolbox-checks.json`, le hook refuse aussi tout commit de code tant que la préparation manque.
10. **Isoler le travail** : branche et worktree par changement, dans `workingtree/<nom>/` à la racine du projet, avec `workingtree/` dans `.gitignore` (voir le flux de développement).
11. **Sécurité** : `doc/security.md`, détecteur de secrets, contrôles de droits (`../security/code-security.md`, `../security/dependencies.md`).
12. **Chaîne de contrôle** : contrôle automatique du sens des dépendances ; commandes de tests, couverture et mutation branchées avec les seuils du flux de développement, réparties dans les quatre niveaux de contrôle avec leur durée maximale ; contrôle des exceptions (`check-exceptions.md`) ; CI qui teste la version fusionnée ; mesure automatique de la dérive avec sa référence (`drift-review.md`). Vérifier depuis un clone propre qu'une commande verte a vraiment exécuté des tests, et que chaque contrôle d'analyse (sens des dépendances, secrets, vocabulaire) échoue s'il n'a lu aucun fichier : un outil dont la version casse en silence passe sinon vert sur une analyse vide (mesuré : dependency-cruiser avec TypeScript 7). Prouver chaque contrôle une fois sur une violation volontaire.
13. **Interface** (si applicable) : fondations, premiers composants, un écran de référence (`../../design/ux-ui/ui-architecture.md`).
14. **Observabilité** (si service) : états de santé, journal structuré, une panne simulée (`../operations/observability.md`).
15. **Premier lot : une fonction de bout en bout**, avec l'équipe d'agents et le flux normal. Elle est petite mais traverse toutes les frontières : un vrai point d'entrée, une règle de l'ontologie, un effet enregistré, une erreur, un refus de droits si le projet en a, et le rendu réel s'il y a une interface. Au moins une violation de règle critique est vue refusée par un test.
16. **Revue avant d'élargir** : une revue de dérive complète (`drift-review.md`), menée par un agent neuf. Décision humaine : prêt, prêt avec limites acceptées et écrites, ou bloqué. Une protection non prouvée n'est jamais comptée comme faite.
17. **Lots suivants**, un par un, dans l'ordre de `doc/lots.md`.

## L'essai technique jetable

Il répond à une question de faisabilité avant qu'on choisisse une technique, pas à « est-ce que ça a l'air de marcher ».

- Avant : écrire les questions et le résultat attendu, chiffré quand c'est possible.
- Pendant : code jamais commité (dans `tmp/`, ignoré par git), données synthétiques, aucune donnée réelle.
- Après : noter dans un dossier de décision (`doc/changes/<nom>/proposal.md`) la technique retenue, les **mesures** et leur contexte (versions, matériel), et la liste de ce qui n'a **pas** été vérifié. Chaque point non vérifié est rattaché à un lot.
- Le code de l'essai n'est jamais repris en production : on le réécrit en TDD.

## Le découpage en lots

Un lot est un morceau livrable de la première version. Le découpage à l'intérieur d'un changement reste le travail de l'architecte ; ici, on décide **ce qui est livré, et dans quel ordre**.

- Un lot traverse toutes les couches et se termine par une application **utilisable**, essayée par l'humain. Jamais un lot par couche technique.
- Avant les lots, un **socle** : squelette, chaîne de contrôle, un premier test réel. Il ne contient aucune fonction.
- Le lot 1 est la première fonction de bout en bout. Ensuite, le plus risqué d'abord : perte de données, puis points que l'essai n'a pas vérifiés, puis confort.
- Un lot correspond à un changement `/change` : son plan technique détaillé s'écrit quand on le commence, pas avant. Lot trop gros pour être relu d'une traite (repère : plus de 12 critères) → on le coupe.
- Chaque exigence est dans un seul lot. Un projet d'une seule fonction a un seul lot.
- Le lot suivant commence après l'essai du précédent par l'humain.

Format de `doc/lots.md` (titres `###` et puces lus par le contrôle `startup`) :

```markdown
# Lots — <projet>

Validée le : AAAA-MM-JJ

## Socle
<Ce qu'il contient.>

## Lots

### Lot 1 — <ce que l'utilisateur peut faire>
<Raison de sa place ; point à vérifier.>
- `<fonction>.<exigence>`
- `<fonction>.<exigence>`

### Lot 2 — …
```

> Incident à l'origine de ces étapes : sur un projet neuf, l'agent avait écrit les spécifications et la maquette, puis demandé l'accord pour coder, sans architecture ni découpage. L'architecture était pourtant demandée par cette fiche ; rien ne vérifiait qu'elle existait, et rien ne demandait de lots.

## La sortie

Un court rapport dans `doc/bootstrap.md` : révision de la boîte à outils, profil, fichiers créés, état de chaque étape (prouvée, non applicable avec raison, partielle, bloquée), limites, prochaine étape autorisée.

## Après le démarrage

- Chaque évolution : `development-workflow.md` et `../ai-agent/agent-team.md`.
- Chaque bug : `bug-fixing.md`.
- Régulièrement : `drift-review.md` et `audits.md`.
- Leçon générale : `lessons-to-toolbox.md`.

## Erreurs à éviter

- Demander l'accord pour coder sans avoir montré l'architecture et les lots.
- Coder plusieurs fonctions avant d'avoir une première fonction de bout en bout prouvée.
- Créer des documents vides « pour plus tard ».
- Déclarer une protection installée parce que son fichier existe.
