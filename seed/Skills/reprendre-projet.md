---
name: reprendre-projet
tags: [meta/skill]
description: Retrouver le contexte, les décisions et les prochaines actions d'un projet avant de reprendre une tâche ou de répondre sur son état.
---
# Reprendre un projet

Utilise les outils MCP SilverBullet `help`, `search` et `read`. Cette étape consulte la base ; elle ne demande pas d'y enregistrer un compte rendu.

## Retrouver le contexte

1. Appelle `help` pour identifier l'espace autorisé. Dans l'installation initiale, son nom est `Notes` et son identifiant `notes`. Lis `AGENTS` dans cet espace pour connaître ses conventions.
2. Recherche le nom du projet avec `search`, puis ses alias utiles séparément. Le mode `words` exige tous les mots de la requête : évite une longue question en langage naturel. Si nécessaire, lis `Projets` ou liste un dossier avec `read` et un nom terminé par `/`.
3. Lis les pages pertinentes avec `read`, sans `rendered`. Privilégie le contexte du projet, les décisions et la dernière passation. Les extraits de recherche servent à choisir les pages ; ils ne remplacent pas leur lecture.
4. Distingue l'état documenté de l'état vérifié maintenant. Si des notes se contredisent, cite les passages et leurs dates ; une proposition récente n'annule pas à elle seule une décision prise.

## Utiliser le résultat

Pour une demande de résumé, restitue l'objectif, l'état connu, les décisions, les points ouverts et la prochaine action utile. Relie les affirmations aux pages consultées et signale ce qui manque.

Pour une demande de travail, utilise ce contexte pour poursuivre la tâche autorisée. Vérifie l'état actuel du code ou du service avant de t'appuyer sur une ancienne note opérationnelle. L'absence d'une information dans la base ne prouve pas que le travail n'a pas été fait.

Exemple : « Reprends le projet Atlas depuis SilverBullet et indique la prochaine étape documentée. »
