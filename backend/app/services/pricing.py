import math
from dataclasses import dataclass

from app.schemas import (
    CalculMeubleResult,
    PieceDebitOut,
    QuincaillerieLigneOut,
    TypeMeubleLiteral,
)


@dataclass(frozen=True)
class PanneauSpec:
    designation: str
    couleur: str
    longueur_mm: int
    largeur_mm: int
    prix_panneau_tnd: float
    marge_perte_pct: float
    longueur_rouleau_ml: float
    prix_rouleau_tnd: float
    surplus_chant_mm: float
    marge_perte_chant_pct: float

    @property
    def surface_m2(self) -> float:
        return (self.longueur_mm * self.largeur_mm) / 1_000_000.0

    @property
    def prix_m2_tnd(self) -> float:
        surf = self.surface_m2
        return (self.prix_panneau_tnd / surf) if surf > 0 else 0.0

    @property
    def prix_chant_ml_tnd(self) -> float:
        return (
            self.prix_rouleau_tnd / self.longueur_rouleau_ml
            if self.longueur_rouleau_ml > 0
            else 0.0
        )


@dataclass(frozen=True)
class QuincaillerieRef:
    designation: str
    ref: str
    code_promodar: str
    prix_ht_tnd: float


@dataclass(frozen=True)
class FacadeSpec:
    type_nom: str
    couleur_nom: str
    prix_m2_tnd: float
    supplement_couleur_m2_tnd: float = 0.0
    marge_perte_pct: float = 5.0


def _round3(val: float) -> float:
    return round(val + 1e-12, 3)


def _round4(val: float) -> float:
    return round(val + 1e-12, 4)


def compute_recommended_hinges(hauteur_mm: int, qte_portes: int) -> int:
    """Calcule le nombre de charnières conseillé selon la hauteur et le nombre de portes."""
    if qte_portes <= 0:
        return 0
    if hauteur_mm >= 2000:
        par_porte = 4
    elif hauteur_mm >= 1300:
        par_porte = 3
    else:
        par_porte = 2
    return par_porte * qte_portes


def generate_caisson_pieces(
    largeur_mm: int,
    hauteur_mm: int,
    profondeur_mm: int,
    qte_etageres: int,
    qte_tiroirs: int,
    type_meuble: TypeMeubleLiteral,
    retrait_etagere_mm: int = 0,
) -> list[dict]:
    """
    Génère la liste de débit du caisson en reproduisant la structure Excel (BASE GENE / sauverg).
    - meuble_bas : 2 côtés + 1 bas + 2 bandes D 10 (100mm) + étagères + tiroirs éventuels.
    - meuble_haut / dressing / colonne : 2 côtés + 1 bas + 1 haut plein + étagères + tiroirs éventuels.
    """
    pieces: list[dict] = [
        {
            "designation": "Côté caisson",
            "longueur_mm": hauteur_mm,
            "largeur_mm": profondeur_mm,
            "quantite": 2,
            "chant_long": 2,
            "chant_larg": 0,
        },
        {
            "designation": "Bas caisson",
            "longueur_mm": largeur_mm,
            "largeur_mm": profondeur_mm,
            "quantite": 1,
            "chant_long": 2,
            "chant_larg": 2,
        },
    ]

    if type_meuble == "meuble_bas":
        pieces.append(
            {
                "designation": "Bande D 10 (traverse haut)",
                "longueur_mm": largeur_mm,
                "largeur_mm": 100,
                "quantite": 2,
                "chant_long": 2,
                "chant_larg": 0,
            }
        )
    else:
        pieces.append(
            {
                "designation": "Haut caisson",
                "longueur_mm": largeur_mm,
                "largeur_mm": profondeur_mm,
                "quantite": 1,
                "chant_long": 2,
                "chant_larg": 2,
            }
        )

    if qte_etageres > 0:
        prof_etagere = max(50, profondeur_mm - retrait_etagere_mm)
        pieces.append(
            {
                "designation": "Étagère",
                "longueur_mm": largeur_mm,
                "largeur_mm": prof_etagere,
                "quantite": qte_etageres,
                "chant_long": 2,
                "chant_larg": 2,
            }
        )

    if qte_tiroirs > 0:
        prof_tiroir = max(250, profondeur_mm - 50)
        larg_int_tiroir = max(150, largeur_mm - 60)
        hauteur_tiroir = 150
        pieces.extend(
            [
                {
                    "designation": "Côtés tiroir",
                    "longueur_mm": prof_tiroir,
                    "largeur_mm": hauteur_tiroir,
                    "quantite": 2 * qte_tiroirs,
                    "chant_long": 1,
                    "chant_larg": 0,
                },
                {
                    "designation": "Devant / Dos interne tiroir",
                    "longueur_mm": larg_int_tiroir,
                    "largeur_mm": hauteur_tiroir,
                    "quantite": 2 * qte_tiroirs,
                    "chant_long": 1,
                    "chant_larg": 0,
                },
                {
                    "designation": "Fond tiroir",
                    "longueur_mm": larg_int_tiroir,
                    "largeur_mm": prof_tiroir,
                    "quantite": qte_tiroirs,
                    "chant_long": 0,
                    "chant_larg": 0,
                },
            ]
        )

    return pieces


