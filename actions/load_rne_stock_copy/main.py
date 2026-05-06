from forepaas.dwh import connect, bulk_insert
from pydantic import BaseModel
from datetime import date, datetime
from typing import Literal
import pandas as pd
import json
import logging

logger = logging.getLogger(__name__)

# ==============================================================================
# MODÈLES RNE (schéma privé)
# ==============================================================================

class Contact(BaseModel):
    mail: str | None = None
    telephone: str | None = None


class RNEAdresse(BaseModel):
    pays: str | None = None
    codePays: str | None = None
    commune: str | None = None
    codePostal: str | None = None
    codeInseeCommune: str | None = None
    voie: str | None = None
    numVoie: str | None = None
    typeVoie: str | None = None
    indiceRepetition: str | None = None
    complementLocalisation: str | None = None
    distributionSpeciale: str | None = None


class EntrepriseDomiciliataire(BaseModel):
    siren: str | None = None
    denomination: str | None = None
    nomCommercial: str | None = None
    formeJuridique: str | None = None


class AdresseEntreprise(BaseModel):
    adresse: RNEAdresse | None = None
    entrepriseDomiciliataire: EntrepriseDomiciliataire | None = None


class Description(BaseModel):
    indicateurAssocieUnique: bool | None = None
    ess: bool | None = None
    montantCapital: float | None = None
    capitalVariable: bool | None = None
    deviseCapital: str | None = None
    societeMission: bool | None = None
    dateClotureExerciceSocial: str | None = None
    duree: int | None = None
    dateFinExistence: str | None = None


class DescriptionPersonne(BaseModel):
    nom: str | None = None
    prenoms: list[str] | None = None
    genre: str | None = None
    nomUsage: str | None = None
    dateDeNaissance: str | None = None
    paysNaissance: str | None = None
    lieuDeNaissance: str | None = None
    nationalite: str | None = None
    situationMatrimoniale: str | None = None


class Conjoint(BaseModel):
    contact: Contact | None = None
    descriptionPersonne: DescriptionPersonne | None = None
    adresseDomicile: RNEAdresse | None = None


class Modalite(BaseModel):
    dateEffet: str | None = None
    detentionPartDirecte: bool | None = None
    modalitesDeControle: list[str] | None = None
    detention25pCapital: bool | None = None
    detention25pDroitVote: bool | None = None


class Beneficiaire(BaseModel):
    descriptionPersonne: DescriptionPersonne | None = None
    adresseDomicile: RNEAdresse | None = None


class BeneficiaireEffectif(BaseModel):
    beneficiaire: Beneficiaire | None = None
    modalite: Modalite | None = None


class PouvoirIndividu(BaseModel):
    descriptionPersonne: DescriptionPersonne | None = None
    contact: Contact | None = None
    adresseDomicile: RNEAdresse | None = None
    roleConjoint: str | None = None
    conjoint: Conjoint | None = None


class PouvoirEntreprise(BaseModel):
    siren: str | None = None
    formeJuridique: str | None = None
    denomination: str | None = None
    nomCommercial: str | None = None
    roleEntreprise: str | None = None
    pays: str | None = None
    lieuRegistre: str | None = None
    individuRepresentant: PouvoirIndividu | None = None


class Pouvoir(BaseModel):
    individu: PouvoirIndividu | None = None
    entreprise: PouvoirEntreprise | None = None
    qualiteArtisan: str | None = None
    dateDebut: str | None = None
    dateFin: str | None = None
    actif: bool | None = None
    roleEntreprise: str | None = None
    autreRoleEntreprise: str | None = None
    libelleRoleEntreprise: str | None = None
    typeDePersonne: str | None = None
    secondRoleEntreprise: str | None = None
    libelleSecondRoleEntreprise: str | None = None
    representantId: str | None = None


class Composition(BaseModel):
    pouvoirs: list[Pouvoir] | None = None


class DescriptionEtablissement(BaseModel):
    siret: str | None = None
    enseigne: str | None = None
    nomCommercial: str | None = None
    dateEffet: str | None = None
    dateEffetFermeture: str | None = None
    rolePourEntreprise: str | None = None
    codeApe: str | None = None
    statutOuvertFerme: str | None = None
    indicateurEtablissementPrincipal: bool | None = None


class RNEActivite(BaseModel):
    indicateurPrincipal: bool | None = None
    indicateurArtisteAuteur: bool | None = None
    indicateurMarinProfessionnel: bool | None = None
    metierArt: bool | None = None
    indicateurProlongement: bool | None = None
    activiteReguliere: str | None = None
    dateDebut: str | None = None
    dateFin: str | None = None
    codeAprm: str | None = None
    descriptionDetaillee: str | None = None
    formeExercice: str | None = None
    categorisationActivite1: str | None = None
    categorisationActivite2: str | None = None
    categorisationActivite3: str | None = None
    categorisationActivite4: str | None = None
    categoryCode: str | None = None
    codeApe: str | None = None
    qualiteNonSedentaire: str | None = None
    indicateurNonSedentaire: bool | None = None
    activiteRattacheeEirl: bool | None = None


