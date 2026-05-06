from forepaas.dwh import connect, bulk_insert
from pydantic import BaseModel
from datetime import date, datetime
from typing import Literal
import pandas as pd
import json
import logging

logger = logging.getLogger(__name__)

# ==============================================================================
# MODÈLES RNE
# ==============================================================================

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


class Description(BaseModel):
    montantCapital: float | None = None
    capitalVariable: bool | None = None
    deviseCapital: str | None = None
    dateClotureExerciceSocial: str | None = None
    duree: int | None = None
    dateFinExistence: str | None = None


class DescriptionPersonne(BaseModel):
    dateDeNaissance: str | None = None
    nom: str | None = None
    nomUsage: str | None = None
    prenoms: list[str] | None = None
    genre: str | None = None
    nationalite: str | None = None
    situationMatrimoniale: str | None = None


class PouvoirIndividu(BaseModel):
    descriptionPersonne: DescriptionPersonne | None = DescriptionPersonne()
    adresseDomicile: RNEAdresse | None = RNEAdresse()


class PouvoirEntreprise(BaseModel):
    pays: str | None = None
    siren: str | None = None
    denomination: str | None = None
    roleEntreprise: str | None = None
    formeJuridique: str | None = None


class Entrepreneur(BaseModel):
    descriptionPersonne: DescriptionPersonne | None = DescriptionPersonne()
    adresseDomicile: RNEAdresse | None = RNEAdresse()


class Pouvoir(BaseModel):
    roleEntreprise: str | None = None
    typeDePersonne: str | None = None
    individu: PouvoirIndividu | None = PouvoirIndividu()
    entreprise: PouvoirEntreprise | None = PouvoirEntreprise()


class Composition(BaseModel):
    pouvoirs: list[Pouvoir] | None = None


class Entreprise(BaseModel):
    denomination: str | None = None
    formeJuridique: str | None = None
    nomCommercial: str | None = None
    effectifSalarie: str | None = None
    dateImmat: str | None = None
    indicateurAssocieUnique: bool | None = None
    dateDebutActiv: str | None = None
    codeApe: str | None = None


class Identite(BaseModel):
    entreprise: Entreprise | None = Entreprise()
    entrepreneur: Entrepreneur | None = Entrepreneur()
    description: Description | None = Description()


class AdresseEntreprise(BaseModel):
    adresse: RNEAdresse | None = RNEAdresse()


class DescriptionEtablissement(BaseModel):
    siret: str | None = None
    enseigne: str | None = None
    nomCommercial: str | None = None
    indicateurEtablissementPrincipal: bool | None = None
    rolePourEntreprise: str | None = None
    dateEffetFermeture: date | None = None


class RNEActivite(BaseModel):
    categoryCode: str | None = None
    indicateurPrincipal: bool | None = None
    indicateurProlongement: bool | None = None
    dateDebut: date | None = None
    formeExercice: str | None = None
    categorisationActivite1: str | None = None
    categorisationActivite2: str | None = None
    categorisationActivite3: str | None = None
    indicateurActiviteeApe: bool | None = None
    codeApe: str | None = None
    activiteRattacheeEirl: bool | None = None


class EtablissementPrincipal(BaseModel):
    descriptionEtablissement: DescriptionEtablissement | None = DescriptionEtablissement()
    adresse: RNEAdresse | None = RNEAdresse()
    activites: list[RNEActivite] | None = None


class DetailCessationEntreprise(BaseModel):
    dateRadiation: date | None = None


class NatureCessationEntreprise(BaseModel):
    etatAdministratifInsee: str | None = None
    dateRadiation: date | None = None


class PersonneMorale(BaseModel):
    identite: Identite | None = Identite()
    composition: Composition | None = None
    adresseEntreprise: AdresseEntreprise | None = AdresseEntreprise()
    etablissementPrincipal: EtablissementPrincipal | None = EtablissementPrincipal()
    autresEtablissements: list[EtablissementPrincipal] | None = None
    detailCessationEntreprise: DetailCessationEntreprise | None = DetailCessationEntreprise()