def calculate_furniture_quote(
    *,
    panneau: PanneauSpec,
    nom_meuble: str,
    type_meuble: TypeMeubleLiteral,
    largeur_mm: int,
    hauteur_mm: int,
    profondeur_mm: int,
    qte_tiroirs: int,
    qte_etageres: int,
    qte_portes: int,
    quantite: int,
    marge_commerciale_pct: float,
    charniere: QuincaillerieRef | None = None,
    nb_charnieres: int | None = None,
    coulisse: QuincaillerieRef | None = None,
    facade: FacadeSpec | None = None,
    standard_hardware: dict[str, QuincaillerieRef] | None = None,
    avec_blumotion: bool = False,
    avec_tip_on: bool = False,
    retrait_etagere_mm: int = 0,
) -> CalculMeubleResult:
    """
    Moteur de calcul complet reproduisant les formules Excel BASE GENE / sauverg / acce,
    augmenté du calcul façade automatique, des tiroirs et du prix de vente HT.
    """
    prix_m2 = panneau.prix_m2_tnd
    prix_ml = panneau.prix_chant_ml_tnd
    raw_pieces = generate_caisson_pieces(
        largeur_mm=largeur_mm,
        hauteur_mm=hauteur_mm,
        profondeur_mm=profondeur_mm,
        qte_etageres=qte_etageres,
        qte_tiroirs=qte_tiroirs,
        type_meuble=type_meuble,
        retrait_etagere_mm=retrait_etagere_mm,
    )

    pieces_out: list[PieceDebitOut] = []
    surface_nette = 0.0
    cout_matiere_net = 0.0
    ml_chant_net = 0.0
    cout_chant_net = 0.0

    for p in raw_pieces:
        qt = p["quantite"]
        l_mm = p["longueur_mm"]
        w_mm = p["largeur_mm"]
        c_l = p["chant_long"]
        c_w = p["chant_larg"]

        surf = (l_mm * w_mm * qt) / 1_000_000.0
        c_mat = surf * prix_m2
        ml = (
            ((l_mm + panneau.surplus_chant_mm) * c_l if c_l > 0 else 0.0)
            + ((w_mm + panneau.surplus_chant_mm) * c_w if c_w > 0 else 0.0)
        ) * qt / 1000.0
        c_ch = ml * prix_ml

        surface_nette += surf
        cout_matiere_net += c_mat
        ml_chant_net += ml
        cout_chant_net += c_ch

        pieces_out.append(
            PieceDebitOut(
                designation=p["designation"],
                longueur_mm=l_mm,
                largeur_mm=w_mm,
                quantite=qt,
                chant_long=c_l,
                chant_larg=c_w,
                surface_m2=_round4(surf),
                cout_matiere_tnd=_round3(c_mat),
                ml_chant=_round4(ml),
                cout_chant_tnd=_round3(c_ch),
                cout_total_tnd=_round3(c_mat + c_ch),
            )
        )

    facteur_panneau = 1.0 + (panneau.marge_perte_pct / 100.0)
    facteur_chant = 1.0 + (panneau.marge_perte_chant_pct / 100.0)

    surface_majoree = surface_nette * facteur_panneau
    cout_matiere_majore = cout_matiere_net * facteur_panneau
    ml_chant_majore = ml_chant_net * facteur_chant
    cout_chant_majore = cout_chant_net * facteur_chant
    cout_caisson = cout_matiere_majore + cout_chant_majore

    # --- Quincaillerie ---
    hw = standard_hardware or {}
    quincaillerie_lignes: list[QuincaillerieLigneOut] = []

    def add_hw(item: QuincaillerieRef | None, qt: int) -> None:
        if item is None or qt <= 0 or item.prix_ht_tnd <= 0 and item.designation.upper() == "SANS":
            return
        total = item.prix_ht_tnd * qt
        quincaillerie_lignes.append(
            QuincaillerieLigneOut(
                designation=item.designation,
                ref=item.ref,
                code_promodar=item.code_promodar,
                prix_unitaire_tnd=_round3(item.prix_ht_tnd),
                quantite=qt,
                prix_total_tnd=_round3(total),
            )
        )

    # Quincaillerie standard de montage caisson (identique BASE GENE)
    add_hw(hw.get("tourillon"), 20)
    add_hw(hw.get("vis_assemblage"), 16)
    if qte_etageres > 0:
        add_hw(hw.get("support_etagere"), 4 * qte_etageres)
    if type_meuble == "meuble_bas":
        add_hw(hw.get("pied_15cm"), 4)
        add_hw(hw.get("base_pied"), 4)
    elif type_meuble == "meuble_haut":
        add_hw(hw.get("attache_element"), 1)

    # Charnières + Embase
    nb_charn_final = (
        nb_charnieres
        if nb_charnieres is not None
        else compute_recommended_hinges(hauteur_mm, qte_portes)
    )
    if charniere and charniere.designation.upper() != "SANS" and nb_charn_final > 0:
        add_hw(charniere, nb_charn_final)
        add_hw(hw.get("embase"), nb_charn_final)
        if avec_blumotion:
            add_hw(hw.get("blumotion"), nb_charn_final)
        if avec_tip_on:
            add_hw(hw.get("tip_on"), qte_portes or 1)

    # Coulisses de tiroirs
    if qte_tiroirs > 0 and coulisse:
        add_hw(coulisse, qte_tiroirs)

    cout_quincaillerie = sum(line.prix_total_tnd for line in quincaillerie_lignes)

    # --- Façade (prend automatiquement largeur & hauteur du meuble) ---
    surface_facade_m2 = 0.0
    cout_facade = 0.0
    if facade and (qte_portes > 0 or qte_tiroirs > 0):
        surface_facade_m2 = (largeur_mm * hauteur_mm) / 1_000_000.0
        prix_facade_m2 = facade.prix_m2_tnd + facade.supplement_couleur_m2_tnd
        cout_facade = surface_facade_m2 * prix_facade_m2 * (1.0 + facade.marge_perte_pct / 100.0)

    cout_revient_unitaire = cout_caisson + cout_quincaillerie + cout_facade
    prix_vente_unitaire_ht = cout_revient_unitaire * (1.0 + marge_commerciale_pct / 100.0)
    total_ligne_ht = _round3(prix_vente_unitaire_ht) * quantite

    # Estimation en panneaux & rouleaux entiers (sauverg ligne 20)
    surf_tot_cmd = surface_majoree * quantite
    ml_tot_cmd = ml_chant_majore * quantite
    panneaux_entiers = (
        math.ceil(surf_tot_cmd / panneau.surface_m2) if panneau.surface_m2 > 0 else 0
    )
    rouleaux_entiers = (
        math.ceil(ml_tot_cmd / panneau.longueur_rouleau_ml)
        if panneau.longueur_rouleau_ml > 0
        else 0
    )

    # Désignation commerciale complète pour le Bon de Commande
    parts_desc = [
        f"{nom_meuble} ({largeur_mm}×{hauteur_mm}×{profondeur_mm} mm)",
        f"Caisson {panneau.designation} {panneau.couleur} ({panneau.longueur_mm}×{panneau.largeur_mm})",
    ]
    if facade:
        parts_desc.append(f"Façade {facade.type_nom} {facade.couleur_nom}")
    if qte_portes > 0:
        parts_desc.append(f"{qte_portes} porte(s)")
    if qte_tiroirs > 0:
        parts_desc.append(f"{qte_tiroirs} tiroir(s)")
    if qte_etageres > 0:
        parts_desc.append(f"{qte_etageres} étagère(s)")
    if charniere and charniere.designation.upper() != "SANS" and nb_charn_final > 0:
        parts_desc.append(f"Charnière {charniere.ref or charniere.designation}")

    return CalculMeubleResult(
        designation_generee=", ".join(parts_desc),
        pieces_debit=pieces_out,
        surface_nette_m2=_round4(surface_nette),
        surface_majoree_m2=_round4(surface_majoree),
        ml_chant_net=_round4(ml_chant_net),
        ml_chant_majore=_round4(ml_chant_majore),
        cout_matiere_net_tnd=_round3(cout_matiere_net),
        cout_matiere_majore_tnd=_round3(cout_matiere_majore),
        cout_chant_net_tnd=_round3(cout_chant_net),
        cout_chant_majore_tnd=_round3(cout_chant_majore),
        cout_caisson_tnd=_round3(cout_caisson),
        quincaillerie_lignes=quincaillerie_lignes,
        cout_quincaillerie_tnd=_round3(cout_quincaillerie),
        nb_charnieres_utilise=nb_charn_final,
        surface_facade_m2=_round4(surface_facade_m2),
        cout_facade_tnd=_round3(cout_facade),
        cout_revient_unitaire_tnd=_round3(cout_revient_unitaire),
        marge_commerciale_pct=marge_commerciale_pct,
        prix_vente_unitaire_ht_tnd=_round3(prix_vente_unitaire_ht),
        total_ligne_ht_tnd=_round3(total_ligne_ht),
        panneaux_entiers_estimes=panneaux_entiers,
        rouleaux_entiers_estimes=rouleaux_entiers,
    )


