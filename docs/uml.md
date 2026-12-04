# Diagramme de classes

Le projet suit le modèle **MVC** :

- le **modèle** (`model/`) contient l'état du jeu et les règles ;
- la **vue** (`view/`) dessine cet état ;
- le **contrôleur** (`controller/`) lit le clavier et fait avancer le modèle.

Les diagrammes sont écrits en [Mermaid](https://mermaid.js.org/), que GitHub
affiche directement. Ils sont découpés en trois parties pour rester lisibles.

Notation :

| Flèche | Signification |
|---|---|
| `A <\|-- B` | B **hérite** de A |
| `A *-- B` | A **est composé** de B (A crée B et le possède) |
| `A o-- B` | A **utilise** un B qui existe sans lui (agrégation) |
| `A ..> B` | A **dépend** de B (le crée ou l'appelle sans le garder) |

Les classes en *italique* `<<abstract>>` sont des classes abstraites (`ABC`) :
on ne peut pas créer d'objet directement à partir d'elles.

## 1. Vue d'ensemble (MVC)

```mermaid
classDiagram
    direction LR

    class GameController {
        +screen
        +clock
        +model : GameModel
        +view : GameView
        +input_handler : InputHandler
        +run()
        +handle_events()
        +handle_keydown(key)
        +update()
        +render()
    }
    class InputHandler {
        +get_inputs(mapping) dict
    }
    class GameModel {
        +state
        +circuit : Circuit
        +players : list~Player~
        +race : RaceManager
        +hazards : list~Hazard~
        +item_factory : ItemFactory
        +update()
    }
    class GameView {
        +screen
        +track_renderer : TrackRenderer
        +hud : Hud
        +menu_view : MenuView
        +draw(model)
        +draw_hazard(hazard)
    }
    class TrackRenderer {
        +cache
        +render(circuit) Surface
        +build(circuit) Surface
        +draw_block(surface, block, rect)
    }
    class Hud {
        +draw(screen, model)
        +draw_player_panel(screen, player, race)
        +draw_timer(screen, race)
        +draw_countdown(screen, race)
        +result_lines(model) list~str~
    }
    class MenuView {
        +draw_main_menu(screen, selected)
        +draw_circuit_select(screen, names, ...)
        +draw_pause(screen, selected)
        +draw_results(screen, winner, color, lines)
    }

    GameController *-- GameModel
    GameController *-- GameView
    GameController *-- InputHandler
    GameView *-- TrackRenderer
    GameView *-- Hud
    GameView *-- MenuView
    MenuView o-- TrackRenderer
    GameView ..> GameModel : lit l'état
```

Le contrôleur possède le modèle et la vue. La vue **lit** le modèle mais ne le
modifie jamais : le modèle ne connaît ni pygame ni l'écran.

## 2. Le modèle : circuit, course et joueurs

```mermaid
classDiagram
    direction TB

    class GameModel {
        +state
        +circuit : Circuit
        +cars : list~Car~
        +players : list~Player~
        +race : RaceManager
        +hazards : list~Hazard~
        +item_factory : ItemFactory
        +load_circuit(path)
        +start_race()
        +update()
        +check_new_cell(player)
        +is_blocked(x, y) bool
        +resolve_walls(car, old_x, old_y)
        +opponent_of(player) Player
        +add_hazard(hazard)
        +update_hazards()
    }
    class Circuit {
        +name
        +laps
        +grid : list~list~Tile~~
        +start_cells
        +gate_count
        +start_angle
        +get_tile(col, row) Tile
        +get_tile_at_pixel(px, py) Tile
        +terrain_at(px, py) Terrain
        +start_cell(player_index)
        +pixel_width() int
        +pixel_height() int
    }
    class Tile {
        +col
        +row
        +terrain : Terrain
        +block : Block
    }
    class Player {
        +index
        +car : Car
        +item : Item
        +laps_done
        +gates_passed : set~int~
        +finish_time
        +last_cell
        +name
        +finished
        +has_passed_all_gates(gate_count) bool
        +start_new_lap()
    }
    class Car {
        +x, y, vx, vy
        +angle, speed
        +boost_timer
        +locks : set
        +respawn_point
        +accelerate()
        +brake_or_reverse()
        +turn_left()
        +turn_right()
        +update_position(terrain)
        +add_effect(name, duration)
        +add_lock(lock)
        +clear_locks()
        +set_respawn_point(x, y, angle)
        +respawn()
        +hit_by_banana()
        +hit_by_bomb()
    }
    class RaceManager {
        +players : list~Player~
        +laps
        +gate_count
        +phase
        +countdown
        +elapsed
        +winner : Player
        +is_running
        +is_finished
        +countdown_number
        +update(dt)
        +pass_checkpoint(player, gate_id)
        +cross_finish_line(player)
        +finish(player)
        +current_lap(player) int
    }
    class RacePhase {
        COUNTDOWN
        RUNNING
        FINISHED
    }
    class ItemFactory {
        +rng
        +items_by_rarity
        +random_rarity() str
        +random_item() Item
    }
    class circuit_loader {
        <<module>>
        +load_circuit(path) Circuit
        +assign_gate_ids(grid) int
        +fill_gate(grid, tile, gate_id)
    }

    GameModel *-- Circuit
    GameModel *-- Player
    GameModel *-- RaceManager
    GameModel *-- ItemFactory
    GameModel *-- "0..*" Hazard
    GameModel ..> circuit_loader : charge le fichier
    circuit_loader ..> Circuit : crée
    Circuit *-- "192" Tile
    Tile o-- Terrain : partagé
    Tile *-- "0..1" Block
    Player *-- Car
    Player o-- "0..1" Item
    RaceManager o-- "2" Player
    RaceManager ..> RacePhase
    ItemFactory ..> Item : crée
```

Points importants :

- **Player *a* une Car** (composition) : un joueur n'*est* pas une voiture.
  Player garde la progression de la course, Car gère la physique.
- **RaceManager applique les règles**, Player ne fait que stocker les données
  (tours, portes passées, temps). Un tour ne compte que si toutes les portes
  du tour ont été passées (`gates_passed`, un `set`).
- **Tile o-- Terrain** : toutes les cases de route pointent vers le **même**
  objet `Road` (un seul objet par type de terrain), alors que chaque case a
  son propre `Block`, qui connaît sa position.
- `circuit_loader` est un module (des fonctions, pas une classe). Il regroupe
  les cases de checkpoint voisines en portes avec un *flood fill*.

## 3. Les hiérarchies d'héritage

```mermaid
classDiagram
    direction TB

    class Terrain {
        <<abstract>>
        +name
        +symbol
        +traction
        +grip
        +drift_friction
        +rolling_resistance
        +solid
        +affect_car(car)*
    }
    class DrivableTerrain
    Terrain <|-- DrivableTerrain
    DrivableTerrain <|-- Road
    DrivableTerrain <|-- Grass
    DrivableTerrain <|-- Dirt
    DrivableTerrain <|-- Ice
    DrivableTerrain <|-- Sand
    Terrain <|-- Wall
    Terrain <|-- Void

    class Block {
        <<abstract>>
        +col
        +row
        +name
        +symbol
        +center() tuple
        +on_enter(player, world)*
    }
    class Checkpoint {
        +gate_id
    }
    class StartBlock {
        +player_index
    }
    class LockBlock {
        +lock
    }
    Block <|-- StartBlock
    Block <|-- Checkpoint
    Block <|-- FinishLine
    Block <|-- Boost
    Block <|-- ItemBox
    Block <|-- ResetBlock
    Block <|-- LockBlock
    LockBlock <|-- SteeringLockBlock
    LockBlock <|-- BrakeLockBlock
    LockBlock <|-- EngineCutBlock
    LockBlock <|-- InvertedSteeringBlock

    class Item {
        <<abstract>>
        +name
        +rarity
        +use(player, world)*
    }
    Item <|-- Mushroom
    Item <|-- Banana
    Item <|-- Bomb
    Item <|-- Star
    Item <|-- BlueShell

    class Hazard {
        <<abstract>>
        +x
        +y
        +alive
        +is_near(car, radius) bool
        +update(world)*
    }
    class PlantedBomb {
        +delay
        +timer
        +time_left
        +explode(world)
    }
    class FallingBomb {
        +delay
    }
    Hazard <|-- BananaPeel
    Hazard <|-- PlantedBomb
    PlantedBomb <|-- FallingBomb

    Banana ..> BananaPeel : pose
    Bomb ..> PlantedBomb : pose
    BlueShell ..> FallingBomb : fait tomber
```

Points importants :

- Les méthodes marquées `*` sont **abstraites** : chaque sous-classe donne sa
  propre version. Le modèle appelle `terrain.affect_car(car)`,
  `block.on_enter(player, world)`, `item.use(player, world)` et
  `hazard.update(world)` sans savoir de quelle sous-classe il s'agit
  (**polymorphisme**).
- **FallingBomb hérite de PlantedBomb** : elle explose exactement de la même
  façon (minuteur, rayon, `hit_by_bomb`). Seul le délai change (le temps de la
  chute), donc elle redéfinit uniquement l'attribut `delay`.
- Les blocs, les objets et les dangers reçoivent le paramètre **`world`**
  (le `GameModel`) : ils ont besoin du reste du jeu (la course pour les
  checkpoints, l'adversaire pour la carapace bleue, la liste des dangers pour
  la banane), sans que chaque bloc ou objet doive garder ces liens lui-même.
