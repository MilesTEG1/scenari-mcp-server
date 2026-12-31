# Graphe de liens & dépendances / Link Graph & Dependencies

## Liens sortants (`get_link_graph`)

Un item SCENARI référence d'autres items XML ou ressources binaires via l'attribut `sc:refUri`.
`get_link_graph(workspace, reference, max_depth=3, max_nodes=100)` parcourt récursivement ces références :

- **Nœuds (`nodes`)** : chemin normalisé, identifiant `srcId`, modèle `itModel`, statut de validation (`valid`, `warning`, `invalid`, `pending`, `missing`), type (`xml`, `binary`, `folder`, `missing`).
- **Arêtes (`edges`)** : paires `source → target` (avec la valeur brute `raw_ref` si différente du chemin résolu).
- **Diagnostics** :
  - `broken_references` : cibles inexistantes ou pointant vers un simple dossier sans modèle.
  - `cycles` : boucles de références détectées durant le parcours.
  - `truncated` : indique si `max_nodes` ou `max_depth` a borné l'exploration.

## Liens entrants / Références inverses (`get_backlinks`)

Avant de restructurer un item réutilisable (définition, notion, compétence, grain pédagogique, activité), appelez `get_backlinks(workspace, reference)` pour identifier tous les items qui le référencent dans l'atelier.
