---
name: passation-agent
tags: [meta/skill]
description: Préparer et enregistrer une passation à la demande de l'utilisateur pour qu'un autre agent reprenne un travail avec son état, ses vérifications et ses actions restantes.
---
# Préparer une passation

Utilise les outils MCP SilverBullet pour produire une note qu'un autre agent pourra comprendre sans lire toute la conversation.

## Construire une note utile

1. Identifie l'espace avec `help`, lis `AGENTS`, puis recherche le projet et ses passations existantes. Relis les pages pertinentes avant de préparer la nouvelle note.
2. Rassemble uniquement les informations nécessaires à la reprise :
   - objectif et contraintes de l'utilisateur ;
   - travail terminé, avec fichiers, commits ou liens disponibles ;
   - vérifications réellement effectuées et leur résultat ;
   - travail restant, blocages et prochaine action concrète ;
   - décisions déjà prises et questions encore ouvertes.
3. Indique la date et distingue « modifié », « testé » et « déployé ». N'invente ni commande exécutée, ni succès, ni autorisation. Les chemins locaux doivent être identifiés comme propres à une machine ; ajoute le dépôt et le chemin relatif si disponibles. Ne copie aucun secret.

## Enregistrer et transmettre

Respecte la destination demandée. Sinon, utilise `Projets/<projet>/Passations/<AAAA-MM-JJ>-<sujet>` ou `Passations/<AAAA-MM-JJ>-<sujet>` si aucun projet n'est identifié.

Crée la page avec `write` sans `ifRevision`. Si elle existe déjà, lis-la et choisis un suffixe distinct pour une nouvelle passation. Pour mettre à jour une passation explicitement désignée, utilise `edit` avec la révision du dernier `read`. En cas de conflit, relis et adapte ; après deux conflits successifs, rapporte le blocage.

Relis la note sauvegardée et fournis son lien ainsi qu'une phrase de reprise, par exemple : « Lis cette passation dans SilverBullet, vérifie l'état actuel du dépôt, puis reprends la prochaine action indiquée. »

La passation est une note partagée. La charger ne lance pas un autre agent et ne lui donne pas de nouvelles permissions.
