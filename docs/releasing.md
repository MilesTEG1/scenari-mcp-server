# Publier une version / Preparing a Release

## 🇫🇷 Nomenclature CalVer (`AAAA.MM-X`)

`scenari-mcp-server` utilise un versionnage calendaire **CalVer** :

- **Format de release & tag Git** : `AAAA.MM-X` (ex. `2026.12-1`, puis `2026.12-2` pour un correctif dans le même mois, `2027.01-1` le mois suivant).
- **Correspondance PEP 440 (`pyproject.toml`)** : `AAAA.MM.X` (ex. `2026.12.1` pour `2026.12-1`), afin de respecter la spécification Python PEP 440 exigée par `uv`/`hatchling`.
- Les fichiers à garder synchronisés lors d'une montée de version :
  - `pyproject.toml` → `version = "AAAA.MM.X"`
  - `src/scenari_mcp/__init__.py` → `__version__ = "AAAA.MM.X"` et `RELEASE_VERSION = "AAAA.MM-X"`
  - `plugin.json` → `"version": "AAAA.MM-X"`
  - `uv.lock` → rafraîchi via `uv lock`

### Checklist de vérification avant release

```sh
uv sync --locked
uv run pytest -q
uv run ruff check src tests scripts
uv run ruff format --check src tests scripts
gitleaks detect --source=. -v
uv run python scripts/build_public_release.py
uv run python scripts/build_plugin.py
uv build
```

Les artefacts générés dans `dist/` :
- `dist/scenari-mcp-server-<RELEASE_VERSION>-source.zip` : archive source publique propre.
- `dist/scenari-mcp-server-<RELEASE_VERSION>.zip` : archive plugin MCP + guide d'édition.
- `dist/scenari_mcp_server-<PEP440_VERSION>-py3-none-any.whl` et `.tar.gz` : paquets Python standard.

---

## 🇬🇧 CalVer Release Scheme (`YYYY.MM-X`)

- **Release / Git tag format**: `YYYY.MM-X` (e.g. `2026.12-1`, `2026.12-2`, …).
- **PEP 440 package version (`pyproject.toml`)**: `YYYY.MM.X` (e.g. `2026.12.1`).
- Keep `pyproject.toml`, `src/scenari_mcp/__init__.py`, `plugin.json`, and `uv.lock` synchronized before tagging.
- Run tests, Ruff, Gitleaks, and the release builders above before publishing a GitHub Release.
