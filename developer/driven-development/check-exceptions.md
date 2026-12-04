---
type: bonne_pratique
sujet: exceptions_aux_controles
date: 2026-12-04
origine: audits de contrôles contournés dans des projets développés par agents (2026)
voir_aussi:
  - development-workflow.md
  - ../testing/test-quality.md
---

# Exceptions aux contrôles

## L'idée

Désactiver une règle d'analyse, ignorer un test, exclure un fichier de la couverture : c'est parfois légitime. Mais une exception sans raison est un contrôle qui ne protège plus rien — et un agent qui veut un résultat vert la trouve vite. Une exception est donc une **décision écrite**, visible, et réexaminée.

## Ce qui compte comme exception

Désactivation d'une règle d'analyse statique ou de typage, test ignoré ou marqué « à passer », exclusion de couverture ou de mutation, règle d'architecture suspendue, alerte de dépendance écartée, contrôle de mise en forme ou de sécurité neutralisé, seuil abaissé.

## Les règles

### 1. Chaque exception porte son motif, à l'endroit exact

- Utiliser le mécanisme natif de l'outil quand il accepte une justification ; sinon un commentaire sur la ligne même.
- Le motif dit : quelle règle, sur quel périmètre, pourquoi concrètement, quel risque est accepté.
- Une exception temporaire dit aussi : condition de retrait et date de réexamen, au plus **90 jours**.
- Format du commentaire, à reprendre tel quel :
  ```
  exception: <règle> — <motif concret> — revoir: AAAA-MM-JJ
  ```
  `revoir:` est omis seulement pour une exception permanente justifiée.

### 2. Un contrôle refuse les exceptions sans motif

Dans le projet, à chaque commit et en CI :

- une exception sans motif, ou avec un motif vide, bloque ;
- une date de réexamen dépassée bloque ;
- le nombre d'exceptions par famille est affiché ; dans une partie en cours de nettoyage, il ne peut pas augmenter sans décision écrite.

Le contrôle distingue une vraie directive d'une simple mention dans un commentaire ou une documentation. Il est éprouvé : une exception sans motif échoue, une exception motivée passe, une mention ne déclenche rien.

Ce contrôle dépend des outils de la stack : il est écrit par le projet, selon ce format.

### 3. Qui décide

- L'agent qui ajoute une exception ne la valide pas lui-même : le juge la vérifie dans la revue.
- Une exception touchant la **sécurité, l'intégrité des données, un contrat ou la livraison**, ou un seuil abaissé, exige une validation humaine, notée dans la proposition.
- Le contrôle vérifie la **présence** d'un motif, pas sa **pertinence** : la pertinence se juge en revue.

### 4. Retirer l'exception avec sa cause

Quand la cause disparaît, l'exception est retirée dans le même changement. Préférer corriger la cause à renouveler une exception.

## Erreurs à éviter

- `# noqa`, `@ts-ignore`, `@Disabled` sans explication.
- Un motif comme « faux positif » ou « temporaire » sans détail.
- Exclure un fichier de la couverture pour atteindre le seuil.
- Imposer zéro exception partout : on obtient des contournements cachés.
