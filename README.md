# SilverBullet on Railway

A private Markdown knowledge base for people and agents. Runs **SilverBullet 3.0.1** with its web editor, HTTP API and native OAuth MCP endpoint.

The Dockerfile pins the official `3.0.1` image with Chromium headless shell by digest. Notes, accounts, OAuth state, search indexes, runtime browser profiles and Git revision history live in one persistent `/data` volume. This repository contains deployment code and generic starter pages only. It does not contain your notes or credentials.

## Deploy on Railway

1. Create a service from this repository in a new Railway project. Keep one replica and disable sleeping.
2. Attach a persistent volume at `/data` **before the first successful start**.
3. Set `SB_ADMIN_USERNAME` (default: `robin`) and a randomly generated `SB_ADMIN_PASSWORD` of at least 24 characters. Store the password in Railway Variables, not Git.
4. Generate a Railway HTTPS domain pointing to port `3000` before starting. `RAILWAY_PUBLIC_DOMAIN` supplies the OAuth public URL. For a custom domain, set `PUBLIC_URL=https://notes.example.com`.
5. Clone this repository locally, run `npm ci`, and link its directory to this project with `railway link`. Review `.railway/railway.ts`, then run `railway config plan` and `railway config apply`. This sets the Docker build, the `/.instance` health check and the required volume mount. Variables remain managed in Railway, outside source control. IaC changes need an explicit CLI apply; pushes to `main` deploy application changes automatically.
6. On a Pro workspace, enable scheduled volume backups. Railway's API currently refuses native manual snapshots and schedules on Hobby. On Hobby, export the data to separate storage instead; an initial local export is not an automatic backup schedule.

Provisioning runs offline before the HTTP listener starts. The first boot creates the administrator and a private `Notes` space. There is no public setup wizard. Later boots preserve the existing configuration, accounts and notes.

Open the domain and sign in. The dashboard is at `/.dashboard/`. Find the initial password in Railway's `SB_ADMIN_PASSWORD` variable. After changing the password in SilverBullet, use the new password: changing the bootstrap variable does not reset an existing account.

The first space includes `Accueil`, `Inbox`, `Projets`, `AGENTS` and an agent guide. These pages are copied only during provisioning; redeploying never replaces your edits or adds new starter pages to an existing space.

## Connect agents

Add this remote MCP URL to a client that supports **Streamable HTTP and OAuth**:

```text
https://YOUR_DOMAIN/.mcp
```

Sign in through the OAuth browser flow and authorize the `Notes` space. Each client gets its own revocable connection. Use a separate non-administrator account with write access to selected spaces when connecting an agent that should not access all your spaces.

The core workflow uses `help`, `search`, `read`, `write` and `edit`. Read before editing; use the returned revision to avoid overwriting another client's changes. Ask agents explicitly to consult the base and save relevant results. Connecting MCP alone does not make them do that automatically.

The native MCP implementation is marked experimental upstream. Its OAuth connections currently require write access. API tokens do **not** authenticate the MCP endpoint.

For scripts, create an API token in the account settings and use the [HTTP API](https://docs.silverbullet.md/Integrations/HTTP%20API), with `Authorization: Bearer <token>` and `X-Sync-Mode: true`:

- `GET /.fs` lists files.
- `GET /.fs/path.md` reads a file.
- `PUT /.fs/path.md` writes a file; use `If-Match` or `If-None-Match` for conditional writes.
- `POST /.search/query` searches notes.

The browser Runtime API is enabled on first boot. MCP clients with Runtime API permission can use `lua`, `screenshot` and `read` with `rendered: true`. Shell execution remains disabled. Full-text search works without a model or an external API key; semantic search is not configured.

### Enable runtime on an existing installation

Redeploying preserves the volume's configuration, including an existing `runtimeApi: false`. Sign in as an administrator, open **Dashboard → Settings → APIs**, enable **Enable runtime API**, and save. Administrators already have Runtime API access to every space. For other accounts, enable **Runtime API** in the space's access grid alongside write access.

The dashboard saves the server toggle in `/data/server.json` and explicit member permissions in `/data/spaces.json`. For automation on SilverBullet 3.0.1, its session-authenticated admin API accepts `PUT /.dashboard/api/admin/server-config` with `{"runtimeApi":true}`; omitted settings are preserved and the change applies without restarting. Use the dashboard API rather than editing these files while the server runs.

Chromium starts on the first runtime request for each user and space, stores its profile under `/data/.chrome-data`, and stops after 30 idle minutes by default. Monitor Railway memory after enabling it. Upstream launches Chromium with `--disable-dev-shm-usage`, so its shared-memory files use `/tmp` instead of the container's small `/dev/shm` mount.

Verify with MCP `help` (`notes` must show `Runtime: yes`), `lua` with `1 + 1` (result `2`), and `read` of `Accueil` with `rendered: true`.

## Run on a VPS or locally

Docker Compose binds the service to loopback. For a VPS, put your HTTPS reverse proxy in front of port 3000, forwarding all paths, and use the public HTTPS URL below.

```sh
export SB_ADMIN_USERNAME=robin
export SB_ADMIN_PASSWORD="$(openssl rand -hex 24)"
export PUBLIC_URL=http://localhost:3000
docker compose up --build -d
```

Save the initial password in your password manager before unsetting the variable. Keep the named Docker volume. Never use `docker compose down --volumes` on an instance whose data you need.

## Verification

Python 3, no third-party packages:

```sh
python3 scripts/smoke.py https://YOUR_DOMAIN --username robin
```

The script asks for the password without echoing it, or reads `SB_ADMIN_PASSWORD`. It checks the version, denial of anonymous access, two independent OAuth MCP clients, creation, cross-client reading, search, editing, stale-write rejection and disabled shell execution. It deletes its unique temporary note and revokes its temporary grants. Deleted test notes may remain in Git history.

After a deploy, also write a test note, restart the service, and verify that the note and login still work. Infrastructure-specific verification belongs outside this public repository.

## Backups and updates

Back up the **entire `/data` directory**, including hidden files and the `spaces/notes/.git` history. Git revisions help recover edits but are not an off-server backup. On a VPS, stop the service before taking a filesystem archive; copy the archive to separate storage and test a restore.

On Railway, use the authenticated CLI and the export script from the linked repository directory:

```sh
python3 scripts/backup.py ./backups/silverbullet-backup.tar.gz
```

The archive is private (mode 0600) and contains credentials; it is not encrypted. Quiesce writes for the export and protect the local folder. A live recursive copy is not a transactionally consistent snapshot; verify the exported files and test restoring them. Automating off-platform backups requires a separate destination and scheduler.

Restore into an empty volume with this same image version and preserve ownership (UID/GID 1000). The existing `users.json` prevents reprovisioning. Treat backups as private: they contain notes and authentication state.

Updates are explicit: change the image version and digest, review the upstream migration notes, back up `/data`, then redeploy. This project does not upgrade SilverBullet automatically. If changing domain, also update the primary server URL in the dashboard and reconnect OAuth clients.

## Upstream

- [SilverBullet](https://silverbullet.md/)
- [Release 3.0.1](https://github.com/silverbulletmd/silverbullet/releases/tag/3.0.1)
- [MCP documentation for 3.0.1](https://github.com/silverbulletmd/silverbullet/blob/3.0.1/docs/Integrations/MCP.md)

Deployment code in this repository is MIT licensed. SilverBullet and the container's dependencies retain their own licenses.
