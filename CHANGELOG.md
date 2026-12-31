# Journal des versions

Chaque version liste ce qui change et les **actions à faire dans les projets** qui la copient. Mise à jour d'un projet : `tools/install/README.md`.

- **Majeure** : un projet doit agir pour que ses contrôles passent encore.
- **Mineure** : règle, fiche ou contrôle ajouté, sans action obligatoire.
- **Correctif** : précision sans effet sur les projets.

## v1.6.0 — 2026-12-31

### Ce qui change

- **Une correction s'arrête quand la preuve est faite** (`development-workflow.md`, `bug-fixing.md`, `agent-practices.md`, agent `developer`) : ce qui échouait, puis les contrôles du commit, rien d'autre. Avant, la fiche sur les bugs demandait de rejouer toute la suite, et rien ne disait quand s'arrêter.
- **Garde des commandes longues** (`tools/toolbox-checks/long_commands_guard.py`) : crochet de Claude Code qui refuse à l'agent les commandes de `long_commands` sur la branche principale et sur `fix/*`. Inactive tant que `long_commands` est vide.
- **Branche d'une correction** : `fix/<nom>` au lieu de `change/<nom>`.
- **Tests indépendants du jour et de la vitesse de la machine** (`test-quality.md`).
- **Revue de dérive** : sixième examen, les règles de travail qui se contredisent.

### Actions dans les projets

1. Mettre à jour : `python3 tools/install/toolbox_install.py install <projet>`.
2. Lister les commandes longues du projet dans `long_commands` (`toolbox-checks.json`).
3. Si le projet avait déjà un `.claude/settings.json`, y ajouter le crochet de `tools/templates/project/settings.json` : l'installation le signale.
4. Supprimer du `CLAUDE.md` du projet toute règle qui demande la CI complète après une correction.

## v1.5.0 — 2026-12-29

### Ce qui change

- **Test de mutation** (`development-workflow.md`) : pour chaque mutant, lancer d'abord les tests qui exécutent le fichier modifié et s'arrêter au premier échec ; toute la suite seulement avant de conclure à un survivant.
- **Test de mutation** : aucun processus lancé par l'outil ne survit au passage.

### Actions dans les projets

1. Mettre à jour : `python3 tools/install/toolbox_install.py install <projet>`.
2. Aligner l'outil de mutation du projet sur ces deux règles, chacune prouvée par un test.

## v1.4.0 — 2026-12-29

### Ce qui change

- **Emplacement des worktrees** : `workingtree/<nom>/` à la racine du projet, au lieu de `../<projet>--<nom>` à côté du dépôt. Tout ce qui touche au projet reste dans son dossier. Le flux de développement, la fiche de démarrage et `/change` sont alignés.
- **Contrôles communs** : `workingtree` est exclu par défaut, pour ne pas lire les copies de travail avec la copie principale.

### Actions dans les projets

1. Mettre à jour : `python3 tools/install/toolbox_install.py install <projet>`.
2. Ajouter `workingtree/` à `.gitignore`, et l'exclure des outils du projet qui parcourent tout le dépôt.
3. Déplacer un worktree existant quand aucun agent n'y travaille : `git worktree move ../<projet>--<nom> workingtree/<nom>`, depuis la copie principale.

## v1.3.0 — 2026-12-29

Corrections issues du démarrage d'un projet neuf, où l'agent demandait à coder sans architecture ni découpage.

### Ce qui change

- **Démarrage d'un projet neuf** (`project-bootstrap.md`) : étapes ajoutées pour le vocabulaire et les spécifications, l'essai technique jetable, la maquette, le découpage en lots et la validation humaine de la préparation, toutes avant le premier code.
- **Lots** : nouveau document `doc/lots.md`, un socle puis des lots utilisables, essayés un par un par l'humain.
- **Verrou avant le code** : nouvelle commande `startup` (architecture remplie, lots écrits et validés, chaque exigence dans un seul lot). `/change` la lance tant que le projet n'a rien livré. Avec la nouvelle clé `startup_check`, le commit la lance aussi dès que le projet contient du code ; elle est activée dans le modèle des nouveaux projets.
- **Spécifications avant les tests** : `test_paths` sans aucun fichier lisible est un avertissement tant que le projet n'a aucun code, et reste une erreur ensuite. Avant, les spécifications ne pouvaient pas être commitées avant le premier test.
- **Architecte** : il lit `doc/architecture.md` et signale tout écart.