class Etablissement(BaseModel):
    descriptionEtablissement: DescriptionEtablissement | None = None
    adresse: RNEAdresse | None = None
    activites: list[RNEActivite] | None = None


class DetailCessation(BaseModel):
    dateRadiation: str | None = None
    dateCessationTotaleActivite: str | None = None
    dateMiseEnSommeil: str | None = None


class Entreprise(BaseModel):
    formeJuridique: str | None = None
    codeApe: str | None = None
    denomination: str | None = None
    nomCommercial: str | None = None
    nomExploitation: str | None = None
    effectifSalarie: str | None = None
    dateImmat: str | None = None
    dateDebutActiv: str | None = None


class Entrepreneur(BaseModel):
    roleConjoint: str | None = None
    conjoint: Conjoint | None = None
    descriptionPersonne: DescriptionPersonne | None = None
    adresseDomicile: RNEAdresse | None = None
    qualiteArtisan: str | None = None
    contact: Contact | None = None


class Identite(BaseModel):
    entreprise: Entreprise | None = None
    entrepreneur: Entrepreneur | None = None
    description: Description | None = None


class PersonneMoraleContent(BaseModel):
    identite: Identite | None = None
    adresseEntreprise: AdresseEntreprise | None = None
    etablissementPrincipal: Etablissement | None = None
    autresEtablissements: list[Etablissement] | None = None
    detailCessationEntreprise: DetailCessation | None = None
    beneficiairesEffectifs: list[BeneficiaireEffectif] | None = None
    composition: Composition | None = None


class ExploitationContent(BaseModel):
    identite: Identite | None = None
    adresseEntreprise: AdresseEntreprise | None = None
    etablissementPrincipal: Etablissement | None = None
    autresEtablissements: list[Etablissement] | None = None
    detailCessationEntreprise: DetailCessation | None = None
    beneficiairesEffectifs: list[BeneficiaireEffectif] | None = None
    composition: Composition | None = None


class PersonnePhysiqueContent(BaseModel):
    identite: Identite | None = None
    adresseEntreprise: AdresseEntreprise | None = None
    etablissementPrincipal: Etablissement | None = None
    autresEtablissements: list[Etablissement] | None = None
    detailCessationEntreprise: DetailCessation | None = None
    beneficiairesEffectifs: list[BeneficiaireEffectif] | None = None
    composition: Composition | None = None


class NatureCreation(BaseModel):
    dateCreation: str | None = None
    formeJuridique: str | None = None
    formeJuridiqueInsee: str | None = None
    societeEtrangere: bool | None = None
    entrepriseAgricole: bool | None = None
    relieeEntrepriseAgricole: bool | None = None
    eirl: bool | None = None
    typeExploitation: str | None = None


class NatureCessationEntreprise(BaseModel):
    etatAdministratifInsee: str | None = None
    dateRadiation: str | None = None


class Mention(BaseModel):
    numObservation: str | None = None
    dateEffet: str | None = None
    texte: str | None = None


class InscriptionOffice(BaseModel):
    event: str | None = None
    dateEffet: str | None = None
    observation: str | None = None
    partnerCenter: str | None = None
    partnerCode: str | None = None
    observationComplementaire: str | None = None
    mentions: list[Mention] | None = None


class Historique(BaseModel):
    dateIntegration: str | None = None
    codeEvenement: str | None = None
    libelleEvenement: str | None = None
    numeroLiasse: str | None = None
    patchId: str | None = None
    dateEffet: str | None = None
    cheminDateEffet: str | None = None
    cheminDateEffetId: str | None = None


class Content(BaseModel):
    formeExerciceActivitePrincipale: str | None = None
    personnePhysique: PersonnePhysiqueContent | None = None
    personneMorale: PersonneMoraleContent | None = None
    exploitation: ExploitationContent | None = None
    natureCessationEntreprise: NatureCessationEntreprise | None = None
    natureCreation: NatureCreation | None = None
    inscriptionsOffices: list[InscriptionOffice] | None = None


class Formality(BaseModel):
    siren: str
    content: Content
    diffusionINSEE: str | None = None
    typePersonne: str | None = None
    formeJuridique: str | None = None
    historique: list[Historique] | None = None
    updated: datetime | None = None


