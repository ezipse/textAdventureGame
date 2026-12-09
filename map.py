from copy import deepcopy


locations = {
    "open_plains": {
        "Name": "Open Plains",
        "description": (
            "You wake up in an open field. The sun is high in the sky and the grass sways in the wind. "
            "To your east, you see a large stone archway leading to a hall. To the west, a dense forest rises beyond the grass."
        ),
        "objects": ["Rusty Key"],
        "exits": {"east": "archive_hall", "west": "dense_forest"},
    },
    "dense_forest": {
        "Name": "Dense Forest",
        "description": (
            "Thick trees block most of the daylight. A rusty steel sword rests "
            "against an old tree. A large wolf circles nearby, watching you."
        ),
        "objects": ["Rusty Steel Sword"],
        "exits": {"east": "open_plains"},
        "enemy": {
            "Name": "Large Wolf",
            "health": 24,
            "max_health": 24,
            "attack_damage": (3, 6),
        },
    },
    "archive_hall": {
        "Name": "Archive Hall",
        "description": (
            "Dust hangs in the lantern light. Tall shelves line the hall, and a "
            "narrow passage leads back through to the open plains. The air smells of old paper and ink."
        ),
        "objects": ["Brass Lantern"],
        "exits": {"west": "open_plains"},
        "chest": {
            "Name": "Locked Chest",
            "revealed_by": "Brass Lantern",
            "key": "Rusty Key",
            "opened": False,
        },
    },
}

DEFAULT_LOCATIONS = deepcopy(locations)


def reset_locations(current_locations):
    current_locations.clear()
    current_locations.update(deepcopy(DEFAULT_LOCATIONS))