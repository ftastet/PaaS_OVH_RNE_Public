# Mapping RNE → Tables OVH

> Les champs proviennent de l'un des trois blocs selon le type d'entreprise :
> - `formality.content.personnePhysique.*`
> - `formality.content.personneMorale.*`
> - `formality.content.exploitation.*`
>
> Dans la suite du document, ce préfixe est abrégé **`[bloc]`**.
> Un seul de ces blocs est renseigné par enregistrement.

---

## Table `_unite_legale`

| Champ OVH | Source JSON | Condition / Remarque |
|---|---|---|
| `siren` | `formality.siren` | |
| `denomination` | `[bloc].identite.entreprise.denomination` | |
| `nom` | `[bloc].identite.entrepreneur.descriptionPersonne.nom` | Uniquement si `personnePhysique` |
| `nom_usage` | `[bloc].identite.entrepreneur.descriptionPersonne.nomUsage` | Uniquement si `personnePhysique` |
| `prenom` | `[bloc].identite.entrepreneur.descriptionPersonne.prenoms` | Uniquement si `personnePhysique`, liste jointe par espace |
| `nom_commercial` | `[bloc].identite.entreprise.nomCommercial` | |
| `activite_principale` | `[bloc].identite.entreprise.codeApe` | |
| `nature_juridique` | `formality.formeJuridique` | Sinon `formality.content.natureCreation.formeJuridique` |
| `etat_administratif` | Calculé | `"C"` si `formality.content.natureCessationEntreprise.dateRadiation` est renseigné, sinon `"A"` |
| `nature_entreprise` | `formality.content.formeExerciceActivitePrincipale` | |
| `statut_diffusion` | `formality.diffusionINSEE` | |
| `tranche_effectif_salarie` | `[bloc].identite.entreprise.effectifSalarie` | |
| `date_creation` | `formality.createdAt` | Sinon `formality.content.natureCreation.dateCreation` |
| `date_mise_a_jour_rne` | `updatedAt` | Racine du document RNE |

---

## Table `_immatriculation`

| Champ OVH | Source JSON | Condition / Remarque |
|---|---|---|
| `siren` | `formality.siren` | |
| `date_immatriculation` | `formality.content.natureCreation.dateCreation` | Sinon `[bloc].identite.entreprise.dateImmat` |
| `date_radiation` | `[bloc].detailCessationEntreprise.dateRadiation` | |
| `indicateur_associe_unique` | `[bloc].identite.entreprise.indicateurAssocieUnique` | |
| `capital_social` | `[bloc].identite.description.montantCapital` | |
| `date_cloture_exercice` | `[bloc].identite.description.dateClotureExerciceSocial` | |
| `nature_entreprise` | Non mappé dans immatriculation | Champ présent dans la table mais non alimenté |
| `date_debut_activite` | `[bloc].identite.entreprise.dateDebutActiv` | |
| `capital_variable` | `[bloc].identite.description.capitalVariable` | |
| `devise_capital` | `[bloc].identite.description.deviseCapital` | |
| `duree_personne_morale` | `[bloc].identite.description.duree` | |
| `date_fin_existence` | `[bloc].identite.description.dateFinExistence` | |
| `date_mise_a_jour_rne` | `updatedAt` | Racine du document RNE |

---

## Table `_dirigeant_pp`

| Champ OVH | Source JSON | Condition / Remarque |
|---|---|---|
| `siren` | `formality.siren` | |
| `nom` | `[bloc].composition.pouvoirs[i].individu.descriptionPersonne.nom` | Si `typeDePersonne = "INDIVIDU"` |
| `nom_usage` | `[bloc].composition.pouvoirs[i].individu.descriptionPersonne.nomUsage` | Si `typeDePersonne = "INDIVIDU"` |
| `prenoms` | `[bloc].composition.pouvoirs[i].individu.descriptionPersonne.prenoms` | Liste jointe par espace |
| `genre` | `[bloc].composition.pouvoirs[i].individu.descriptionPersonne.genre` | |
| `date_de_naissance` | `[bloc].composition.pouvoirs[i].individu.descriptionPersonne.dateDeNaissance` | |
| `role` | `[bloc].composition.pouvoirs[i].roleEntreprise` | |
| `nationalite` | `[bloc].composition.pouvoirs[i].individu.descriptionPersonne.nationalite` | |
| `situation_matrimoniale` | `[bloc].composition.pouvoirs[i].individu.descriptionPersonne.situationMatrimoniale` | |
| `date_mise_a_jour_rne` | `updatedAt` | Racine du document RNE |

> **Cas `personnePhysique`** : le dirigeant vient de `[bloc].identite.entrepreneur.descriptionPersonne` (pas de `composition`)

---

## Table `_dirigeant_pm`

| Champ OVH | Source JSON | Condition / Remarque |
|---|---|---|
| `siren` | `formality.siren` | |
| `siren_dirigeant` | `[bloc].composition.pouvoirs[i].entreprise.siren` | Si `typeDePersonne = "ENTREPRISE"`, espaces supprimés |
| `denomination` | `[bloc].composition.pouvoirs[i].entreprise.denomination` | |
| `role` | `[bloc].composition.pouvoirs[i].entreprise.roleEntreprise` | |
| `pays` | `[bloc].composition.pouvoirs[i].entreprise.pays` | |
| `forme_juridique` | `[bloc].composition.pouvoirs[i].entreprise.formeJuridique` | |
| `date_mise_a_jour_rne` | `updatedAt` | Racine du document RNE |

