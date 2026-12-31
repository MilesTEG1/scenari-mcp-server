---
name: scenari-authoring
description: Guide universel d'exploration, analyse de graphe de liens et édition XML sûre pour SCENARI (Canoprof, Opale, Dokiel, Topaze et tout modèle SCENARI installé).
---

# Guide d'édition universelle SCENARI / Universal SCENARI Authoring Guide

## 1. Workflow recommandé / Recommended Workflow

1. **Vérifier la connexion (`check_connection`)** : inspecter la version du serveur SCENARI, le mode d'écriture (`read_only` / `writes_enabled`) et les ateliers accessibles.
2. **Découvrir les ateliers et modèles (`list_workspaces`, `list_item_types`)** : utiliser **toujours** le code exact de l'atelier (`code`) et les identifiants réels de modèles (`model`, ex. `cp_textActivity`, `op_expM`, `dk_stepList`). Ne jamais inventer un ID de modèle ou un namespace XML.
3. **Explorer l'arborescence et chercher (`list_items`, `get_workspace_tree`, `search_items`)** : repérer les items existants pour réutiliser les ressources et s'inspirer de la structure XML réelle de l'atelier cible.
4. **Lire avant de modifier (`read_item`)** : récupérer le XML intact, les liens sortants (`references`), le statut de validation (`status`) et le digest `sha256`.
5. **Cartographier les dépendances (`get_link_graph`, `get_backlinks`)** : avant toute refonte, vérifier quels items dépendent de la ressource ciblée (liens sortants et liens entrants).
6. **Prévisualiser puis écrire (`preview_item`, `create_item`, `update_item`)** :
   - Prévisualiser systématiquement avec `preview_item`.
   - Créer les dépendances **avant** les items qui les référencent.
   - Inspecter `write_applied`, `verified`, `content_matches` et `status` après chaque écriture.

## 2. Guides de référence / Reference Guides

- [Modèles SCENARI & XML natif](references/models-and-xml.md)
- [Graphe de liens & dépendances](references/link-graph.md)
- [Politique d'écriture sûre & périmètre V1/V2](references/safe-writes.md)