### Actions dans les projets

1. Mettre à jour : `python3 tools/install/toolbox_install.py install <projet>`.
2. Projet pas encore codé : ajouter `"startup_check": true` dans `toolbox-checks.json`, écrire `doc/architecture.md` et `doc/lots.md`.
3. Projet déjà en développement : rien d'obligatoire ; sans la clé, le commit ne change pas.

## v1.2.1 — 2026-12-04

### Ce qui change

- `mutation_paths` : `**/` couvre aussi les fichiers placés directement dans le dossier (`src/domain/**/*.ts` couvre `src/domain/a.ts`), comme dans les outils de mutation. Sans cela, un motif correct était refusé.

### Actions dans les projets

Aucune.

## v1.2.0 — 2026-12-04

### Ce qui change

- **TDD vérifiable** : `release` avertit, pour chaque critère ou règle du changement, quand le premier commit qui ajoute son test contient aussi du code (« rouge non prouvé »). Le développeur commite le test seul et note au bilan le commit et l'échec vu ; le juge lit chaque avertissement.
- **Périmètre de mutation contrôlé** : nouvelle clé `mutation_paths` dans `toolbox-checks.json`. Si elle est renseignée, chaque règle critique cite dans « Appliquée où » des chemins de code entre accents graves, tous dans le périmètre muté, sinon `traceability` (donc le commit) échoue.
- **Hook sans double commit** : `pre-commit` appelle `commit --stage`, qui ajoute lui-même à l'index les spécifications et extraits régénérés. Sans `--stage`, le comportement est inchangé (le commit est bloqué).
- **Coût mesuré** : modèle `journal.md` du changement, tenu par `/change` (durée de chaque étape et de chaque agent, allers-retours). Les jetons restent à relever par l'humain.

### Actions dans les projets

1. Mettre à jour : `python3 tools/install/toolbox_install.py install <projet>`.
2. Renseigner `mutation_paths` dans `toolbox-checks.json` (les mêmes motifs que la configuration de la mutation), et mettre des chemins entre accents graves dans « Appliquée où » de chaque règle critique ; sans la clé, rien ne change.
3. Si le projet appelle `toolbox_checks.py commit` à la main dans son propre hook, ajouter `--stage` pour profiter de l'ajout automatique.

## v1.1.1 — 2026-12-04

### Ce qui change

- La livraison (`release`) n'exige plus un nouveau passage du juge quand seuls des fichiers Markdown de la racine (README.md…) changent après le verdict. Avant, il fallait les sortir du dépôt le temps de la livraison.

### Actions dans les projets

Aucune.

## v1.1.0 — 2026-12-04

Corrections issues du premier projet bâti avec l'équipe d'agents (gestionnaire de notes Markdown).

### Ce qui change

- **Hooks** : `pre-commit` et `pre-push` de `tools/toolbox-checks/` lancent d'abord les hooks du même nom de `.git/hooks/`. Avant, activer `core.hooksPath` supprimait en silence les gardes locales du projet (adresse de commit, secrets). Un hook local qui échoue bloque.
- **Contrôle qui n'a rien lu** : `traceability` échoue si `test_paths` ne désigne aucun fichier lisible alors que le projet a des critères ou des règles (un chemin mal écrit passait vert).
- **Tests isolés de git** : les `commit_commands` sont lancés sans les variables `GIT_*` posées dans un hook. Avant, des tests qui créent leurs dépôts temporaires corrompaient l'index du commit en cours.
- **Périmètre de la mutation** : il couvre chaque chemin de « Appliquée où » d'une règle critique (infrastructure et frontière comprises), sinon le juge bloque. Fiche de flux et définition du juge mises à jour.
- **Rendu aux largeurs limites** : le modèle de plan de test contient une vérification manuelle mesurée dans un vrai navigateur (largeurs minimale et maximale, contenu le plus long) ; la QA doit l'écrire pour toute interface touchée et le designer chiffre le pire cas d'une imbrication ou d'une liste.
- **Démarrage** : chaque contrôle d'analyse doit échouer s'il n'a lu aucun fichier ; chacun est prouvé une fois sur une violation volontaire.

