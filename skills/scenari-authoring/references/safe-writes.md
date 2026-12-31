# Politique d'écriture sûre / Safe Writes Policy

## Garde-fous actifs (V1 — `2026.12-1`)

- **Lecture seule par défaut** : `create_item` et `update_item` exigent `SCENARI_ENABLE_WRITES=true`.
- **Mode XML universel (`kind: "xml"`)** : fonctionne avec **tout modèle SCENARI installé** dans l'atelier (Canoprof, Opale, Dokiel, Topaze, modèles personnalisés).
- **Builders typés Dokiel optionnels** : les raccourcis typés (`procedure`, `concept`, `guided_exercise`, `single_choice_quiz`, etc.) restent disponibles pour les ateliers Dokiel.
- **Pré-contrôles locaux** :
  - XML bien formé via `defusedxml`, sans `<!DOCTYPE` ni entités externes.
  - Présence effective du `model` dans l'atelier (`itemType.list`).
  - Cohérence entre le nom du modèle et l'élément enfant racine de `<sc:item>`.
  - Existence et validité de chaque lien `sc:refUri`.
  - Refus d'écrasement sur `create_item` (`ALREADY_EXISTS`) et exigence de `expected_sha256` sur `update_item` (`CONFLICT`).
- **Vérification post-écriture** : relecture immédiate, comparaison sémantique de l'arbre XML (`content_matches`) et rapport honnête du statut natif SCENARI (`status`: `valid`, `warning`, `invalid`, `pending`). **Aucun retry automatique** en cas de `PUT` incertain.

## Hors périmètre V1 (prévu en V2)

- Génération / publication de supports (web, PDF, SCORM, diaporamas).
- Upload / modification de ressources binaires (images, PDF, médias).
- Suppression d'items ou administration serveur.