# --- Conversion montant TND en toutes lettres (Dinars & Millimes) ---
_UNITS = [
    "",
    "un",
    "deux",
    "trois",
    "quatre",
    "cinq",
    "six",
    "sept",
    "huit",
    "neuf",
    "dix",
    "onze",
    "douze",
    "treize",
    "quatorze",
    "quinze",
    "seize",
    "dix-sept",
    "dix-huit",
    "dix-neuf",
]

_TENS = [
    "",
    "dix",
    "vingt",
    "trente",
    "quarante",
    "cinquante",
    "soixante",
    "soixante-dix",
    "quatre-vingt",
    "quatre-vingt-dix",
]


def _under_100(n: int) -> str:
    if n < 20:
        return _UNITS[n]
    tens, unit = divmod(n, 10)
    if tens in (7, 9):
        base = _TENS[tens - 1]
        rem = 10 + unit
        if tens == 7 and unit == 1:
            return f"{base} et onze"
        return f"{base}-{_UNITS[rem]}"
    if unit == 0:
        return "quatre-vingts" if tens == 8 else _TENS[tens]
    if unit == 1 and tens != 8:
        return f"{_TENS[tens]} et un"
    return f"{_TENS[tens]}-{_UNITS[unit]}"


def _under_1000(n: int) -> str:
    if n < 100:
        return _under_100(n)
    hundreds, rem = divmod(n, 100)
    if hundreds == 1:
        prefix = "cent"
    else:
        prefix = f"{_UNITS[hundreds]} cents" if rem == 0 else f"{_UNITS[hundreds]} cent"
    return prefix if rem == 0 else f"{prefix} {_under_100(rem)}"


def int_to_french(n: int) -> str:
    if n == 0:
        return "zéro"
    parts: list[str] = []
    millions, rem = divmod(n, 1_000_000)
    thousands, units = divmod(rem, 1000)
    if millions:
        parts.append("un million" if millions == 1 else f"{_under_1000(millions)} millions")
    if thousands:
        parts.append("mille" if thousands == 1 else f"{_under_1000(thousands)} mille")
    if units:
        parts.append(_under_1000(units))
    return " ".join(parts)


def tnd_to_french_words(amount: float) -> str:
    """Convertit un montant TND (3 décimales) en toutes lettres (Dinars et Millimes)."""
    millimes_total = round(max(0.0, amount) * 1000)
    dinars, millimes = divmod(millimes_total, 1000)
    dinar_label = "Dinar" if dinars <= 1 else "Dinars"
    dinars_str = f"{int_to_french(dinars).capitalize()} {dinar_label}"
    if millimes == 0:
        return dinars_str
    millime_label = "Millime" if millimes == 1 else "Millimes"
    return f"{dinars_str} et {int_to_french(millimes)} {millime_label}"