class Exploitation(BaseModel):
    identite: Identite | None = Identite()
    composition: Composition | None = None
    adresseEntreprise: AdresseEntreprise | None = AdresseEntreprise()
    etablissementPrincipal: EtablissementPrincipal | None = EtablissementPrincipal()
    autresEtablissements: list[EtablissementPrincipal] | None = None
    detailCessationEntreprise: DetailCessationEntreprise | None = DetailCessationEntreprise()


class PersonnePhysique(BaseModel):
    identite: Identite | None = Identite()
    composition: Composition | None = None
    adresseEntreprise: AdresseEntreprise | None = AdresseEntreprise()
    etablissementPrincipal: EtablissementPrincipal | None = EtablissementPrincipal()
    autresEtablissements: list[EtablissementPrincipal] | None = None
    detailCessationEntreprise: DetailCessationEntreprise | None = DetailCessationEntreprise()


class NatureCreation(BaseModel):
    dateCreation: str | None = None
    formeJuridique: str | None = None
    formeJuridiqueInsee: str | None = None


class Content(BaseModel):
    formeExerciceActivitePrincipale: str | None = None
    personnePhysique: PersonnePhysique | None = None
    personneMorale: PersonneMorale | None = None
    exploitation: Exploitation | None = None
    natureCessationEntreprise: NatureCessationEntreprise | None = NatureCessationEntreprise()
    natureCreation: NatureCreation | None = NatureCreation()


class Formality(BaseModel):
    siren: str
    companyName: str | None = None
    content: Content
    typePersonne: str | None = None
    formeJuridique: str | None = None
    diffusionINSEE: str | None = None


class RNECompany(BaseModel):
    updatedAt: datetime | None = None
    createdAt: datetime | None = None
    formality: Formality
    siren: str

    def _is_personne_morale(self):
        return isinstance(self.formality.content.personneMorale, PersonneMorale)

    def _is_exploitation(self):
        return isinstance(self.formality.content.exploitation, Exploitation)

    def _is_personne_physique(self):
        return isinstance(self.formality.content.personnePhysique, PersonnePhysique)


# ==============================================================================
# MODÈLES UL
# ==============================================================================

class Immatriculation(BaseModel):
    date_immatriculation: date | None = None
    date_radiation: date | None = None
    indicateur_associe_unique: bool | None = None
    capital_social: float | None = None
    date_cloture_exercice: str | None = None
    duree_personne_morale: int | None = None
    date_fin_existence: date | None = None
    nature_entreprise: str | None = None
    date_debut_activite: str | None = None
    capital_variable: bool | None = None
    devise_capital: str | None = None


class Adresse(BaseModel):
    pays: str | None = None
    code_pays: str | None = None
    commune_libelle: str | None = None
    code_postal: str | None = None
    code_commune: str | None = None
    libelle_voie: str | None = None
    numero_voie: str | None = None
    type_voie: str | None = None
    indice_repetition: str | None = None
    complement_adresse: str | None = None
    distribution_speciale: str | None = None


class DirigeantsPP(BaseModel):
    nom: str | None = None
    nom_usage: str | None = None
    prenoms: str | None = None
    genre: str | None = None
    date_de_naissance: str | None = None
    role: str | None = None
    nationalite: str | None = None
    situation_matrimoniale: str | None = None
    type_dirigeant: Literal["personne physique"] = "personne physique"


class DirigeantsPM(BaseModel):
    siren: str | None = None
    denomination: str | None = None
    role: str | None = None
    pays: str | None = None
    forme_juridique: str | None = None
    type_dirigeant: Literal["personne morale"] = "personne morale"