class RNECompany(BaseModel):
    updatedAt: datetime | None = None
    createdAt: datetime | None = None
    nombreEtablissementsOuverts: int | None = None
    nombreRepresentantsActifs: int | None = None
    formality: Formality
    siren: str
    sirenDoublons: list[str] | str | None = None

    def is_personne_morale(self):
        return isinstance(self.formality.content.personneMorale, PersonneMoraleContent)

    def is_exploitation(self):
        return isinstance(self.formality.content.exploitation, ExploitationContent)

    def is_personne_physique(self):
        return isinstance(self.formality.content.personnePhysique, PersonnePhysiqueContent)


# ==============================================================================
# HELPERS RNE
# ==============================================================================

def get_value(rne_company, key, default=None):
    content = rne_company.formality.content
    if rne_company.is_personne_morale():
        return getattr(content.personneMorale, key, default)
    if rne_company.is_exploitation():
        return getattr(content.exploitation, key, default)
    if rne_company.is_personne_physique():
        return getattr(content.personnePhysique, key, default)
    return default


def get_identite_entreprise(rne_company):
    identite = get_value(rne_company, "identite")
    return getattr(identite, "entreprise", None) if identite else None


def get_identite_description(rne_company):
    identite = get_value(rne_company, "identite")
    return getattr(identite, "description", None) if identite else None


def get_detail_cessation(rne_company):
    return get_value(rne_company, "detailCessationEntreprise")


def get_entrepreneur(rne_company):
    if rne_company.is_personne_physique():
        identite = get_value(rne_company, "identite")
        return identite.entrepreneur if identite else None
    return None


def get_dirigeants(rne_company):
    composition = get_value(rne_company, "composition")
    if rne_company.is_personne_physique():
        identite = get_value(rne_company, "identite")
        return [identite.entrepreneur] if identite and identite.entrepreneur else []
    return composition.pouvoirs if composition else []


# ==============================================================================
# MAPPING ADRESSE
# ==============================================================================

def map_adresse(addr):
    """Retourne un dict des champs adresse à plat, ou None si addr est None."""
    if not addr:
        return {
            "pays": None, "code_pays": None, "commune": None,
            "code_postal": None, "code_commune": None, "voie": None,
            "num_voie": None, "type_voie": None, "indice_repetition": None,
            "complement_localisation": None, "distribution_speciale": None,
        }
    return {
        "pays": addr.pays,
        "code_pays": addr.codePays,
        "commune": addr.commune,
        "code_postal": addr.codePostal,
        "code_commune": addr.codeInseeCommune,
        "voie": addr.voie,
        "num_voie": addr.numVoie,
        "type_voie": addr.typeVoie,
        "indice_repetition": addr.indiceRepetition,
        "complement_localisation": addr.complementLocalisation,
        "distribution_speciale": addr.distributionSpeciale,
    }


def prefix_adresse(addr, prefix):
    """Préfixe tous les champs adresse avec prefix_ pour insertion à plat."""
    return {f"{prefix}_{k}": v for k, v in map_adresse(addr).items()}


# ==============================================================================
# MAPPING ACTIVITES
# ==============================================================================

def map_activites(siren, siret, activites_rne, date_maj_formalite, date_maj_rne, file_name):
    rows = []
    if not activites_rne:
        return rows
    for a in activites_rne:
        rows.append({
            "siren": siren,
            "siret": siret,
            "code_category": a.categoryCode,
            "indicateur_principal": a.indicateurPrincipal,
            "indicateur_prolongement": a.indicateurProlongement,
            "activite_reguliere": a.activiteReguliere,
            "qualite_non_sedentaire": a.qualiteNonSedentaire,
            "indicateur_non_sedentaire": a.indicateurNonSedentaire,
            "indicateur_artiste_auteur": a.indicateurArtisteAuteur,
            "indicateur_marin_professionnel": a.indicateurMarinProfessionnel,
            "description_detaillee": a.descriptionDetaillee,
            "forme_exercice": a.formeExercice,
            "code_aprm": a.codeAprm,
            "metier_art": a.metierArt,
            "date_debut": a.dateDebut,
            "date_fin": a.dateFin,
            "categorisation_activite_1": a.categorisationActivite1,
            "categorisation_activite_2": a.categorisationActivite2,
            "categorisation_activite_3": a.categorisationActivite3,
            "categorisation_activite_4": a.categorisationActivite4,
            "code_ape": a.codeApe,
            "activite_rattachee_eirl": a.activiteRattacheeEirl,
            "date_mise_a_jour_formalite": date_maj_formalite,
            "date_mise_a_jour_rne": date_maj_rne,
            "file_name": file_name,
        })
    return rows


# ==============================================================================
# MAPPING ETABLISSEMENT
# ==============================================================================

