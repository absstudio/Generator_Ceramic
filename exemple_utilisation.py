# -*- coding: utf-8 -*-
"""Exemple d'utilisation du générateur de noms de carreaux céramiques."""

from tile_name_generator import suggest_names

# Générer 5 suggestions (sans graine : résultats différents à chaque exécution)
print("5 suggestions de noms :")
for i, (nom, description) in enumerate(suggest_names(5), 1):
    print(f"{i}. {nom} — {description}")

# Générer 3 autres suggestions, reproductibles grâce à une graine
print("\n3 autres suggestions (seed=42, reproductible) :")
for i, (nom, description) in enumerate(suggest_names(3, seed=42), 1):
    print(f"{i}. {nom} — {description}")