class Activite(BaseModel):
    siret: str | None = None
    code_category: str | None = None
    indicateur_principal: bool | None = None
    indicateur_prolongement: bool | None = None
    date_debut: date | None = None
    forme_exercice: str | None = None
    categorisation_activite1: str | None = None
    categorisation_activite2: str | None = None
    categorisation_activite3: str | None = None
    indicateur_activitee_ape: bool | None = None
    code_ape: str | None = None
    activite_rattachee_eirl: bool | None = None


class Etablissement(BaseModel):
    siret: str | None = None
    enseigne: str | None = None
    nom_commercial: str | None = None
    est_siege: bool | None = None
    role_pour_entreprise: str | None = None
    date_fermeture: date | None = None
    etat_administratif: str | None = None
    activite_principale: str | None = None
    adresse: Adresse | None = Adresse()
    activites: list[Activite] | None = None


class UniteLegale(BaseModel):
    siren: str | None = None
    denomination: str | None = None
    nom: str | None = None
    nom_usage: str | None = None
    prenom: str | None = None
    nom_commercial: str | None = None
    date_creation: datetime | None = None
    date_mise_a_jour_rne: datetime | None = None
    activite_principale: str | None = None
    tranche_effectif_salarie: str | None = None
    nature_juridique: str | None = None
    etat_administratif: str | None = None
    nature_entreprise: str | None = None
    statut_diffusion: str | None = None
    adresse: Adresse | None = Adresse()
    dirigeants: list[DirigeantsPP | DirigeantsPM] | None = None
    immatriculation: Immatriculation | None = Immatriculation()
    etablissements: list[Etablissement] | None = None

    def get_dirigeants_list(self):
        pp, pm = [], []
        for d in (self.dirigeants or []):
            if isinstance(d, DirigeantsPP):
                pp.append(d)
            elif isinstance(d, DirigeantsPM):
                pm.append(d)
        return pp, pm


# ==============================================================================
# FONCTIONS DE MAPPING
# ==============================================================================

def get_value(rne_company, key, default=None):
    content = rne_company.formality.content
    if rne_company._is_personne_morale():
        return getattr(content.personneMorale, key, default)
    if rne_company._is_exploitation():
        return getattr(content.exploitation, key, default)
    if rne_company._is_personne_physique():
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


def get_dirigeants(rne_company):
    composition = get_value(rne_company, "composition")
    if rne_company._is_personne_physique():
        identite = get_value(rne_company, "identite")
        return [identite.entrepreneur] if identite and identite.entrepreneur else []
    return composition.pouvoirs if composition else []


def map_address_rne_to_ul(address_rne):
    ul = Adresse()
    if not address_rne:
        return ul
    ul.pays = address_rne.pays
    ul.code_pays = address_rne.codePays
    ul.commune_libelle = address_rne.commune
    ul.code_postal = address_rne.codePostal
    ul.code_commune = address_rne.codeInseeCommune
    ul.libelle_voie = address_rne.voie
    ul.numero_voie = address_rne.numVoie
    ul.type_voie = address_rne.typeVoie
    ul.indice_repetition = address_rne.indiceRepetition
    ul.distribution_speciale = address_rne.distributionSpeciale
    ul.complement_adresse = address_rne.complementLocalisation
    return ul


def map_rne_activites_to_ul(activites_rne):
    activites_ul = []
    for activite_rne in activites_rne:
        try:
            a = Activite()
            a.code_category = getattr(activite_rne, "categoryCode", None)
            a.indicateur_principal = getattr(activite_rne, "indicateurPrincipal", None)
            a.indicateur_prolongement = getattr(activite_rne, "indicateurProlongement", None)
            a.date_debut = getattr(activite_rne, "dateDebut", None)
            a.forme_exercice = getattr(activite_rne, "formeExercice", None)
            a.categorisation_activite1 = getattr(activite_rne, "categorisationActivite1", None)
            a.categorisation_activite2 = getattr(activite_rne, "categorisationActivite2", None)
            a.categorisation_activite3 = getattr(activite_rne, "categorisationActivite3", None)
            a.indicateur_activitee_ape = getattr(activite_rne, "indicateurActiviteeApe", None)
            a.code_ape = getattr(activite_rne, "codeApe", None)
            a.activite_rattachee_eirl = getattr(activite_rne, "activiteRattacheeEirl", None)
            activites_ul.append(a)
        except Exception as e:
            logger.error(f"Error mapping activite: {e}")
    return activites_ul