---

## Table `_etablissement`

> Fusion de `etablissementPrincipal` (siège) et `autresEtablissements`.
> Un enregistrement par établissement, le champ `est_siege` permet de les distinguer.

| Champ OVH | Source JSON | Condition / Remarque |
|---|---|---|
| `siren` | `formality.siren` | |
| `siret` | `[bloc].etablissementPrincipal.descriptionEtablissement.siret` ou `[bloc].autresEtablissements[i].descriptionEtablissement.siret` | |
| `enseigne` | `[bloc].etablissementPrincipal.descriptionEtablissement.enseigne` ou `[bloc].autresEtablissements[i].descriptionEtablissement.enseigne` | |
| `nom_commercial` | `[bloc].etablissementPrincipal.descriptionEtablissement.nomCommercial` ou `[bloc].autresEtablissements[i].descriptionEtablissement.nomCommercial` | |
| `est_siege` | `[bloc].etablissementPrincipal.descriptionEtablissement.indicateurEtablissementPrincipal` | Sinon `true` pour le siège, `false` pour les autres |
| `role_pour_entreprise` | `[bloc].etablissementPrincipal.descriptionEtablissement.rolePourEntreprise` ou `[bloc].autresEtablissements[i].descriptionEtablissement.rolePourEntreprise` | |
| `date_fermeture` | `[bloc].etablissementPrincipal.descriptionEtablissement.dateEffetFermeture` ou `[bloc].autresEtablissements[i].descriptionEtablissement.dateEffetFermeture` | Absent du JSON si non fermé |
| `etat_administratif` | Calculé | `"C"` si `date_fermeture` renseigné, sinon `"A"` |
| `activite_principale` | `[bloc].etablissementPrincipal.activites[0].formeExercice` ou `[bloc].autresEtablissements[i].activites[0].formeExercice` | Premier `formeExercice` trouvé |
| `pays` | `[bloc].etablissementPrincipal.adresse.pays` ou `[bloc].autresEtablissements[i].adresse.pays` | |
| `code_pays` | `[bloc].etablissementPrincipal.adresse.codePays` ou `[bloc].autresEtablissements[i].adresse.codePays` | |
| `commune_libelle` | `[bloc].etablissementPrincipal.adresse.commune` ou `[bloc].autresEtablissements[i].adresse.commune` | |
| `code_postal` | `[bloc].etablissementPrincipal.adresse.codePostal` ou `[bloc].autresEtablissements[i].adresse.codePostal` | |
| `code_commune` | `[bloc].etablissementPrincipal.adresse.codeInseeCommune` ou `[bloc].autresEtablissements[i].adresse.codeInseeCommune` | |
| `libelle_voie` | `[bloc].etablissementPrincipal.adresse.voie` ou `[bloc].autresEtablissements[i].adresse.voie` | |
| `numero_voie` | `[bloc].etablissementPrincipal.adresse.numVoie` ou `[bloc].autresEtablissements[i].adresse.numVoie` | |
| `type_voie` | `[bloc].etablissementPrincipal.adresse.typeVoie` ou `[bloc].autresEtablissements[i].adresse.typeVoie` | |
| `indice_repetition` | `[bloc].etablissementPrincipal.adresse.indiceRepetition` ou `[bloc].autresEtablissements[i].adresse.indiceRepetition` | |
| `complement_adresse` | `[bloc].etablissementPrincipal.adresse.complementLocalisation` ou `[bloc].autresEtablissements[i].adresse.complementLocalisation` | |
| `distribution_speciale` | `[bloc].etablissementPrincipal.adresse.distributionSpeciale` ou `[bloc].autresEtablissements[i].adresse.distributionSpeciale` | |
| `date_mise_a_jour_rne` | `updatedAt` | Racine du document RNE |

---

## Table `_activite`

> Un enregistrement par activité, rattaché à un établissement via `siret`.
> Alimentée par les activités du siège ET des autres établissements.

| Champ OVH | Source JSON | Condition / Remarque |
|---|---|---|
| `siren` | `formality.siren` | |
| `siret` | Siret de l'établissement parent | |
| `code_category` | `[bloc].etablissementPrincipal.activites[i].categoryCode` | |
| `indicateur_principal` | `[bloc].etablissementPrincipal.activites[i].indicateurPrincipal` | |
| `indicateur_prolongement` | `[bloc].etablissementPrincipal.activites[i].indicateurProlongement` | |
| `date_debut` | `[bloc].etablissementPrincipal.activites[i].dateDebut` | |
| `forme_exercice` | `[bloc].etablissementPrincipal.activites[i].formeExercice` | |
| `categorisation_activite1` | `[bloc].etablissementPrincipal.activites[i].categorisationActivite1` | |
| `categorisation_activite2` | `[bloc].etablissementPrincipal.activites[i].categorisationActivite2` | |
| `categorisation_activite3` | `[bloc].etablissementPrincipal.activites[i].categorisationActivite3` | |
| `indicateur_activitee_ape` | `[bloc].etablissementPrincipal.activites[i].indicateurActiviteeApe` | |
| `code_ape` | `[bloc].etablissementPrincipal.activites[i].codeApe` | |
| `activite_rattachee_eirl` | `[bloc].etablissementPrincipal.activites[i].activiteRattacheeEirl` | |
| `date_mise_a_jour_rne` | `updatedAt` | Racine du document RNE |
