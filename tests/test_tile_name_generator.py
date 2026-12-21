# -*- coding: utf-8 -*-
"""Tests du générateur de noms de carreaux céramiques.

Lancement :
    pip install -r requirements-dev.txt
    pytest
"""

import pytest

from tile_name_generator import (
    EXISTING_NAMES,
    Suggestion,
    TileNameGenerator,
    _levenshtein,
    suggest_names,
)


# ---------- Chemins nominaux (happy path) ----------


def test_generate_name_respects_length_range():
    gen = TileNameGenerator(seed=42)
    name = gen.generate_name(min_length=5, max_length=8)
    assert 5 <= len(name) <= 8


def test_generate_name_is_uppercase_alpha():
    gen = TileNameGenerator(seed=42)
    name = gen.generate_name()
    assert name.isalpha()
    assert name == name.upper()


def test_multiple_names_are_unique():
    gen = TileNameGenerator(seed=7)
    names = [s.name for s in gen.generate_multiple_names(50)]
    assert len(names) == len(set(names))


def test_seed_gives_reproducible_results():
    a = [s.name for s in suggest_names(10, seed=123)]
    b = [s.name for s in suggest_names(10, seed=123)]
    assert a == b


def test_suggestion_is_a_named_tuple():
    (suggestion,) = suggest_names(1, seed=1)
    assert isinstance(suggestion, Suggestion)
    assert isinstance(suggestion.description, str) and suggestion.description


def test_custom_catalogue_used():
    gen = TileNameGenerator(existing_names=["MARFIL", "ROYAL", "ONYX"], seed=1)
    name = gen.generate_name()
    assert name.isalpha()
    assert name not in {"MARFIL", "ROYAL", "ONYX"}


# ---------- Filtre anti-similitude ----------


def test_generated_names_not_in_catalogue():
    gen = TileNameGenerator(seed=42)
    for _ in range(30):
        assert gen.generate_name() not in EXISTING_NAMES


def test_too_similar_names_are_rejected():
    gen = TileNameGenerator(existing_names=["ROYAL"], seed=42)
    # ROYALE ne diffère de ROYAL que d'une lettre : doit être rejeté
    assert gen._too_similar("ROYALE")
    assert gen._too_similar("ROY")
    assert not gen._too_similar("XYZWQR")


def test_levenshtein_basic_cases():
    assert _levenshtein("ABC", "ABC") == 0
    assert _levenshtein("ABC", "ABD") == 1
    assert _levenshtein("ABC", "AXBC") == 1
    assert _levenshtein("ABC", "XYZ") == 3


# ---------- Chemins d'erreur (fail fast) ----------


def test_min_greater_than_max_raises():
    with pytest.raises(ValueError, match="min_length"):
        TileNameGenerator().generate_name(min_length=8, max_length=4)


def test_negative_length_raises():
    with pytest.raises(ValueError, match="positives"):
        TileNameGenerator().generate_name(min_length=0, max_length=5)


def test_empty_catalogue_raises():
    with pytest.raises(ValueError, match="vide"):
        TileNameGenerator(existing_names=[])


def test_invalid_count_raises():
    with pytest.raises(ValueError, match="count"):
        TileNameGenerator().generate_multiple_names(0)


def test_cli_invalid_args_exit_code_1():
    from tile_name_generator import main
    assert main(["--count", "0"]) == 1
    assert main(["--min-length", "9", "--max-length", "3"]) == 1