def map_etablissement(siren, etab_rne, date_maj_formalite, date_maj_rne, file_name):
    """Retourne (row_etablissement, rows_activite)."""
    desc = etab_rne.descriptionEtablissement

    siret = desc.siret if desc else None
    row = {
        "siren": siren,
        "siret": siret,
        "statut": desc.statutOuvertFerme if desc else None,
        "type": desc.rolePourEntreprise if desc else None,
        "date_ouverture": desc.dateEffet if desc else None,
        "date_fermeture": desc.dateEffetFermeture if desc else None,
        "enseigne": desc.enseigne if desc else None,
        "nom_commercial": desc.nomCommercial if desc else None,
        "code_ape": desc.codeApe if desc else None,
        "date_mise_a_jour_formalite": date_maj_formalite,
        "date_mise_a_jour_rne": date_maj_rne,
        "file_name": file_name,
    }
    row.update(prefix_adresse(etab_rne.adresse, "adresse"))

    rows_activite = map_activites(
        siren, siret, etab_rne.activites,
        date_maj_formalite, date_maj_rne, file_name
    )
    return row, rows_activite


# ==============================================================================
# MAPPING CONJOINT
# ==============================================================================

def map_conjoint(siren, conjoint_rne, role_conjoint, type_rattachement, rattachement_id,
                 date_maj_formalite, date_maj_rne, file_name):
    desc = conjoint_rne.descriptionPersonne
    contact = conjoint_rne.contact
    row = {
        "siren": siren,
        "type_rattachement": type_rattachement,  # 'entrepreneur' ou 'dirigeant'
        "rattachement_id": rattachement_id,       # siren ou representant_id
        "role_conjoint": role_conjoint,
        "nom": desc.nom if desc else None,
        "nom_usage": desc.nomUsage if desc else None,
        "prenoms": " ".join(desc.prenoms) if desc and desc.prenoms else None,
        "genre": desc.genre if desc else None,
        "date_naissance": desc.dateDeNaissance if desc else None,
        "lieu_naissance": desc.lieuDeNaissance if desc else None,
        "pays_naissance": desc.paysNaissance if desc else None,
        "nationalite": desc.nationalite if desc else None,
        "mail": contact.mail if contact else None,
        "telephone": contact.telephone if contact else None,
        "date_mise_a_jour_formalite": date_maj_formalite,
        "date_mise_a_jour_rne": date_maj_rne,
        "file_name": file_name,
    }
    row.update(prefix_adresse(conjoint_rne.adresseDomicile, "adresse"))
    return row


# ==============================================================================
# MAPPING PRINCIPAL
# ==============================================================================