def map_rne_etablissement_to_ul(etab_rne, est_siege=False):
    etab_ul = Etablissement()
    description = etab_rne.descriptionEtablissement

    if description:
        etab_ul.siret = description.siret
        etab_ul.nom_commercial = description.nomCommercial
        etab_ul.enseigne = description.enseigne
        etab_ul.role_pour_entreprise = getattr(description, "rolePourEntreprise", None)
        date_fermeture = getattr(description, "dateEffetFermeture", None)
        etab_ul.date_fermeture = date_fermeture
        etab_ul.etat_administratif = "C" if date_fermeture else "A"
        # Priorité à l'indicateur du JSON, sinon on utilise le paramètre est_siege
        indicateur = getattr(description, "indicateurEtablissementPrincipal", None)
        etab_ul.est_siege = indicateur if indicateur is not None else est_siege

    if etab_rne.adresse:
        etab_ul.adresse = map_address_rne_to_ul(etab_rne.adresse)

    if etab_rne.activites:
        etab_ul.activites = map_rne_activites_to_ul(etab_rne.activites)
        # activite_principale = premier formeExercice trouvé
        for act in etab_rne.activites:
            if act.formeExercice:
                etab_ul.activite_principale = act.formeExercice
                break

    return etab_ul


def map_rne_dirigeant_pp_to_ul(dirigeant_pp_rne, role_entreprise):
    d = DirigeantsPP()
    d.nom = dirigeant_pp_rne.nom
    d.nom_usage = dirigeant_pp_rne.nomUsage
    d.prenoms = " ".join(dirigeant_pp_rne.prenoms) if isinstance(dirigeant_pp_rne.prenoms, list) else dirigeant_pp_rne.prenoms
    d.genre = dirigeant_pp_rne.genre
    d.date_de_naissance = dirigeant_pp_rne.dateDeNaissance
    d.role = role_entreprise
    d.nationalite = dirigeant_pp_rne.nationalite
    d.situation_matrimoniale = dirigeant_pp_rne.situationMatrimoniale
    return d


def map_rne_dirigeant_pm_to_ul(dirigeant_pm_rne):
    d = DirigeantsPM()
    d.siren = dirigeant_pm_rne.siren.replace(" ", "") if dirigeant_pm_rne.siren else None
    d.denomination = dirigeant_pm_rne.denomination
    d.role = dirigeant_pm_rne.roleEntreprise
    d.pays = dirigeant_pm_rne.pays
    d.forme_juridique = dirigeant_pm_rne.formeJuridique
    return d


def map_dirigeants_rne_to_ul(dirigeants_rne):
    list_dirigeants = []
    for dirigeant in dirigeants_rne:
        if hasattr(dirigeant, "typeDePersonne"):
            if dirigeant.typeDePersonne == "INDIVIDU":
                list_dirigeants.append(
                    map_rne_dirigeant_pp_to_ul(
                        dirigeant.individu.descriptionPersonne, dirigeant.roleEntreprise
                    )
                )
            elif dirigeant.typeDePersonne == "ENTREPRISE":
                list_dirigeants.append(map_rne_dirigeant_pm_to_ul(dirigeant.entreprise))
        else:
            list_dirigeants.append(
                map_rne_dirigeant_pp_to_ul(dirigeant.descriptionPersonne, None)
            )
    return list_dirigeants


