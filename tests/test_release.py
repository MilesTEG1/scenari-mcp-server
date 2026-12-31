"""Public release packaging and source hygiene contracts."""

import re
import runpy
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_public_release_is_self_contained_and_excludes_private_assets(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    build = runpy.run_path(str(ROOT / "scripts/build_public_release.py"))["build_release"]
    path = build(ROOT, tmp_path / "source.zip")
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        assert {
            "LICENSE",
            "THIRD_PARTY_NOTICES.md",
            "CONTRIBUTING.md",
            "SECURITY.md",
            "docs/releasing.md",
            ".gitleaks.toml",
            ".github/workflows/ci.yml",
            "tests/test_release.py",
            "scripts/build_plugin.py",
            "scripts/build_public_release.py",
            "skills/scenari-authoring/SKILL.md",
        } <= names
        assert not any(
            name.startswith(("themes/", "docs/theme-redesign/", "dist/", ".venv/", "deploy/"))
            or "receipt" in name
            or Path(name).name in {".env", ".env.local"}
            for name in names
        )
        for name in names:
            assert not re.search(rb"/Users/[\w.-]+/(?:work|Desktop)/", archive.read(name))
        archive.extractall(tmp_path / "clean")
    # Public packaging must work again from only the exported source files.
    clean = tmp_path / "clean"
    assert build(clean, tmp_path / "rebuilt.zip").read_bytes() == path.read_bytes()
