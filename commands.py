from player import Character
from map import locations


DIRECTION_ALIASES = {
    "n": "north",
    "s": "south",
    "e": "east",
    "w": "west",
}


def move_player(character: Character, direction: str) -> str | None:

    direction = direction.strip().casefold()
    direction = DIRECTION_ALIASES.get(direction, direction)

    destination = locations[character.location]["exits"].get(direction)

    if destination is None:
        return None

    character.location = destination
    return destination