def process_company(rne_company, file_name):
    """
    Retourne un dict de listes de rows prêtes à l'insertion :
    {
        'unite_legale': [...],
        'dirigeant_pp': [...],
        'dirigeant_pm': [...],
        'conjoint': [...],
        'etablissement': [...],
        'activite': [...],
        'immatriculation': [...],
        'beneficiaire_effectif': [...],
        'historique': [...],
        'inscription_office': [...],
        'mention': [...],
    }
    """
    result = {k: [] for k in [
        "unite_legale", "dirigeant_pp", "dirigeant_pm", "conjoint",
        "etablissement", "activite", "immatriculation",
        "beneficiaire_effectif", "historique", "inscription_office", "mention",
    ]}

    siren = rne_company.siren
    date_maj_formalite = rne_company.formality.updated
    date_maj_rne = rne_company.updatedAt
    nature_creation = rne_company.formality.content.natureCreation
    cessation_nature = rne_company.formality.content.natureCessationEntreprise

    # ---------- UNITE LEGALE ----------
    identite_entr = get_identite_entreprise(rne_company)
    identite_descr = get_identite_description(rne_company)
    cessation = get_detail_cessation(rne_company)
    entrepreneur = get_entrepreneur(rne_company)

    adresse_entreprise = get_value(rne_company, "adresseEntreprise")
    adresse_ul = adresse_entreprise.adresse if adresse_entreprise else None

    # Pour PP, l'adresse de l'entrepreneur prime
    if rne_company.is_personne_physique() and entrepreneur and entrepreneur.adresseDomicile:
        adresse_ul = entrepreneur.adresseDomicile

    domiciliataire = adresse_entreprise.entrepriseDomiciliataire if adresse_entreprise else None

    row_ul = {
        "siren": siren,
        "siren_doublons": json.dumps(rne_company.sirenDoublons) if isinstance(rne_company.sirenDoublons, list) else rne_company.sirenDoublons,
        "date_mise_a_jour_formalite": date_maj_formalite,
        "date_mise_a_jour_rne": date_maj_rne,
        "nombre_representants_actifs": rne_company.nombreRepresentantsActifs,
        "nombre_etablissements_ouverts": rne_company.nombreEtablissementsOuverts,
        # Identité légale
        "denomination": identite_entr.denomination if identite_entr else None,
        "nom_commercial": identite_entr.nomCommercial if identite_entr else None,
        "nom_exploitation": identite_entr.nomExploitation if identite_entr else None,
        "activite_principale": identite_entr.codeApe if identite_entr else None,
        "tranche_effectif_salarie": identite_entr.effectifSalarie if identite_entr else None,
        # Pour PP : nom/prenom viennent de l'entrepreneur
        "nom": entrepreneur.descriptionPersonne.nom if entrepreneur and entrepreneur.descriptionPersonne else None,
        "nom_usage": entrepreneur.descriptionPersonne.nomUsage if entrepreneur and entrepreneur.descriptionPersonne else None,
        "prenoms": " ".join(entrepreneur.descriptionPersonne.prenoms) if entrepreneur and entrepreneur.descriptionPersonne and entrepreneur.descriptionPersonne.prenoms else None,
        # Nature création
        "date_creation": nature_creation.dateCreation if nature_creation else None,
        "societe_etrangere": nature_creation.societeEtrangere if nature_creation else None,
        "entreprise_agricole": nature_creation.entrepriseAgricole if nature_creation else None,
        "reliee_entreprise_agricole": nature_creation.relieeEntrepriseAgricole if nature_creation else None,
        "eirl": nature_creation.eirl if nature_creation else None,
        "nature_entreprise": nature_creation.typeExploitation if nature_creation else None,
        "forme_juridique": rne_company.formality.formeJuridique or (nature_creation.formeJuridique if nature_creation else None),
        "forme_juridique_insee": nature_creation.formeJuridiqueInsee if nature_creation else None,
        # Statuts
        "etat_administratif_insee": cessation_nature.etatAdministratifInsee if cessation_nature else None,
        "statut_diffusion": rne_company.formality.diffusionINSEE,
        "forme_exercice_activite_principale": rne_company.formality.content.formeExerciceActivitePrincipale,
        # Cessation
        "date_radiation": cessation.dateRadiation if cessation else None,
        "date_sommeil": cessation.dateMiseEnSommeil if cessation else None,
        "date_fin_existence": cessation.dateCessationTotaleActivite if cessation else None,
        # Description PM
        "indicateur_associe_unique": identite_descr.indicateurAssocieUnique if identite_descr else None,
        "indicateur_ess": identite_descr.ess if identite_descr else None,
        "montant_capital": identite_descr.montantCapital if identite_descr else None,
        "capital_variable": identite_descr.capitalVariable if identite_descr else None,
        "devise_capital": identite_descr.deviseCapital if identite_descr else None,
        "societe_mission": identite_descr.societeMission if identite_descr else None,
        "date_cloture_exercice_social": identite_descr.dateClotureExerciceSocial if identite_descr else None,
        "duree_personne_morale": identite_descr.duree if identite_descr else None,
        # Domiciliation
        "entreprise_domiciliataire_siren": domiciliataire.siren if domiciliataire else None,
        "entreprise_domiciliataire_denomination": domiciliataire.denomination if domiciliataire else None,
        "entreprise_domiciliataire_nom_commercial": domiciliataire.nomCommercial if domiciliataire else None,
        "file_name": file_name,
    }
    row_ul.update(prefix_adresse(adresse_ul, "adresse"))
    result["unite_legale"].append(row_ul)

    # ---------- IMMATRICULATION ----------
    result["immatriculation"].append({
        "siren": siren,
        "date_mise_a_jour_formalite": date_maj_formalite,
        "date_mise_a_jour_rne": date_maj_rne,
        "date_immatriculation": identite_entr.dateImmat if identite_entr else None,
        "date_debut_activite": identite_entr.dateDebutActiv if identite_entr else None,
        "date_radiation": cessation.dateRadiation if cessation else None,
        "capital_social": identite_descr.montantCapital if identite_descr else None,
        "date_cloture_exercice": identite_descr.dateClotureExerciceSocial if identite_descr else None,
        "duree_personne_morale": identite_descr.duree if identite_descr else None,
        "capital_variable": identite_descr.capitalVariable if identite_descr else None,
        "devise_capital": identite_descr.deviseCapital if identite_descr else None,
        "nature_entreprise": nature_creation.typeExploitation if nature_creation else None,
        "file_name": file_name,
    })

    # ---------- CONJOINT ENTREPRENEUR (PP uniquement) ----------
    if entrepreneur and entrepreneur.conjoint:
        result["conjoint"].append(map_conjoint(
            siren=siren,
            conjoint_rne=entrepreneur.conjoint,
            role_conjoint=entrepreneur.roleConjoint,
            type_rattachement="entrepreneur",
            rattachement_id=siren,
            date_maj_formalite=date_maj_formalite,
            date_maj_rne=date_maj_rne,
            file_name=file_name,
        ))

    # ---------- DIRIGEANTS ----------
    dirigeants_rne = get_dirigeants(rne_company)
    for dirigeant in dirigeants_rne:
        # Cas personne physique : entrepreneur (pas de typeDePersonne)
        if not hasattr(dirigeant, "typeDePersonne"):
            desc = dirigeant.descriptionPersonne
            contact = dirigeant.contact if hasattr(dirigeant, "contact") else None
            row_pp = {
                "siren": siren,
                "date_mise_a_jour_formalite": date_maj_formalite,
                "date_mise_a_jour_rne": date_maj_rne,
                "representant_id": None,
                "actif": None,
                "date_debut": None,
                "date_fin": None,
                "role": None,
                "libelle_role": None,
                "autre_role": None,
                "second_role": None,
                "libelle_second_role": None,
                "qualite_artisan": getattr(dirigeant, "qualiteArtisan", None),
                "nom": desc.nom if desc else None,
                "nom_usage": desc.nomUsage if desc else None,
                "prenoms": " ".join(desc.prenoms) if desc and desc.prenoms else None,
                "genre": desc.genre if desc else None,
                "date_naissance": desc.dateDeNaissance if desc else None,
                "lieu_naissance": desc.lieuDeNaissance if desc else None,
                "pays_naissance": desc.paysNaissance if desc else None,
                "nationalite": desc.nationalite if desc else None,
                "situation_matrimoniale": desc.situationMatrimoniale if desc else None,
                "mail": contact.mail if contact else None,
                "telephone": contact.telephone if contact else None,
                "file_name": file_name,
            }
            row_pp.update(prefix_adresse(
                getattr(dirigeant, "adresseDomicile", None), "adresse"
            ))
            result["dirigeant_pp"].append(row_pp)
            continue

        # Cas INDIVIDU (PM/Exploitation)
        if dirigeant.typeDePersonne == "INDIVIDU" and dirigeant.individu:
            individu = dirigeant.individu
            desc = individu.descriptionPersonne
            contact = individu.contact
            row_pp = {
                "siren": siren,
                "date_mise_a_jour_formalite": date_maj_formalite,
                "date_mise_a_jour_rne": date_maj_rne,
                "representant_id": dirigeant.representantId,
                "actif": dirigeant.actif,
                "date_debut": dirigeant.dateDebut,
                "date_fin": dirigeant.dateFin,
                "role": dirigeant.roleEntreprise,
                "libelle_role": dirigeant.libelleRoleEntreprise,
                "autre_role": dirigeant.autreRoleEntreprise,
                "second_role": dirigeant.secondRoleEntreprise,
                "libelle_second_role": dirigeant.libelleSecondRoleEntreprise,
                "qualite_artisan": dirigeant.qualiteArtisan,
                "nom": desc.nom if desc else None,
                "nom_usage": desc.nomUsage if desc else None,
                "prenoms": " ".join(desc.prenoms) if desc and desc.prenoms else None,
                "genre": desc.genre if desc else None,
                "date_naissance": desc.dateDeNaissance if desc else None,
                "lieu_naissance": desc.lieuDeNaissance if desc else None,
                "pays_naissance": desc.paysNaissance if desc else None,
                "nationalite": desc.nationalite if desc else None,
                "situation_matrimoniale": desc.situationMatrimoniale if desc else None,
                "mail": contact.mail if contact else None,
                "telephone": contact.telephone if contact else None,
                "file_name": file_name,
            }
            row_pp.update(prefix_adresse(individu.adresseDomicile, "adresse"))
            result["dirigeant_pp"].append(row_pp)

            # Conjoint du dirigeant PP
            if individu.conjoint:
                result["conjoint"].append(map_conjoint(
                    siren=siren,
                    conjoint_rne=individu.conjoint,
                    role_conjoint=individu.roleConjoint,
                    type_rattachement="dirigeant",
                    rattachement_id=dirigeant.representantId,
                    date_maj_formalite=date_maj_formalite,
                    date_maj_rne=date_maj_rne,
                    file_name=file_name,
                ))

        # Cas ENTREPRISE
        elif dirigeant.typeDePersonne == "ENTREPRISE" and dirigeant.entreprise:
            entreprise = dirigeant.entreprise
            # individuRepresentant : dénormalisé avec préfixe court "representant_"
            indiv_rep = entreprise.individuRepresentant
            indiv_desc = indiv_rep.descriptionPersonne if indiv_rep else None
            row_pm = {
                "siren": siren,
                "date_mise_a_jour_formalite": date_maj_formalite,
                "date_mise_a_jour_rne": date_maj_rne,
                "representant_id": dirigeant.representantId,
                "actif": dirigeant.actif,
                "date_debut": dirigeant.dateDebut,
                "date_fin": dirigeant.dateFin,
                "role": dirigeant.roleEntreprise,
                "libelle_role": dirigeant.libelleRoleEntreprise,
                "autre_role": dirigeant.autreRoleEntreprise,
                "second_role": dirigeant.secondRoleEntreprise,
                "libelle_second_role": dirigeant.libelleSecondRoleEntreprise,
                "qualite_artisan": dirigeant.qualiteArtisan,
                "siren_dirigeant": entreprise.siren.replace(" ", "") if entreprise.siren else None,
                "denomination": entreprise.denomination,
                "pays": entreprise.pays,
                "forme_juridique": entreprise.formeJuridique,
                "lieu_registre": entreprise.lieuRegistre,
                # individuRepresentant dénormalisé (pas de representant_id fourni par l'API)
                "representant_nom": indiv_desc.nom if indiv_desc else None,
                "representant_prenoms": " ".join(indiv_desc.prenoms) if indiv_desc and indiv_desc.prenoms else None,
                "representant_genre": indiv_desc.genre if indiv_desc else None,
                "representant_date_naissance": indiv_desc.dateDeNaissance if indiv_desc else None,
                "representant_nationalite": indiv_desc.nationalite if indiv_desc else None,
                "file_name": file_name,
            }
            result["dirigeant_pm"].append(row_pm)

    # ---------- ETABLISSEMENTS ----------
    siege_rne = get_value(rne_company, "etablissementPrincipal")
    if siege_rne:
        row_etab, rows_act = map_etablissement(siren, siege_rne, date_maj_formalite, date_maj_rne, file_name)
        result["etablissement"].append(row_etab)
        result["activite"].extend(rows_act)

    autres_rne = get_value(rne_company, "autresEtablissements", default=[]) or []
    for etab_rne in autres_rne:
        row_etab, rows_act = map_etablissement(siren, etab_rne, date_maj_formalite, date_maj_rne, file_name)
        result["etablissement"].append(row_etab)
        result["activite"].extend(rows_act)

    # ---------- BENEFICIAIRES EFFECTIFS ----------
    beneficiaires_rne = get_value(rne_company, "beneficiairesEffectifs") or []
    for b in beneficiaires_rne:
        ben = b.beneficiaire
        desc = ben.descriptionPersonne if ben else None
        modalite = b.modalite
        row_b = {
            "siren": siren,
            "nom": desc.nom if desc else None,
            "nom_usage": desc.nomUsage if desc else None,
            "prenoms": " ".join(desc.prenoms) if desc and desc.prenoms else None,
            "genre": desc.genre if desc else None,
            "date_naissance": desc.dateDeNaissance if desc else None,
            "lieu_naissance": desc.lieuDeNaissance if desc else None,
            "pays_naissance": desc.paysNaissance if desc else None,
            "date_effet": modalite.dateEffet if modalite else None,
            "detention_part_directe": modalite.detentionPartDirecte if modalite else None,
            "modalites_de_controle": json.dumps(modalite.modalitesDeControle) if modalite and modalite.modalitesDeControle else None,
            "detention_25p_capital": modalite.detention25pCapital if modalite else None,
            "detention_25p_droit_vote": modalite.detention25pDroitVote if modalite else None,
            "date_mise_a_jour_formalite": date_maj_formalite,
            "date_mise_a_jour_rne": date_maj_rne,
            "file_name": file_name,
        }
        row_b.update(prefix_adresse(ben.adresseDomicile if ben else None, "adresse"))
        result["beneficiaire_effectif"].append(row_b)

    # ---------- HISTORIQUE ----------
    for h in (rne_company.formality.historique or []):
        result["historique"].append({
            "siren": siren,
            "date_integration": h.dateIntegration,
            "code_evenement": h.codeEvenement,
            "libelle_evenement": h.libelleEvenement,
            "numero_liasse": h.numeroLiasse,
            "patch_id": h.patchId,
            "date_effet": h.dateEffet,
            "chemin_date_effet": h.cheminDateEffet,
            "chemin_date_effet_id": h.cheminDateEffetId,
            "date_mise_a_jour_formalite": date_maj_formalite,
            "date_mise_a_jour_rne": date_maj_rne,
            "file_name": file_name,
        })

    # ---------- INSCRIPTIONS OFFICES + MENTIONS ----------
    for insc in (rne_company.formality.content.inscriptionsOffices or []):
        row_insc = {
            "siren": siren,
            "event": insc.event,
            "date_effet": insc.dateEffet,
            "observation": insc.observation,
            "partner_center": insc.partnerCenter,
            "partner_code": insc.partnerCode,
            "observation_complementaire": insc.observationComplementaire,
            "date_mise_a_jour_formalite": date_maj_formalite,
            "date_mise_a_jour_rne": date_maj_rne,
            "file_name": file_name,
        }
        result["inscription_office"].append(row_insc)

        for mention in (insc.mentions or []):
            result["mention"].append({
                "siren": siren,
                # inscription_office_id sera résolu côté DB si besoin (séquence)
                # ou on peut utiliser siren + event + date_effet comme clé composite
                "inscription_event": insc.event,
                "inscription_date_effet": insc.dateEffet,
                "num_observation": mention.numObservation,
                "date_effet": mention.dateEffet,
                "texte": mention.texte,
                "date_mise_a_jour_formalite": date_maj_formalite,
                "date_mise_a_jour_rne": date_maj_rne,
                "file_name": file_name,
            })

    return result