def map_rne_company_to_ul(rne_company, unite_legale):
    unite_legale.siren = rne_company.siren
    unite_legale.date_mise_a_jour_rne = rne_company.updatedAt
    unite_legale.statut_diffusion = rne_company.formality.diffusionINSEE
    unite_legale.nature_juridique = rne_company.formality.formeJuridique or (
        rne_company.formality.content.natureCreation.formeJuridique
        if rne_company.formality.content.natureCreation else None
    )
    unite_legale.nature_entreprise = (
        rne_company.formality.content.formeExerciceActivitePrincipale
    )

    # date_creation
    date_str = rne_company.formality.content.natureCreation.dateCreation if rne_company.formality.content.natureCreation else None
    unite_legale.date_creation = rne_company.createdAt or (
        datetime.fromisoformat(date_str) if date_str else None
    )

    # etat_administratif
    cessation = rne_company.formality.content.natureCessationEntreprise
    unite_legale.etat_administratif = (
        "C" if cessation and getattr(cessation, "dateRadiation", None) else "A"
    )

    # immatriculation
    detail_cessation = get_detail_cessation(rne_company)
    if detail_cessation:
        unite_legale.immatriculation.date_radiation = getattr(detail_cessation, "dateRadiation", None)

    identite_entr = get_identite_entreprise(rne_company)
    if identite_entr:
        unite_legale.denomination = identite_entr.denomination
        unite_legale.nom_commercial = identite_entr.nomCommercial
        unite_legale.tranche_effectif_salarie = identite_entr.effectifSalarie
        unite_legale.activite_principale = identite_entr.codeApe
        unite_legale.immatriculation.indicateur_associe_unique = identite_entr.indicateurAssocieUnique
        unite_legale.immatriculation.date_debut_activite = identite_entr.dateDebutActiv
        date_creation_str = rne_company.formality.content.natureCreation.dateCreation if rne_company.formality.content.natureCreation else None
        unite_legale.immatriculation.date_immatriculation = date_creation_str or identite_entr.dateImmat

    identite_descr = get_identite_description(rne_company)
    if identite_descr:
        unite_legale.immatriculation.capital_social = identite_descr.montantCapital
        unite_legale.immatriculation.date_cloture_exercice = identite_descr.dateClotureExerciceSocial
        unite_legale.immatriculation.capital_variable = identite_descr.capitalVariable
        unite_legale.immatriculation.devise_capital = identite_descr.deviseCapital
        unite_legale.immatriculation.duree_personne_morale = identite_descr.duree

    # adresse UL
    adresse_entreprise = get_value(rne_company, "adresseEntreprise")
    if adresse_entreprise and adresse_entreprise.adresse:
        unite_legale.adresse = map_address_rne_to_ul(adresse_entreprise.adresse)

    # dirigeants
    dirigeants_rne = get_dirigeants(rne_company)
    unite_legale.dirigeants = map_dirigeants_rne_to_ul(dirigeants_rne)

    # nom/prenom personne physique
    if rne_company._is_personne_physique() and unite_legale.dirigeants:
        d = unite_legale.dirigeants[0]
        unite_legale.nom = d.nom
        unite_legale.nom_usage = d.nom_usage
        unite_legale.prenom = d.prenoms

    # etablissements (siege + autres, table unifiée)
    unite_legale.etablissements = []
    siege_rne = get_value(rne_company, "etablissementPrincipal", default=None)
    if siege_rne:
        unite_legale.etablissements.append(
            map_rne_etablissement_to_ul(siege_rne, est_siege=True)
        )
    autres_rne = get_value(rne_company, "autresEtablissements", default=[])
    if autres_rne:
        for etab_rne in autres_rne:
            unite_legale.etablissements.append(
                map_rne_etablissement_to_ul(etab_rne, est_siege=False)
            )

    return unite_legale


# ==============================================================================
# ACTION
# ==============================================================================

