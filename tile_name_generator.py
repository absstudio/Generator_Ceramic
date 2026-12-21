# -*- coding: utf-8 -*-
"""Générateur de noms de carreaux céramiques.

Génère des noms de produits plausibles à partir du catalogue existant
via une chaîne de Markov sur les caractères, accompagnés d'une
description conceptuelle marketing en français.

Utilisation en ligne de commande :
    python tile_name_generator.py --count 10
    python tile_name_generator.py --count 5 --min-length 5 --max-length 8 --seed 42

Utilisation comme bibliothèque :
    from tile_name_generator import suggest_names
    suggestions = suggest_names(5)   # [(nom, description), ...]
"""

from __future__ import annotations

import argparse
import os
import random
import sys
import textwrap
from collections import defaultdict
from typing import DefaultDict, Iterable, List, NamedTuple, Optional, Sequence

__version__ = "1.2.0"

__all__ = [
    "EXISTING_NAMES",
    "THEMES",
    "Suggestion",
    "TileNameGenerator",
    "suggest_names",
]

# Liste des noms existants (sans doublon)
EXISTING_NAMES: List[str] = [
    "ARTIC", "ROYAL", "CASTLE", "ROCA", "FAÇADE", "TERRANGA", "AZAR",
    "ARDOISE", "SHERPA", "SAFRAN", "PLATINE", "FUJI", "TIGER",
    "TRAVARTINO", "ASTON", "DYNAMIC", "ELECTRA", "FLASH", "HOGGAR",
    "MIRAGE", "PLAYA", "SINA MARFIL", "STREET", "TECHNO", "VENUS",
    "VINTAGE", "VOYAGE", "ARAR", "BLACKOS", "BREAKING", "CAMEL",
    "COSTA", "DUNE", "ERUPTION",
]

# Thèmes pour les significations
THEMES = {
    "style": [
        "Collection inspirée des palais méditerranéens",
        "Série évoquant la pureté du design scandinave",
        "Gamme rappelant les riads marocains",
        "Collection inspirée des lofts new-yorkais",
        "Série évoquant le charme des villas italiennes",
        "Gamme inspirée des ryokans japonais",
        "Collection rappelant l'élégance parisienne",
        "Série évoquant la chaleur des maisons provençales",
    ],
    "ambiance": [
        "pour une ambiance chaleureuse et accueillante",
        "créant une atmosphère zen et épurée",
        "apportant une touche de luxe contemporain",
        "pour un style industriel raffiné",
        "offrant une élégance intemporelle",
        "créant un espace moderne et lumineux",
        "pour une ambiance naturelle et authentique",
        "apportant caractère et personnalité",
    ],
    "inspiration": [
        "Inspiré des motifs traditionnels revisités",
        "Né d'un mélange entre tradition et modernité",
        "Puisant son inspiration dans l'art déco",
        "Réinterprétant les codes du design industriel",
        "S'inspirant des textures naturelles",
        "Reprenant les codes de l'architecture moderne",
        "Évoquant les matières premières nobles",
        "Inspiré des tendances contemporaines",
    ],
}

# Nombre maximal de tentatives avant d'abandonner la génération d'un nom
MAX_ATTEMPTS = 5000


class Suggestion(NamedTuple):
    """Une suggestion de nom de carreau et sa description marketing."""
    name: str
    description: str


def _levenshtein(a: str, b: str) -> int:
    """Distance de Levenshtein (édition) entre deux chaînes."""
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(
                previous[j] + 1,        # suppression
                current[j - 1] + 1,     # insertion
                previous[j - 1] + (ca != cb),  # substitution
            ))
        previous = current
    return previous[-1]


def _validate_lengths(min_length: int, max_length: int) -> None:
    """Valide la plage de longueur demandée (fail fast).

    Raises:
        ValueError: si la plage est invalide.
    """
    if min_length < 1 or max_length < 1:
        raise ValueError(
            f"Les longueurs doivent être positives "
            f"(min_length={min_length}, max_length={max_length})."
        )
    if min_length > max_length:
        raise ValueError(
            f"min_length ({min_length}) ne peut pas dépasser "
            f"max_length ({max_length})."
        )