# ==============================================================================
# ACTION PRINCIPALE
# ==============================================================================

def customfunc(event):
    logger.info("Début insertion RNE (schéma privé)...")

    bucket = connect("data_store/rne-stock-private-short")
    cn = connect("dwh/rne_private/")

    tables = [
        "unite_legale", "immatriculation", "dirigeant_pp", "dirigeant_pm",
        "conjoint", "etablissement", "activite",
        "beneficiaire_effectif", "historique", "inscription_office", "mention",
    ]
    for table in tables:
        try:
            cn.query(f"DELETE FROM {table}")
            logger.info(f"🗑️ Table {table} vidée")
        except Exception as e:
            logger.warning(f"⚠️ Impossible de vider {table} : {e}")

    files = [f for f in bucket.list_filename(recursive=True) if f.endswith(".json")]
    logger.info(f"Fichiers à traiter : {files}")

    for fichier in files:
        local_path = f"/tmp/{fichier}"
        logger.info(f"Traitement de {fichier}...")
        bucket.fget(fichier, local_path)

        with open(local_path, "r", encoding="utf-8") as f:
            records = json.loads(f.read())

        # Accumulateurs par table
        accumulated = {k: [] for k in tables}
        errors = 0
        BATCH_SIZE = 10_000

        for record in records:
            siren = record.get("formality", {}).get("siren", "UNKNOWN")
            try:
                rne_company = RNECompany.model_validate(record)
                company_rows = process_company(rne_company, fichier)
                for table in tables:
                    accumulated[table].extend(company_rows.get(table, []))
            except Exception as e:
                logger.error(f"❌ SIREN {siren} : {type(e).__name__}: {e}")
                errors += 1
                continue

            # Flush par batch pour éviter une trop grande empreinte mémoire
            if len(accumulated["unite_legale"]) >= BATCH_SIZE:
                _flush(cn, accumulated, tables)
                accumulated = {k: [] for k in tables}

        # Flush final
        _flush(cn, accumulated, tables)
        logger.info(f"Fichier {fichier} terminé — {errors} erreurs")

    _log_counts(cn, tables)

    del cn
    del bucket
    logger.info("Pipeline terminé !")


