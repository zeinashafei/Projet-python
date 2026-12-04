# Kart Engine — Jeu de course 2D

Jeu de course de voitures en 2D à deux joueurs sur un seul clavier, écrit en
Python avec `pygame-ce`, selon le patron MVC (modèle, vue, contrôleur).

## Installation

Prérequis : Python 3.10 ou plus récent.

```bash
git clone <git clone https://github.com/zeinashafei/Projet-python.git>
cd <Projet-python>
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

## Lancement

```bash
python main.py
```

## Commandes

| Action                         | Joueur 1 | Joueur 2       |
|--------------------------------|----------|----------------|
| Accélérer                      | W        | Flèche haut    |
| Freiner / reculer              | S        | Flèche bas     |
| Tourner à gauche               | A        | Flèche gauche  |
| Tourner à droite               | D        | Flèche droite  |
| Utiliser l'objet               | Espace   | Entrée ou Maj droite |
| Revenir au dernier checkpoint  | R        | Retour arrière |

Menus : flèches Haut/Bas pour choisir, Entrée pour valider, Échap pour revenir.
Pendant la course, Échap met le jeu en pause. À la fin de la course,
Entrée ramène au menu principal.

## Fonctionnalités

- **Voitures** : accélération, freinage, marche arrière, braquage (inversé en
  marche arrière), frottements de l'air, dérapage automatique selon
  l'adhérence du terrain.
- **Terrains** : route, herbe, terre, glace, vide (l'extérieur de la carte
  aussi), mur infranchissable avec collisions, et sable, dont la résistance
  au roulement est la propriété de terrain supplémentaire.
- **Blocs** : départ, point de passage, ligne d'arrivée, boost, bloc d'objet,
  direction bloquée, freins bloqués, moteur coupé, réinitialisation, et
  direction inversée (bloc supplémentaire).
- **Objets** tirés selon leur rareté : champignon et banane (communs), bombe
  (rare), étoile (épique), carapace bleue (légendaire).
- **Course** : compte à rebours, tours, points de passage, chronomètre,
  vainqueur, écran de résultats.
- **Interface** : menu principal, choix du circuit avec aperçu, panneau
  d'informations par joueur, pause.

## Structure du code

- `main.py` : point d'entrée.
- `constants.py` : toutes les constantes partagées.
- `model/` : logique du jeu, sans affichage.
  - `terrain.py` : classe abstraite `Terrain` et les 7 terrains.
  - `block.py` : classe abstraite `Block` et les blocs.
  - `tile.py`, `circuit.py`, `circuit_loader.py` : la grille du circuit et
    la lecture des fichiers.
  - `car.py`, `player.py`, `race_manager.py` : voiture, joueur, règles de course.
  - `item.py`, `hazard.py` : objets et dangers posés sur la piste.
  - `game_model.py` : état complet du jeu.
- `view/` : affichage (`track_renderer.py` le circuit, `menu_view.py` les
  menus, `hud.py` les informations de course, `game_view.py` l'ensemble).
- `controller/` : boucle de jeu et clavier.
- `circuits/` : les circuits au format texte.
- `docs/uml.md` : le diagramme de classes.

## Format des circuits

Chaque fichier `.txt` de `circuits/` décrit un circuit de 16 × 12 cases :

```
name: Anneau
laps: 3
start_angle: 0          # direction de départ en degrés (0 = droite, 90 = haut)
terrain:
GGGGGGGGGGGGGGGG        # 12 lignes de 16 lettres : les terrains
...
blocks:
.....1F...?.....        # 12 lignes de 16 caractères : les blocs, '.' = aucun
...
```

| Terrain | Lettre | Bloc | Lettre |
|---------|--------|------|--------|
| Route   | `R` | Départ joueur 1 / 2 | `1` `2` |
| Herbe   | `G` | Point de passage | `C` |
| Terre   | `D` | Ligne d'arrivée | `F` |
| Glace   | `I` | Boost | `B` |
| Sable   | `S` | Bloc d'objet | `?` |
| Mur     | `W` | Direction bloquée / freins bloqués / moteur coupé | `L` / `K` / `E` |
| Vide    | `.` | Direction inversée / réinitialisation | `V` / `X` |

Les cases `C` qui se touchent forment une seule porte : il suffit d'en
traverser une. Les lignes qui commencent par `#` sont des commentaires.

## Diagramme de classes UML

Voir [`docs/uml.md`](docs/uml.md).

## Déclaration d'utilisation de l'IA

_À compléter par chaque membre du groupe, honnêtement, pour sa partie._

Zeina : 

| Usage                              | Utilisé ? | Détails |
|------------------------------------|-----------|---------|
| Traduire ou expliquer le sujet     |    non    |         |
| Aide à la phase de conception      |    oui    | - Helped me understand what needed to be
|                                    |           | done first and the order that the things should 
|                                    |           | be done in
|                                    |           |         |
| Écriture de code                   |    oui    | - Provided me with codes for functions on multiple
|                                    |           | ocations when i was a bit lost and didnt know
|                                    |           | where to start or what to do next or how to
|                                    |           | impliment a certain thing  
|                                    |           |         |
| Débogage                           |    non    |         |
| Commentaires et docstrings         |    oui    |- I wrote what i wanted to say and asked the ai to 
|                                    |           |  help me rephrase into shorter and more direct 
|                                    |           |  phrases
|                                    |           |         |
| Diagramme de classes UML           |    non    |         |

Islem 

| Usage                              | Utilisé ? | Détails |
|------------------------------------|-----------|---------|
| Traduire ou expliquer le sujet     | Non       |         |
| Aide à la phase de conception      | Oui       | Découpage du projet en étapes et entre les membres du groupe, hiérarchies de classes (`Terrain`, `Block`), format des fichiers de circuit. |
| Écriture de code                   | Oui       | Une partie du code et des circuits a été générée par une IA , puis relue, testée et adaptée au code du groupe. |
| Débogage                           | Oui       | Alignement de ma partie sur le code des autres membres |
| Commentaires et docstrings         | Oui       | rephrased , puis relus. |
| Diagramme de classes UML           | Non       |         |

Akram : 

| Usage                              | Utilisé ? | Détails |
|------------------------------------|-----------|---------|
| Traduire ou expliquer le sujet     | Oui       | Compréhension des points abstraits du projet et du code des autres membres. |
| Aide à la phase de conception      | Oui       |         |
| Écriture de code                   | Oui       | Correction et amélioration de la structure, suggestion d'une structure plus avancée. |
| Débogage                           | Oui       |         |
| Commentaires et docstrings         | Oui       |         |
| Diagramme de classes UML           | Oui       |         |