class TileNameGenerator:
    """Générateur de noms basé sur une chaîne de Markov de caractères."""

    def __init__(
        self,
        existing_names: Optional[Iterable[str]] = None,
        seed: Optional[int] = None,
    ) -> None:
        """
        Args:
            existing_names: noms de référence (catalogue existant).
                            Par défaut, utilise EXISTING_NAMES.
            seed: graine aléatoire pour des résultats reproductibles.

        Raises:
            ValueError: si le catalogue fourni est vide.
        """
        if existing_names is None:
            self.names = set(EXISTING_NAMES)
        else:
            self.names = set(existing_names)
        if not self.names:
            raise ValueError(
                "Le catalogue de référence ne peut pas être vide : "
                "fournissez au moins un nom existant."
            )
        self.rng = random.Random(seed)
        self._build_markov_chain()

    def _build_markov_chain(self) -> None:
        """Construit les transitions de caractères depuis le catalogue."""
        self.transitions: DefaultDict[str, DefaultDict[str, int]] = defaultdict(
            lambda: defaultdict(int)
        )
        for name in self.names:
            for current, next_char in zip(name, name[1:]):
                self.transitions[current][next_char] += 1

    def _generate_candidate(self, name: str, min_length: int, max_length: int) -> str:
        """Produit un candidat de nom (peut être invalide, sera filtré)."""
        target_length = self.rng.randint(min_length, max_length)
        # Budget d'étapes pour garantir la terminaison de la boucle
        for _ in range(target_length * 4):
            if len(name) >= target_length:
                break
            current = name[-1]
            if current not in self.transitions:
                break
            choices = list(self.transitions[current].keys())
            weights = list(self.transitions[current].values())
            name += self.rng.choices(choices, weights=weights)[0]
        return name

    def _is_valid(self, name: str, min_length: int, max_length: int) -> bool:
        """Vérifie qu'un candidat respecte les critères du catalogue."""
        return (
            min_length <= len(name) <= max_length
            and name not in self.names
            and " " not in name
            and name.isalpha()
        )

    def _too_similar(self, name: str) -> bool:
        """Rejette les noms quasi identiques ou inclus dans un nom existant."""
        for existing in self.names:
            if existing in name or name in existing:
                return True
            if _levenshtein(name, existing) <= 1:
                return True
        return False

    def generate_name(self, min_length: int = 4, max_length: int = 7) -> str:
        """Génère un nouveau nom unique avec une longueur variable.

        Args:
            min_length: longueur minimale du nom généré.
            max_length: longueur maximale du nom généré.

        Raises:
            ValueError: si la plage de longueur est invalide.
            RuntimeError: si aucun nom valide n'a pu être produit.

        Returns:
            Un nom unique en majuscules.
        """
        _validate_lengths(min_length, max_length)

        for _ in range(MAX_ATTEMPTS):
            start = self.rng.choice(sorted({n[0] for n in self.names}))
            name = self._generate_candidate(start, min_length, max_length).upper()
            if self._is_valid(name, min_length, max_length) and not self._too_similar(name):
                # Mémorisé dans l'instance : garantit l'unicité entre les
                # appels successifs (generate_multiple_names notamment).
                self.names.add(name)
                return name
        raise RuntimeError(
            "Impossible de générer un nom valide : élargissez la plage "
            "de longueur ou enrichissez le catalogue de référence."
        )

    def generate_meaning(self) -> str:
        """Génère une définition conceptuelle du carreau."""
        style = self.rng.choice(THEMES["style"])
        ambiance = self.rng.choice(THEMES["ambiance"])
        inspiration = self.rng.choice(THEMES["inspiration"])
        return f"{style}. {inspiration}, {ambiance}."

    def generate_multiple_names(self, count: int = 5) -> List[Suggestion]:
        """Génère plusieurs noms uniques avec leurs significations.

        Args:
            count: nombre de suggestions à produire (>= 1).

        Raises:
            ValueError: si count est inférieur à 1.

        Returns:
            Une liste de Suggestion (nom, description).
        """
        if count < 1:
            raise ValueError(f"count doit être >= 1, reçu {count}.")
        return [
            Suggestion(name=self.generate_name(), description=self.generate_meaning())
            for _ in range(count)
        ]


def suggest_names(
    count: int = 5, seed: Optional[int] = None
) -> List[Suggestion]:
    """Fonction principale pour suggérer de nouveaux noms.

    Args:
        count: nombre de suggestions (>= 1).
        seed: graine aléatoire optionnelle (reproductibilité).

    Returns:
        Une liste de Suggestion (nom, description).
    """
    generator = TileNameGenerator(seed=seed)
    return generator.generate_multiple_names(count)


# ------------------------------------------------------------ Interface ----
# Palette 256 couleurs : terre cuite (accent), sable (noms), gris (métadonnées)
RESET = "\x1b[0m"
BOLD = "\x1b[1m"
ACCENT = "\x1b[38;5;173m"
SABLE = "\x1b[38;5;180m"
DIM = "\x1b[38;5;245m"
ERREUR = "\x1b[38;5;203m"