def _normalize_datetimes(df):
    """Convertit toutes les colonnes datetime avec timezone en UTC naive."""
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            if df[col].dt.tz is not None:
                df[col] = df[col].dt.tz_convert("UTC").dt.tz_localize(None)
        elif df[col].dtype == object:
            sample = df[col].dropna().head(5)
            if len(sample) > 0 and sample.astype(str).str.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}").all():
                try:
                    converted = pd.to_datetime(df[col], utc=True, errors="coerce")
                    if converted.notna().any():
                        df[col] = converted.dt.tz_localize(None)
                except Exception:
                    pass
    return df


def _flush(cn, accumulated, tables):
    for table in tables:
        rows = accumulated.get(table, [])
        if rows:
            df = _normalize_datetimes(pd.DataFrame(rows))
            stats = bulk_insert(cn, table, df)
            logger.info(f"  ✅ {table} : {len(df)} lignes insérées — {stats}")


def _log_counts(cn, tables):
    logger.info("============ Comptages finaux ============")
    for table in tables:
        try:
            df = cn.query(f"SELECT COUNT(*) as cnt FROM {table}")
            count = df.iloc[0]["cnt"]
            logger.info(f"  {table} : {count}")
        except Exception as e:
            logger.warning(f"  {table} : impossible de compter ({e})")
    logger.info("==========================================")