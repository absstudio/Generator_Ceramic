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
import random
import sys
from collections import defaultdict
from typing import DefaultDict, Iterable, List, Optional, Sequence, Tuple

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
        """
        self.names = set(existing_names) if existing_names else set(EXISTING_NAMES)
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

    def _generate_candidate(self, min_length: int, max_length: int) -> str:
        """Produit un candidat de nom (peut être invalide, sera filtré)."""
        target_length = self.rng.randint(min_length, max_length)
        # Budget d'étapes pour garantir la terminaison de la boucle
        for _ in range(target_length * 4):
            if len(self._current) >= target_length:
                break
            current = self._current[-1]
            if current not in self.transitions:
                break
            choices = list(self.transitions[current].keys())
            weights = list(self.transitions[current].values())
            self._current += self.rng.choices(choices, weights=weights)[0]
        return self._current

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

    def generate_name(
        self, min_length: int = 4, max_length: int = 7
    ) -> str:
        """Génère un nouveau nom unique avec une longueur variable.

        Args:
            min_length: longueur minimale du nom généré.
            max_length: longueur maximale du nom généré.

        Raises:
            ValueError: si min_length > max_length.
            RuntimeError: si aucun nom valide n'a pu être produit.
        """
        if min_length > max_length:
            raise ValueError("min_length ne peut pas dépasser max_length")

        for _ in range(MAX_ATTEMPTS):
            self._current = self.rng.choice(sorted({n[0] for n in self.names}))
            name = self._generate_candidate(min_length, max_length).upper()
            if self._is_valid(name, min_length, max_length) and not self._too_similar(name):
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

    def generate_multiple_names(self, count: int = 5) -> List[Tuple[str, str]]:
        """Génère plusieurs noms uniques avec leurs significations.

        Args:
            count: nombre de suggestions à produire.

        Returns:
            Une liste de tuples (nom, description).
        """
        suggestions: List[Tuple[str, str]] = []
        for _ in range(count):
            name = self.generate_name()
            suggestions.append((name, self.generate_meaning()))
        return suggestions


def suggest_names(
    count: int = 5, seed: Optional[int] = None
) -> List[Tuple[str, str]]:
    """Fonction principale pour suggérer de nouveaux noms.

    Args:
        count: nombre de suggestions.
        seed: graine aléatoire optionnelle (reproductibilité).

    Returns:
        Une liste de tuples (nom, description).
    """
    generator = TileNameGenerator(seed=seed)
    return generator.generate_multiple_names(count)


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
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Point d'entrée en ligne de commande."""
    args = _build_parser().parse_args(argv)

    generator = TileNameGenerator(seed=args.seed)

    print("\nCATALOGUE DE CARREAUX CÉRAMIQUES")
    print("=" * 80)
    print(f"{'NOM':<12} | DESCRIPTION")
    print("-" * 80)

    for name, description in generator.generate_multiple_names(args.count):
        print(f"{name:<12} | {description}")

    print("=" * 80)
    return 0


if __name__ == "__main__":
    sys.exit(main())