### Actions dans les projets

1. Mettre à jour : `python3 tools/install/toolbox_install.py install <projet>`, puis `chmod +x tools/toolbox-checks/pre-push`.
2. Si le projet a ses propres hooks dans `.git/hooks/`, rien d'autre : ils sont de nouveau lancés. S'il les avait recopiés dans le hook de la boîte à outils, retirer la copie.
3. Vérifier que `test_paths` désigne bien des fichiers de test ; le contrôle le refuse sinon.
4. Pour un projet avec une règle critique : ajouter à la mutation les dossiers listés dans « Appliquée où ».
5. Un changement en cours avec une interface : ajouter au `test-plan.md` la ligne de rendu aux largeurs limites (voir le modèle).

## v1.0.0 — 2026-12-04

Première version numérotée.

### Ce qui change

- **Installation et mise à jour outillées** (`tools/install/`) : un script copie agents, commande, modèles, contrôles et fiches dans le projet, note la révision et l'empreinte de chaque fichier (`doc/toolbox/VERSION.json`), refuse de mettre à jour une copie modifiée dans le projet, et compare la copie à la boîte à outils (`check`).
- **Commande `/change`** (`tools/commands/change.md`) : la session principale y trouve tout le pipeline de l'équipe d'agents (taille du changement, ordre, brief, allers-retours, prêt et terminé). La fiche de l'équipe d'agents y renvoie.
- **Fiches copiées dans le projet** (`doc/toolbox/`), et **modèle du manifeste** du projet (`tools/templates/project/CLAUDE.md`) qui y renvoie, lois UI comprises.
- **Contrôles communs** :
  - `test_paths` devient obligatoire dès qu'il y a une spécification ou une règle ; seules les annotations des fichiers de test comptent (une annotation dans le code de production ne prouve plus un critère). Les motifs (`src/*.test.ts`) sont acceptés.
  - le verdict du juge est lié à sa révision : `Révision : <commit>` dans le dernier passage, et aucun fichier hors de `doc/` modifié depuis ;
  - nouvelle commande `exceptions` (règle, motif, date de réexamen à 90 jours au plus), lancée à chaque commit ;
  - `doc/toolbox/` est exclu du contrôle du vocabulaire.
- **Cohérence** : cibles d'au moins 24 × 24 px partout et 44 × 44 px sur écran tactile ; un audit à chaque revue de dérive ; liste complète des exemptions du vocabulaire ; mention d'un produit retirée des lois UI.

### Actions dans les projets

Pour un projet qui avait copié la boîte à outils à la main :

1. Lancer `python3 tools/install/toolbox_install.py install <projet>` depuis la boîte à outils, puis relire le diff : les copies sont remplacées, `CLAUDE.md` et `toolbox-checks.json` ne sont créés que s'ils n'existent pas.
2. Dans `toolbox-checks.json`, renseigner `test_paths` (dossiers ou motifs des fichiers de test).
3. Dans le `CLAUDE.md` du projet, renvoyer vers les fiches de `doc/toolbox/` et vers la commande `/change`.
4. Pour un changement en cours déjà jugé « Accepté » : faire repasser le juge, qui ajoute la ligne `Révision : <commit>`.
5. Ajouter un motif à chaque ligne `exception:` qui n'en a pas ; ramener à 90 jours au plus les dates de réexamen plus lointaines.
