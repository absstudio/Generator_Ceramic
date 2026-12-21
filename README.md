# Generator Ceramic 🏺

[![Tests](https://github.com/absstudio/Generator_Ceramic/actions/workflows/tests.yml/badge.svg)](https://github.com/absstudio/Generator_Ceramic/actions/workflows/tests.yml)

Générateur de noms de carreaux céramiques en Python. À partir de votre catalogue existant, il invente des **noms de produits plausibles** (chaîne de Markov sur les caractères) et leur associe une **description conceptuelle marketing** en français.

## ✨ Fonctionnalités

- **Noms plausibles** : apprend les transitions de lettres du catalogue existant (chaîne de Markov) et génère des noms dans le même esprit.
- **Descriptions marketing** : chaque nom est accompagné d'une définition composée d'un style, d'une inspiration et d'une ambiance.
- **Filtre anti-similitude** : rejette les noms déjà existants, les quasi-doublons (distance de Levenshtein ≤ 1) et les noms inclus dans un nom existant.
- **Reproductibilité** : graine aléatoire optionnelle (`--seed`) pour obtenir les mêmes suggestions.
- **Zéro dépendance** : uniquement la bibliothèque standard Python (≥ 3.8).
- **CLI intégrée** : contrôlez le nombre de suggestions et la longueur des noms.
- **Interface terminal soignée** : couleurs 256 (terre cuite/sable), descriptions retournées à 64 caractères, mode `--no-color` et respect de `NO_COLOR`, désactivation automatique en sortie redirigée (pipe/fichier).

## 📦 Installation

```bash
git clone https://github.com/<votre-compte>/Generator_Ceramic.git
cd Generator_Ceramic
```

Aucune installation de dépendance n'est nécessaire. (Optionnel : créer un environnement virtuel.)

## 🚀 Utilisation

### En ligne de commande

```bash
# 20 suggestions (défaut)
python tile_name_generator.py

# 10 suggestions, noms de 5 à 8 lettres
python tile_name_generator.py --count 10 --min-length 5 --max-length 8

# Résultats reproductibles
python tile_name_generator.py --count 5 --seed 42
```

Exemple de sortie :

```
╔═══════════════════════════════════════════════════╗
║  Générateur de carreaux céramiques                ║
║  4 suggestions à partir de 34 noms de référence.  ║
║  Suggestions reproductibles (seed 42).            ║
╚═══════════════════════════════════════════════════╝

STIG    Série évoquant la pureté du design scandinave. Évoquant
        les matières premières nobles, créant une atmosphère zen
        et épurée.
AGEN    Collection inspirée des lofts new-yorkais.
        Réinterprétant les codes du design industriel, pour une
        ambiance naturelle et authentique.

Astuce : ajoutez --seed 42 pour retrouver exactement ces suggestions.
```

### Comme bibliothèque Python

```python
from tile_name_generator import suggest_names, TileNameGenerator

# Usage rapide
for nom, description in suggest_names(5, seed=42):
    print(nom, "—", description)

# Avec votre propre catalogue de référence
gen = TileNameGenerator(existing_names=["MARFIL", "ROYAL", "ONYX"], seed=1)
print(gen.generate_name(min_length=4, max_length=7))
```

Voir aussi [`exemple_utilisation.py`](exemple_utilisation.py).

## 🧪 Tests

Le projet inclut une suite de tests (pytest) couvrant les cas nominaux **et** les chemins d'erreur :

```bash
pip install -r requirements-dev.txt
pytest
```

## 📂 Structure du projet

```
Generator_Ceramic/
├── tile_name_generator.py   # Générateur (chaîne de Markov + CLI)
├── exemple_utilisation.py   # Exemple d'utilisation de l'API
├── tests/
│   └── test_tile_name_generator.py  # Suite de tests pytest
├── requirements.txt         # Aucune dépendance externe
├── requirements-dev.txt     # Dépendances de développement (pytest)
├── pyproject.toml           # Métadonnées du projet
├── LICENSE                  # Licence MIT
└── README.md
```

## ⚙️ Comment ça marche

1. **Apprentissage** : chaque nom du catalogue est découpé en transitions de caractères (`A → R → T → I → C`).
2. **Génération** : un nom est construit lettre par lettre en suivant ces transitions avec pondération par fréquence.
3. **Filtrage** : le candidat est validé (longueur, alphabétique, unicité, non-inclusion, distance de Levenshtein > 1 avec chaque nom existant).
4. **Description** : trois fragments (style, inspiration, ambiance) sont assemblés aléatoirement.

## 🤝 Contribuer

Les contributions sont bienvenues ! Idées d'amélioration :

- Ajouter des noms au catalogue `EXISTING_NAMES`
- Support des bigrammes/trigrammes pour des noms encore plus réalistes
- Export CSV/JSON des suggestions
- Traduction des descriptions (EN/AR)

## 📄 Licence

Distribué sous licence [MIT](LICENSE).
