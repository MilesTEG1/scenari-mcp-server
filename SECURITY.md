# Politique de sécurité / Security Policy

## 🇫🇷 Français

### Signaler une vulnérabilité

Pour signaler une vulnérabilité de sécurité, utilisez le
[signalement privé de vulnérabilité GitHub](https://github.com/MilesTEG1/scenari-mcp-server/security/advisories/new)
lorsqu'il est activé, ou contactez le mainteneur via le
[dépôt GitHub](https://github.com/MilesTEG1/scenari-mcp-server).

Ne publiez **jamais** dans une issue publique :
- d'identifiants, mots de passe ou jetons ;
- d'URL d'instances SCENARI privées ou internes ;
- d'exports d'ateliers (`.scar`) ou de contenus pédagogiques réels ;
- de détails d'exploitation avant correction.

Indiquez la version du serveur MCP (`scenari-mcp-server --version`), la version de
Python, la version du serveur SCENARI, l'outil MCP concerné et un cas de
reproduction minimal basé sur des données synthétiques.

### Modèle de sécurité

- Le serveur MCP s'exécute localement via `stdio` avec le compte SCENARI fourni
  par l'opérateur.
- Le mode **lecture seule** est actif par défaut (`SCENARI_ENABLE_WRITES=false`).
- La session HTTP applique une liste blanche stricte des services et actions
  SCENARI autorisés (aucune suppression, aucune administration serveur).
- Utilisez un compte SCENARI dédié disposant des permissions minimales
  nécessaires sur les ateliers cibles et privilégiez HTTPS.

---

## 🇬🇧 English

### Reporting a vulnerability

To report a security vulnerability, use
[GitHub private vulnerability reporting](https://github.com/MilesTEG1/scenari-mcp-server/security/advisories/new)
when enabled, or contact the maintainer privately through the
[repository](https://github.com/MilesTEG1/scenari-mcp-server).

Never post credentials, private instance URLs, real workspace exports (`.scar`),
or exploit details in a public issue. Include the MCP version, Python version,
SCENARI server version, affected tool, and a minimal reproduction using synthetic
data.

### Security model

- The MCP server runs locally over `stdio` using the SCENARI account supplied by
  the operator.
- **Read-only mode is enabled by default** (`SCENARI_ENABLE_WRITES=false`).
- The HTTP transport enforces a strict allowlist of SCENARI services and actions
  (no delete or server administration endpoints).
- Use a dedicated SCENARI account with least-privilege workspace permissions and
  HTTPS for non-loopback instances.
