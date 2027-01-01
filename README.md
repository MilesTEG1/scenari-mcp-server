# scenari-mcp-server

> 🇫🇷 **Français** | 🇬🇧 [English version](README.en.md)

Serveur MCP (**Model Context Protocol**) universel multi-modèles pour les chaînes éditoriales **SCENARI** (**Canoprof**, **Opale**, **Dokiel**, **Topaze** et tout modèle installé), fonctionnant en transport local `stdio` via `uv` et la bibliothèque officielle `scenaripy-api` / `scsuitestarter-6-5`.

> **Version** : `2026.12-1` (paquet Python PEP 440 : `2026.12.1`) · **Licence** : MIT (fork de [`forensicxlab/scenari-mcp`](https://github.com/forensicxlab/scenari-mcp) — voir [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).

---

## Fonctionnalités (Périmètre V1)

- **Découverte multi-modèles** : `check_connection`, `list_workspaces` (filtrable par modèle), `list_item_types` (filtrable par préfixe `cp_`, `op_`, `dk_`, `tz_`), `list_items`, `get_workspace_tree`, `search_items` (titre / plein texte).
- **Lecture & Graphe de liens** :
  - `read_item` : lecture XML intacte, empreinte `sha256`, références `sc:refUri` et statut de validation SCENARI (`itSt`).
  - `get_link_graph` : parcours récursif des liens sortants (`nodes`, `edges`, `broken_references`, `cycles`, `truncated`).
  - `get_backlinks` : recherche des liens entrants (`ELinkAxis.LinkParents`).
- **Édition XML universelle sécurisée** (`SCENARI_ENABLE_WRITES=true`) :
  - `preview_item`, `create_item`, `update_item` avec `kind="xml"` pour tout modèle SCENARI installé (+ builders structurés Dokiel conservés en option).
  - Protection par `defusedxml` (sans DTD/XXE), vérification `expected_sha256` avant mise à jour, allowlist stricte sans suppression (`delete` bloqué) et relecture post-écriture sans réessai automatique.
- **Guide intégré** : ressource `scenari://authoring/*` et outil `get_authoring_guidance` basés sur [skills/scenari-authoring/SKILL.md](skills/scenari-authoring/SKILL.md).
- *Reporté en V2* : générations/publications et téléversement de ressources binaires.

---

## Installation rapide (`uv`)

Prérequis : Python `>=3.12` et [`uv`](https://docs.astral.sh/uv/).

```sh
git clone https://github.com/MilesTEG1/scenari-mcp-server.git
cd scenari-mcp-server
uv sync --locked
```

Exécutables exposés : `scenari-mcp-server` et son alias `scenari-mcp` (ou `uv run scenari-mcp-server`).

### Configuration

Copiez `.env.example` vers `.env` et renseignez vos accès SCENARI (HTTP autorisé uniquement sur loopback ; HTTPS requis ailleurs) :

```dotenv
SCENARI_URL=https://scenari.example.org/scenari
SCENARI_USERNAME=votre-utilisateur
SCENARI_PASSWORD=votre-mot-de-passe
SCENARI_EXEC_FRAME=script
SCENARI_ENABLE_WRITES=false
```

Tester la connexion (sans démarrer le serveur MCP) :

```sh
uv run scenari-mcp-server --env-file .env --check
```

### Exemple de configuration client MCP (`stdio`)

Voir [examples/mcp-client.json](examples/mcp-client.json) :

```json
{
  "mcpServers": {
    "scenari": {
      "command": "uv",
      "args": ["run", "--directory", "/chemin/vers/scenari-mcp-server", "scenari-mcp-server"],
      "env": {
        "SCENARI_URL": "https://scenari.example.org/scenari",
        "SCENARI_USERNAME": "votre-utilisateur",
        "SCENARI_PASSWORD": "votre-mot-de-passe",
        "SCENARI_EXEC_FRAME": "script",
        "SCENARI_ENABLE_WRITES": "false"
      }
    }
  }
}
```

---

## Tests, qualité et sécurité

```sh
uv run pytest -q
uv run ruff check src tests scripts
uv run ruff format --check src tests scripts
gitleaks detect --source=. -v
```

Voir aussi [SECURITY.md](SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md) et [docs/releasing.md](docs/releasing.md).
