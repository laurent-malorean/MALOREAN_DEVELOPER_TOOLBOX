---
type: bonne_pratique
sujet: robustesse
date: 2026-12-04
origine: audits d'invariants, de cycle de vie des données et d'angles morts des tests de projets développés par agents (2026)
voir_aussi:
  - architecture.md
  - ../security/code-security.md
  - ../testing/test-quality.md
  - ../operations/observability.md
---

# Robustesse : erreurs, concurrence, données réelles

## L'idée

Un agent code d'abord le cas nominal. Les défauts qui coûtent cher viennent du reste : une réponse qui arrive en retard, un fichier ancien, une panne au milieu d'une opération, une erreur transformée en « zéro ». Ces règles disent ce qu'il faut **prévoir dans la spécification** et **prouver par un test** pour chaque action qui modifie des données.

## Les règles

### 1. Distinguer les situations, ne jamais masquer une panne

- Ces situations sont **distinctes**, dans le code comme à l'écran : absence normale, donnée périmée, entrée invalide, opération annulée, refus de droits, erreur technique, données corrompues.
- Résultats distincts aussi : succès, succès dégradé (dit comme tel), échec.
- Interdit : transformer une erreur de lecture en valeur par défaut, en liste vide, en zéro ou en succès sans décision écrite.
- Interdit : une exception capturée et ignorée, un résultat d'appel non lu, une attente sans durée maximale.
- Un repli est permis s'il est décidé, signalé, et que l'état « dégradé » est visible.
- Les durées se mesurent avec une horloge monotone ; on conserve séparément la date du dernier succès et celle du dernier essai.

### 2. Chaque modification a un contrat d'erreur

Pour chaque action qui modifie des données, la spécification dit :

- le résultat attendu et l'état enregistré après succès ;
- l'état après échec à chaque étape (rien n'a changé, ou état intermédiaire explicite et récupérable) ;
- si l'action peut être rejouée sans double effet ;
- ce que voit l'utilisateur.

Une action est appliquée **une seule fois**, ou laisse un état **récupérable et signalé**. Transaction quand elle existe ; sinon journal d'intention, compensation ou réconciliation. Un renommage de fichier ne rend pas atomique une opération sur plusieurs fichiers.

**Tests** : injecter une panne entre chaque effet (écriture, renommage, index, notification), disque plein, droits refusés, arrêt du processus. Vérifier les données après, pas seulement le message d'erreur.

### 3. Le temps et l'ordre font partie du comportement

- Pour chaque action, choisir et écrire la politique en cas d'appels simultanés : file d'attente, version attendue (refus si la donnée a changé), annulation, dédoublonnage, ou dernière intention gagnante.
- Une commande acceptée a toujours un résultat ou un refus explicite : jamais de perte silencieuse.
- Une recherche n'affiche que la réponse la plus récente ; une réponse périmée ne réécrit jamais un état plus récent.
- Après un changement de contexte (autre objet sélectionné, écran fermé), une réponse tardive ne modifie rien.

**Tests** : horloge et ordonnancement contrôlés, réponses inversées, doublons, fermeture et redémarrage. Interdits : les pauses (`sleep`) et l'allongement des délais pour faire passer un test.

### 4. Les données réelles sont imparfaites

- Écrire la politique de lecture : stricte (refus clair) ou tolérante, selon l'impact.
- Un objet illisible est isolé ; il ne bloque pas tout l'ensemble, et il n'est jamais réécrit de façon destructrice.
- Les champs inconnus sont conservés lors d'une modification sans rapport.
- Chaque changement de format a sa migration et ses tests de compatibilité.
- **Tests** : valeurs limites numériques, texte vide, Unicode, dates, chemins avec espaces, versions anciennes et futures simulées ; lecture → écriture → relecture identique. Pour chaque lecteur de format externe, tests générés (par propriétés) ou fuzzing ; tout contre-exemple trouvé rejoint un corpus permanent.

### 5. Le cycle de vie des objets est écrit

Pour chaque concept de l'ontologie qui se crée et se supprime, préciser :

- son identité stable et ses règles d'unicité ;
- pour créer, modifier, déplacer, renommer, supprimer, restaurer, dupliquer : ce qui suit l'objet, ce qui reste, les références nettoyées ;
- pour chaque relation : refus, suppression en cascade, conservation d'une référence historique ou réparation. Jamais de cascade par défaut.
- Un objet existant n'est jamais repris simplement parce que son nom correspond.

**Tests** : objets liés, deux objets de même nom dans des parents différents, suppression externe, restauration, échec à mi-opération. Résultat attendu : aucun orphelin, aucun objet tiers effacé.

### 6. Les réglages ont une seule source

- Chaque valeur par défaut est définie **à un seul endroit**.
- Distinguer un choix explicite de l'utilisateur d'un défaut : une migration ne change jamais un choix explicite.
- **Tests** : profil neuf, profil ancien, profil partiellement rempli, réglage choisi explicitement.

## Où ça s'écrit

- Les politiques (modifications simultanées, lecture, valeurs par défaut, cycle de vie, identité) : dans l'ontologie, sections « Relations », « Identité » et « Comportements par concept » (voir `../driven-development/ontology-driven-development.md`).
- Les comportements d'erreur visibles : dans la spécification, en critères d'acceptation « Si …, alors … ».
- Le QA ajoute ces critères en préparation ; le juge vérifie qu'ils sont testés.

## Erreurs à éviter

- Un test de succès qui passe parce que l'opération ne fait plus rien.
- Vérifier le message d'erreur sans vérifier l'état des données.
- Un `catch` vide « pour que ça ne plante pas ».
- Ajouter un délai pour stabiliser un test.
