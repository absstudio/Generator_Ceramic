import random
from collections import defaultdict

# Liste des noms existants
EXISTING_NAMES = [
    "ARTIC", "ROYAL", "CASTLE", "ROCA", "FAÇADE", "TERRANGA", "AZAR",
    "ARDOISE", "SHERPA", "SAFRAN", "PLATINE", "FUJI", "TIGER",
    "TRAVARTINO", "ASTON", "DYNAMIC", "ELECTRA", "FLASH", "HOGGAR",
    "MIRAGE", "PLAYA", "SINA MARFIL", "STREET", "TECHNO", "VENUS",
    "VINTAGE", "VOYAGE", "ARAR", "BLACKOS", "BREAKING", "CAMEL",
    "COSTA", "DUNE", "ERUPTION", "FLASH"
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
        "Série évoquant la chaleur des maisons provençales"
    ],
    "ambiance": [
        "pour une ambiance chaleureuse et accueillante",
        "créant une atmosphère zen et épurée",
        "apportant une touche de luxe contemporain",
        "pour un style industriel raffiné",
        "offrant une élégance intemporelle",
        "créant un espace moderne et lumineux",
        "pour une ambiance naturelle et authentique",
        "apportant caractère et personnalité"
    ],
    "inspiration": [
        "Inspiré des motifs traditionnels revisités",
        "Né d'un mélange entre tradition et modernité",
        "Puisant son inspiration dans l'art déco",
        "Réinterprétant les codes du design industriel",
        "S'inspirant des textures naturelles",
        "Reprenant les codes de l'architecture moderne",
        "Évoquant les matières premières nobles",
        "Inspiré des tendances contemporaines"
    ]
}

class TileNameGenerator:
    def __init__(self):
        self.names = set(EXISTING_NAMES)
        self.build_markov_chain()

    def build_markov_chain(self):
        self.transitions = defaultdict(lambda: defaultdict(int))
        for name in self.names:
            for i in range(len(name) - 1):
                current = name[i]
                next_char = name[i + 1]
                self.transitions[current][next_char] += 1

    def generate_name(self, min_length=4, max_length=7):
        """Génère un nouveau nom unique avec une longueur variable"""
        while True:
            # Choisir une longueur cible aléatoire entre min_length et max_length
            target_length = random.randint(min_length, max_length)
            
            # Commencer avec une lettre aléatoire d'un nom existant
            name = random.choice([n[0] for n in EXISTING_NAMES])
            
            # Générer le reste du nom
            while len(name) < target_length:
                current = name[-1]
                if current not in self.transitions:
                    break
                
                choices = list(self.transitions[current].keys())
                weights = list(self.transitions[current].values())
                next_char = random.choices(choices, weights=weights)[0]
                name += next_char

            name = name.upper()
            # Vérifier que le nom respecte nos critères
            if (len(name) >= min_length and 
                len(name) <= max_length and 
                name not in self.names and 
                " " not in name and 
                name.isalpha()):
                return name

    def generate_meaning(self):
        """Génère une définition conceptuelle du carreau"""
        style = random.choice(THEMES["style"])
        ambiance = random.choice(THEMES["ambiance"])
        inspiration = random.choice(THEMES["inspiration"])
        
        return f"{style}. {inspiration}, {ambiance}."

    def generate_multiple_names(self, count=5):
        """Génère plusieurs noms uniques avec leurs significations"""
        suggestions = []
        for _ in range(count):
            name = self.generate_name()
            meaning = self.generate_meaning()
            suggestions.append((name, meaning))
        return suggestions

def suggest_names(count=5):
    """Fonction principale pour suggérer de nouveaux noms"""
    generator = TileNameGenerator()
    return generator.generate_multiple_names(count)

if __name__ == "__main__":
    print("\nCATALOGUE DE CARREAUX CÉRAMIQUES")
    print("=" * 80)
    print(f"{'NOM':<10} | DESCRIPTION")
    print("-" * 80)
    
    suggestions = suggest_names(20)
    for name, description in suggestions:
        print(f"{name:<10} | {description}")
    
    print("=" * 80)
