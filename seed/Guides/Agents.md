# Utiliser SilverBullet avec ses agents

Le MCP permet aux agents de rechercher, lire et modifier les notes des espaces que tu leur autorises.

## Connecter un client

Remplace `https://VOTRE_DOMAINE` par l'adresse HTTPS de ton instance.

### Codex CLI

```sh
codex mcp add silverbullet --url https://VOTRE_DOMAINE/.mcp
codex mcp login silverbullet
```

Si `add` a déjà terminé la connexion OAuth, la deuxième commande n'est pas nécessaire. Autorise l'espace `Notes` lors de la connexion.

### Claude Code

```sh
claude mcp add --transport http --scope user silverbullet https://VOTRE_DOMAINE/.mcp
```

Dans Claude Code, utilise `/mcp`, choisis `silverbullet`, puis connecte-toi et autorise `Notes`.

Les autres clients doivent gérer Streamable HTTP et OAuth. Une clé API SilverBullet ne remplace pas cette connexion.

## Demander du travail à un agent

> Utilise le MCP silverbullet pour rechercher les notes sur mon projet. Lis les pages pertinentes et résume les décisions en citant tes sources.

> Enregistre cette décision dans la note du projet sur SilverBullet et donne-moi son lien.

L'agent dispose de `help`, `search`, `read`, `write` et `edit`. Pour modifier une page existante, il doit d'abord la lire et utiliser sa révision pour éviter d'écraser une modification récente.

Pour retirer une connexion, ouvre ton profil SilverBullet, puis Connected apps, et révoque le client concerné.
