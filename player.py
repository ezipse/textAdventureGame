from dataclasses import dataclass, field


DEFAULT_PLAYER_NAME = "Adventurer"
DEFAULT_PLAYER_HEALTH = 20
DEFAULT_PLAYER_MAX_HEALTH = 20
DEFAULT_PLAYER_LOCATION = "open_plains"


@dataclass
class Character:
    name: str
    health: int
    max_health: int
    inventory: list[str] = field(default_factory=list)
    location: str = "open_plains"


player = Character(
    name=DEFAULT_PLAYER_NAME,
    health=DEFAULT_PLAYER_HEALTH,
    max_health=DEFAULT_PLAYER_MAX_HEALTH,
    inventory=[],
    location=DEFAULT_PLAYER_LOCATION,
)


def reset_player(character: Character):
    character.name = DEFAULT_PLAYER_NAME
    character.health = DEFAULT_PLAYER_HEALTH
    character.max_health = DEFAULT_PLAYER_MAX_HEALTH
    character.inventory.clear()
    character.location = DEFAULT_PLAYER_LOCATION