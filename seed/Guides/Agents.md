# Utiliser les skills avec ses agents

Les skills de [[Skills]] sont des pages de cet espace. Ils se récupèrent par le MCP natif de SilverBullet 3.0.1, avec les mêmes permissions que les autres notes.

## Connecter un client

L'URL du MCP est l'adresse HTTPS de cette instance suivie de `/.mcp`. Remplace `https://VOTRE_DOMAINE` dans les commandes suivantes par l'adresse de ton instance, sans chemin de page.

### Codex CLI

```sh
codex mcp add silverbullet --url https://VOTRE_DOMAINE/.mcp
codex mcp login silverbullet
```

Si `add` a déjà lancé et terminé la connexion OAuth, la deuxième commande n'est pas nécessaire. Dans la page de connexion, authentifie-toi et autorise l'espace `Notes`. Vérifie les outils disponibles dans ta session d'agent ; ouvre une nouvelle session si elle ne voit pas encore ce serveur.

### Claude Code

```sh
claude mcp add --transport http --scope user silverbullet https://VOTRE_DOMAINE/.mcp
```

Dans Claude Code, utilise `/mcp`, choisis `silverbullet`, puis connecte-toi et autorise `Notes`. `--scope user` rend la configuration disponible dans tes différents projets locaux.

### Autres clients

Ajoute un serveur MCP distant HTTP à la même URL. Le client doit gérer Streamable HTTP et OAuth. Chaque client se connecte séparément ; une clé API SilverBullet ne remplace pas ce parcours OAuth.

## Premier essai

Donne cette demande à ton agent :

> Utilise le MCP silverbullet. Appelle help pour l'espace Notes, lis Skills/reprendre-projet, puis applique ce skill au projet Atlas. Cite les pages consultées et indique ce qui manque. N'enregistre rien pour cet essai.

Remplace Atlas par le nom d'un projet présent dans tes notes. Sans note sur ce projet, l'agent doit signaler le manque de contexte.

Les appels sous-jacents sont des appels d'outils MCP, pas des commandes à taper dans un terminal :

```json
{"name":"help","arguments":{"space":"notes"}}
```

Puis, dans un autre appel :

```json
{"name":"read","arguments":{"space":"notes","page":"Skills/reprendre-projet"}}
```

L'agent applique ensuite les instructions lues avec `search`, `read` et, si la tâche demande d'enregistrer quelque chose, `write` ou `edit`. Le client peut préfixer les noms des outils par le nom du serveur.

## Deux autres demandes prêtes à utiliser

> Lis Skills/memoriser-connaissance via le MCP silverbullet et utilise-le pour enregistrer notre décision sur Atlas avec sa justification. Donne-moi le lien vers la note sauvegardée.

> Lis Skills/passation-agent via le MCP silverbullet et prépare une passation du travail que nous venons de faire sur Atlas. Sépare ce qui est terminé, vérifié et restant, puis donne-moi le lien pour le prochain agent.

Dans un autre client connecté :

> Lis la passation <nom de la page> dans SilverBullet, vérifie l'état actuel, puis reprends la prochaine action.

## Utilisation régulière

Pour qu'un agent y pense sans demande répétée, tu peux ajouter cette convention aux instructions du projet qu'il utilise (`AGENTS.md`, `CLAUDE.md` ou équivalent) :

> Pour les tâches qui dépendent de notre base de connaissances, consulte le MCP silverbullet : appelle help, lis AGENTS et charge le skill pertinent avant de l'appliquer. Enregistre des notes quand la demande le prévoit. Cite les pages utilisées et relis toute page après l'avoir modifiée.

Le simple fait de stocker `AGENTS` dans SilverBullet ne fait pas charger cette page automatiquement par tous les clients. La connexion et le prompt ci-dessus rendent l'usage explicite.

## Ajouter ou modifier un skill

Crée une page `Skills/<nom>` avec ce début, puis écris les instructions adaptées à la tâche :

```yaml
---
name: mon-skill
tags: [meta/skill]
description: Décrit la tâche précise et le moment où utiliser ce skill.
---
```

Donne-lui un objectif clair, les sources à consulter, le résultat attendu et les règles utiles pour modifier les notes. Pour vérifier sa découverte, demande `help` puis `read` sur son nom de page. Pour mettre à jour un skill, modifie sa page et demande aux agents concernés de la relire.

Les skills sont des instructions chargées à la demande. Aucun script n'est exécuté lors de leur lecture. Cette installation garde le shell et le Runtime API désactivés ; les trois skills utilisent uniquement les outils de notes.

Ne place aucun mot de passe ou jeton dans une page de skill. Pour retirer une connexion, ouvre ton profil SilverBullet, puis Connected apps, et révoque le client concerné.

Source : [documentation MCP SilverBullet](https://docs.silverbullet.md/Integrations/MCP).