def _use_color(no_color: bool) -> bool:
    """Décide si la sortie peut utiliser les couleurs ANSI.

    Les couleurs sont désactivées si l'utilisateur le demande (--no-color),
    si la variable d'environnement NO_COLOR est définie, ou si la sortie
    est redirigée (fichier, pipe).
    """
    if no_color or os.environ.get("NO_COLOR"):
        return False
    if os.name == "nt":
        os.system("")  # Active l'interprétation des séquences ANSI sous Windows
    return sys.stdout.isatty()


def _render(
    suggestions: Sequence[Suggestion],
    catalogue_size: int,
    seed: Optional[int],
    color: bool,
) -> None:
    """Affiche les suggestions dans le terminal."""
    if color:
        accent, sable, dim, bold, reset = ACCENT, SABLE, DIM, BOLD, RESET
    else:
        accent = sable = dim = bold = reset = ""

    largeur = max(len(s.name) for s in suggestions)

    # En-tête : le cadre porte des informations réelles, pas de la décoration
    titre = "Générateur de carreaux céramiques"
    sous_titre = (
        f"{len(suggestions)} suggestions à partir de {catalogue_size} "
        f"noms de référence."
    )
    if seed is not None:
        sous_titre += f" Suggestions reproductibles (seed {seed})."
    lignes = textwrap.wrap(sous_titre, width=58)
    bord = max([len(titre)] + [len(ligne) for ligne in lignes]) + 4

    print(f"\n{accent}{bold}╔{'═' * bord}╗{reset}")
    print(f"{accent}{bold}║{reset}  {bold}{titre}{reset}"
          f"{' ' * (bord - len(titre) - 2)}{accent}{bold}║{reset}")
    for ligne in lignes:
        print(f"{accent}{bold}║{reset}  {dim}{ligne}{reset}"
              f"{' ' * (bord - len(ligne) - 2)}{accent}{bold}║{reset}")
    print(f"{accent}{bold}╚{'═' * bord}╝{reset}\n")

    # Tableau : noms en colonne fixe, descriptions retournées à 64 caractères
    for suggestion in suggestions:
        print(textwrap.fill(
            suggestion.description,
            width=64,
            initial_indent=f"{sable}{suggestion.name:<{largeur}}{reset}  ",
            subsequent_indent=" " * (largeur + 2),
        ))

    # Astuce contextuelle : uniquement si les résultats ne sont pas reproductibles
    if seed is None:
        print(f"\n{dim}Astuce : ajoutez --seed 42 pour retrouver "
              f"exactement ces suggestions.{reset}")


def _build_parser() -> argparse.ArgumentParser:
    """Construit l'interface en ligne de commande."""
    parser = argparse.ArgumentParser(
        description="Générateur de noms de carreaux céramiques (chaîne de Markov)."
    )
    parser.add_argument(
        "-c", "--count", type=int, default=20,
        help="nombre de suggestions à générer (défaut : 20)",
    )
    parser.add_argument(
        "--min-length", type=int, default=4,
        help="longueur minimale des noms (défaut : 4)",
    )
    parser.add_argument(
        "--max-length", type=int, default=7,
        help="longueur maximale des noms (défaut : 7)",
    )
    parser.add_argument(
        "-s", "--seed", type=int, default=None,
        help="graine aléatoire pour des résultats reproductibles",
    )
    parser.add_argument(
        "--no-color", action="store_true",
        help="désactive les couleurs (automatique si NO_COLOR est défini)",
    )
    parser.add_argument(
        "-V", "--version", action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Point d'entrée en ligne de commande.

    Returns:
        0 en cas de succès, 1 en cas d'erreur.
    """
    args = _build_parser().parse_args(argv)

    try:
        _validate_lengths(args.min_length, args.max_length)
        if args.count < 1:
            raise ValueError(f"--count doit être >= 1, reçu {args.count}.")

        generator = TileNameGenerator(seed=args.seed)
        taille_catalogue = len(generator.names)
        suggestions = generator.generate_multiple_names(args.count)
    except ValueError as error:
        if _use_color(args.no_color) and sys.stderr.isatty():
            print(f"{ERREUR}Erreur : {error}{RESET}", file=sys.stderr)
        else:
            print(f"Erreur : {error}", file=sys.stderr)
        return 1

    _render(suggestions, taille_catalogue, args.seed, _use_color(args.no_color))
    return 0


if __name__ == "__main__":
    sys.exit(main())
