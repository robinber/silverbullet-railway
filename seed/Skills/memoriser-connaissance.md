---
name: memoriser-connaissance
tags: [meta/skill]
description: Enregistrer une information durable ou une décision dans SilverBullet quand l'utilisateur demande de la conserver, en complétant les notes existantes sans doublon.
---
# Mémoriser une connaissance

Utilise ce skill lorsqu'une demande inclut l'enregistrement dans la base. Il ne transforme pas toute conversation en note.

## Choisir la destination

1. Identifie l'espace avec `help` et lis `AGENTS`. Recherche le sujet avec `search`, puis lis les pages qui pourraient déjà le traiter.
2. Respecte la destination demandée. Sinon, complète une note existante si elle traite du même sujet. Pour une nouvelle connaissance, choisis un nom descriptif dans `Connaissances/` ou dans le dossier du projet. Une idée encore à classer peut être ajoutée à `Inbox`.
3. Garde l'information utile, sa date, sa source et son statut : fait observé, décision explicite ou hypothèse. Une suggestion de l'agent n'est pas une décision de l'utilisateur. N'enregistre ni clé API, ni mot de passe, ni jeton ; une référence à un chemin OpenBao peut suffire.

## Écrire sans écraser

- Pour créer une page, appelle `write` avec `space`, `page` et `content`, sans `ifRevision`. Une collision doit conduire à relire la page, pas à la remplacer aveuglément.
- Pour modifier une page, utilise le `revision` renvoyé par un `read` normal comme `ifRevision` dans `edit`. Chaque paire `oldText` / `newText` doit cibler un passage unique et préserver le reste de la page.
- Si une autre écriture a changé la révision, relis la page et adapte la modification. Après deux conflits successifs, explique que la sauvegarde reste à faire au lieu de forcer l'écriture.
- Relis la page enregistrée, puis donne son lien et résume ce qui a été ajouté. Ne déclare pas une sauvegarde réussie à partir du seul texte préparé.

Exemple : « Mémorise dans SilverBullet que nous avons choisi PostgreSQL pour Atlas, avec la justification discutée. »
