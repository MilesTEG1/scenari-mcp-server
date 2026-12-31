# Contribuer / Contributing

## 🇫🇷 Français

### Environnement de développement

Nécessite **Python 3.12+** et [`uv`](https://docs.astral.sh/uv/). Depuis la racine du dépôt :

```sh
uv sync --locked
uv run pytest -q
uv run ruff check src tests scripts
uv run ruff format --check src tests scripts
gitleaks detect --source=. -v
```

### Règles de contribution

- Les tests hors-ligne utilisent une API SCENARI factice sur loopback (`127.0.0.1`) et de vrais sous-processus MCP `stdio` : aucun serveur SCENARI réel n'est requis.
- Ne soumettez **jamais** d'identifiants, d'URL privées, de chemins personnels, ni d'archives `.scar` réelles dans une Pull Request.
- Pour toute modification touchant les écritures :
  - préservez le verrou `SCENARI_ENABLE_WRITES=false` par défaut ;
  - préservez la liste blanche HTTP, la vérification `expected_sha256`, la validation `defusedxml` et l'absence de retry automatique après un `PUT` ;
  - ne loguez jamais sur `stdout` (réservé exclusivement au protocole MCP `stdio`).
- Maintenez la cohérence des versions entre `pyproject.toml` (PEP 440, ex. `2026.12.1`), `src/scenari_mcp/__init__.py` (`__version__` et `RELEASE_VERSION`, ex. `2026.12-1`) et `plugin.json`.
- Les contributions sont soumises sous licence **MIT**.

---

## 🇬🇧 English

### Development setup

Requires **Python 3.12+** and [`uv`](https://docs.astral.sh/uv/). From the repository root:

```sh
uv sync --locked
uv run pytest -q
uv run ruff check src tests scripts
uv run ruff format --check src tests scripts
gitleaks detect --source=. -v
```

### Guidelines

- Offline tests run against a local loopback SCENARI fixture and real stdio MCP subprocesses; no live server or credentials are needed.
- Never submit credentials, private URLs, personal local paths, or real `.scar` workspace exports in a PR or issue.
- Preserve read-only-by-default writes, the strict HTTP allowlist, `expected_sha256` preflight checks, `defusedxml` parsing, and no automatic retry on uncertain `PUT`s. Never write logs to `stdout`.
- Keep versions synchronized across `pyproject.toml`, `src/scenari_mcp/__init__.py`, and `plugin.json`.
- Contributions are submitted under the project's **MIT** license.
