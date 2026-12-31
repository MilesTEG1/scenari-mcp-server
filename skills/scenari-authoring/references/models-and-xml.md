# Modèles SCENARI & XML natif / SCENARI Models & Native XML

## Structure commune à tous les modèles SCENARI

Tout item XML SCENARI partage une enveloppe normalisée :

- **Élément racine** : `<sc:item xmlns:sc="http://www.utc.fr/ics/scenari/v3/core" ...>`
- **Primitives SCENARI** : `xmlns:sp="http://www.utc.fr/ics/scenari/v3/primitive"`
- **Références internes** : attribut `sc:refUri="/chemin/vers/item.ext"` ou `sc:refUri="id:<identifiant>"`
- **Enfant racine unique** : un unique élément appartenant au namespace du modèle éditorial (ex. `<cp:textActivity>`, `<op:expM>`, `<dk:stepList>`).

## Familles de modèles courantes

| Chaîne éditoriale | Préfixe usuel | Namespace XML courant | Exemples de modèles |
| :--- | :--- | :--- | :--- |
| **Canoprof** | `cp_` | `canope.fr:canoprof` | `cp_textActivity`, `cp_course`, `cp_folder`, `cp_person`, `cp_skills`, `cp_notions`, `cp_quiz*` |
| **Opale** | `op_` | `utc.fr:ics/opale3` | `op_ue`, `op_ueDiv`, `op_expUc`, `op_practUc`, `op_assmntUa`, `op_webRoot` |
| **Dokiel** | `dk_` | `kelis.fr:dokiel` | `dk_concept`, `dk_stepList`, `dk_exercise`, `dk_theory`, `dk_module`, `dk_tutorial` |
| **Topaze** | `tz_` | `kelis.fr:topaze` | `tz_case`, `tz_expNode`, `tz_assmntNode` |
| **Socle SCENARI** | `sf_` / `sfile_` | `http://www.utc.fr/ics/scenari/v3/core` | Ressources binaires (`sf_image`, `sf_pdf`, etc.) |

> **Règle d'or** : `list_item_types` fournit la liste exacte des modèles installés sur l'atelier cible, mais pas la grammaire XML imbriquée complète. Lisez **toujours** un item existant du même modèle avec `read_item` pour connaître la structure XML exacte attendue par la version du modèle installée.
