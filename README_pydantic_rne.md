# Pydantic dans le pipeline RNE

## C'est quoi Pydantic ?

Pydantic est une librairie Python qui permet de **valider et structurer des données** en définissant des classes typées — si une donnée est absente ou mal formatée, Pydantic la met à `None` ou lève une erreur explicite.

---

## Rôle dans ce pipeline

### Modèles RNE — lire la source

Les modèles RNE (`RNECompany`, `Formality`, `Content`, `PersonnePhysique`, etc.) sont un **miroir de la structure JSON** fourni par l'INPI.

Chaque classe décrit un niveau du JSON :

```
RNECompany
└── formality (Formality)
    └── content (Content)
        └── personnePhysique (PersonnePhysique)
            ├── identite (Identite)
            │   └── entreprise (Entreprise)
            ├── etablissementPrincipal (EtablissementPrincipal)
            └── autresEtablissements (list[EtablissementPrincipal])
```

Quand on fait `RNECompany.model_validate(record)`, Pydantic :
- parcourt le JSON brut
- mappe chaque clé vers le bon attribut de la bonne classe
- met `None` si un champ est absent (ce qui arrive souvent dans les données RNE)
- convertit les types automatiquement (`"2024-01-01"` → `date`)

Sans Pydantic, il faudrait naviguer dans des dictionnaires bruts avec des `record.get("formality", {}).get("content", {})...` à chaque accès, avec un risque de `KeyError` permanent.

---

### Modèles UL — structurer la destination

Les modèles UL (`UniteLegale`, `Immatriculation`, `Etablissement`, `DirigeantsPP`, etc.) représentent un **objet métier intermédiaire** — une entreprise complète avec toutes ses données regroupées.

```
UniteLegale
├── siren, denomination, nom...   → table _unite_legale
├── immatriculation               → table _immatriculation
├── dirigeants[]                  → tables _dirigeant_pp / _dirigeant_pm
└── etablissements[]              → tables _etablissement + _activite
```

Cet objet est plus riche que les tables OVH — c'est volontaire. Il permet de manipuler une entreprise comme un tout cohérent dans le code, avant de l'éclater en lignes pour chaque table dans la section `rows.append(...)`.

---

## Résumé du flux

```
JSON brut (INPI)
    ↓  model_validate()
Modèles RNE        ← données source structurées et validées
    ↓  map_rne_company_to_ul()
Modèles UL         ← objet métier intermédiaire
    ↓  rows.append()
DataFrames pandas  ← une ligne par enregistrement par table
    ↓  bulk_insert()
Tables OVH         ← destination finale
```