def customfunc(event):
    logger.info("Début insertion RNE...")

    bucket = connect("data_store/rne-stock-short")
    cn = connect("dwh/rne_public/")

    # Vidage des tables
    tables = ["unite_legale2", "immatriculation2", "dirigeant_pp2", "dirigeant_pm2", "etablissement2", "activite2"]
    for table in tables:
        try:
            cn.query(f"DELETE FROM {table}")
            logger.info(f"🗑️ Table {table} vidée")
        except Exception as e:
            logger.warning(f"⚠️ Impossible de vider {table} : {e}")

    # Lister tous les fichiers JSON du bucket
    files = [f for f in bucket.list_filename(recursive=True) if f.endswith(".json")]
    logger.info(f"Fichiers à traiter : {files}")

    for fichier in files:
        local_path = f"/tmp/{fichier}"
        logger.info(f"Traitement de {fichier}...")
        bucket.fget(fichier, local_path)

        with open(local_path, "r", encoding="utf-8") as f:
            records = json.loads(f.read())

        rows_ul, rows_immat, rows_pp, rows_pm, rows_etablissement, rows_activite = [], [], [], [], [], []
        errors = 0

        for record in records:
            siren = record.get("formality", {}).get("siren", "UNKNOWN")
            try:
                rne_company = RNECompany.model_validate(record)
                ul = map_rne_company_to_ul(rne_company, UniteLegale())

                # unite_legale
                rows_ul.append({
                    "siren": ul.siren,
                    "denomination": ul.denomination,
                    "nom": ul.nom,
                    "nom_usage": ul.nom_usage,
                    "prenom": ul.prenom,
                    "nom_commercial": ul.nom_commercial,
                    "activite_principale": ul.activite_principale,
                    "nature_juridique": ul.nature_juridique,
                    "etat_administratif": ul.etat_administratif,
                    "nature_entreprise": ul.nature_entreprise,
                    "statut_diffusion": ul.statut_diffusion,
                    "tranche_effectif_salarie": ul.tranche_effectif_salarie,
                    "date_creation": str(ul.date_creation) if ul.date_creation else None,
                    "date_mise_a_jour_rne": str(ul.date_mise_a_jour_rne) if ul.date_mise_a_jour_rne else None,
                })

                # immatriculation
                if ul.immatriculation:
                    rows_immat.append({
                        "siren": ul.siren,
                        "date_immatriculation": str(ul.immatriculation.date_immatriculation) if ul.immatriculation.date_immatriculation else None,
                        "date_radiation": str(ul.immatriculation.date_radiation) if ul.immatriculation.date_radiation else None,
                        "indicateur_associe_unique": str(ul.immatriculation.indicateur_associe_unique),
                        "capital_social": ul.immatriculation.capital_social,
                        "date_cloture_exercice": ul.immatriculation.date_cloture_exercice,
                        "nature_entreprise": ul.immatriculation.nature_entreprise,
                        "date_debut_activite": ul.immatriculation.date_debut_activite,
                        "capital_variable": str(ul.immatriculation.capital_variable),
                        "devise_capital": ul.immatriculation.devise_capital,
                        "duree_personne_morale": str(ul.immatriculation.duree_personne_morale),
                        "date_fin_existence": str(ul.immatriculation.date_fin_existence) if ul.immatriculation.date_fin_existence else None,
                        "date_mise_a_jour_rne": str(ul.date_mise_a_jour_rne) if ul.date_mise_a_jour_rne else None,
                    })

                # dirigeants
                pp_list, pm_list = ul.get_dirigeants_list()
                for d in pp_list:
                    rows_pp.append({
                        "siren": ul.siren,
                        "nom": d.nom,
                        "nom_usage": d.nom_usage,
                        "prenoms": d.prenoms,
                        "genre": d.genre,
                        "date_de_naissance": d.date_de_naissance,
                        "role": d.role,
                        "nationalite": d.nationalite,
                        "situation_matrimoniale": d.situation_matrimoniale,
                        "date_mise_a_jour_rne": str(ul.date_mise_a_jour_rne) if ul.date_mise_a_jour_rne else None,
                    })
                for d in pm_list:
                    rows_pm.append({
                        "siren": ul.siren,
                        "siren_dirigeant": d.siren,
                        "denomination": d.denomination,
                        "role": d.role,
                        "pays": d.pays,
                        "forme_juridique": d.forme_juridique,
                        "date_mise_a_jour_rne": str(ul.date_mise_a_jour_rne) if ul.date_mise_a_jour_rne else None,
                    })

                # etablissements (siege + autres) + activites
                if ul.etablissements:
                    for etab in ul.etablissements:
                        rows_etablissement.append({
                            "siren": ul.siren,
                            "siret": etab.siret,
                            "enseigne": etab.enseigne,
                            "nom_commercial": etab.nom_commercial,
                            "est_siege": etab.est_siege,
                            "role_pour_entreprise": etab.role_pour_entreprise,
                            "date_fermeture": str(etab.date_fermeture) if etab.date_fermeture else None,
                            "etat_administratif": etab.etat_administratif,
                            "activite_principale": etab.activite_principale,
                            "pays": etab.adresse.pays if etab.adresse else None,
                            "code_pays": etab.adresse.code_pays if etab.adresse else None,
                            "commune_libelle": etab.adresse.commune_libelle if etab.adresse else None,
                            "code_postal": etab.adresse.code_postal if etab.adresse else None,
                            "code_commune": etab.adresse.code_commune if etab.adresse else None,
                            "libelle_voie": etab.adresse.libelle_voie if etab.adresse else None,
                            "numero_voie": etab.adresse.numero_voie if etab.adresse else None,
                            "type_voie": etab.adresse.type_voie if etab.adresse else None,
                            "indice_repetition": etab.adresse.indice_repetition if etab.adresse else None,
                            "complement_adresse": etab.adresse.complement_adresse if etab.adresse else None,
                            "distribution_speciale": etab.adresse.distribution_speciale if etab.adresse else None,
                            "date_mise_a_jour_rne": str(ul.date_mise_a_jour_rne) if ul.date_mise_a_jour_rne else None,
                        })
                        if etab.activites:
                            for activite in etab.activites:
                                rows_activite.append({
                                    "siren": ul.siren,
                                    "siret": etab.siret,
                                    "code_category": activite.code_category,
                                    "indicateur_principal": activite.indicateur_principal,
                                    "indicateur_prolongement": activite.indicateur_prolongement,
                                    "date_debut": str(activite.date_debut) if activite.date_debut else None,
                                    "forme_exercice": activite.forme_exercice,
                                    "categorisation_activite1": activite.categorisation_activite1,
                                    "categorisation_activite2": activite.categorisation_activite2,
                                    "categorisation_activite3": activite.categorisation_activite3,
                                    "indicateur_activitee_ape": activite.indicateur_activitee_ape,
                                    "code_ape": activite.code_ape,
                                    "activite_rattachee_eirl": activite.activite_rattachee_eirl,
                                    "date_mise_a_jour_rne": str(ul.date_mise_a_jour_rne) if ul.date_mise_a_jour_rne else None,
                                })

            except Exception as e:
                logger.error(f"❌ SIREN {siren} : {e}")
                errors += 1

        # Insertion par table
        for table, rows in [
            ("unite_legale2", rows_ul),
            ("immatriculation2", rows_immat),
            ("dirigeant_pp2", rows_pp),
            ("dirigeant_pm2", rows_pm),
            ("etablissement2", rows_etablissement),
            ("activite2", rows_activite),
        ]:
            if rows:
                df = pd.DataFrame(rows)
                stats = bulk_insert(cn, table, df)
                logger.info(f"✅ {table} : {len(df)} lignes insérées — {stats}")

        logger.info(f"Fichier {fichier} terminé — {errors} erreurs")

    del cn
    del bucket
    logger.info("Pipeline terminé !")