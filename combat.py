from random import randint

from map import locations
from player import Character


SWORD_NAME = "Rusty Steel Sword"


def attack_enemy(player: Character) -> str:

    if player.health <= 0:
        return "You are too wounded to fight."

    enemy = locations[player.location].get("enemy")

    if enemy is None:
        return "There is nothing here to attack."
    if enemy["health"] <= 0:
        return f"The {enemy['Name']} has already been defeated."

    damage = randint(1, 3)

    if any(item.casefold() == SWORD_NAME.casefold() for item in player.inventory):
        damage += 5

    enemy["health"] = max(0, enemy["health"] - damage)
    result = f"You hit the {enemy['Name']} for {damage} damage."

    if enemy["health"] == 0:
        return result + " The wolf is defeated."

    retaliation = randint(*enemy["attack_damage"])
    
    player.health = max(0, player.health - retaliation)
    if player.health == 0:
        return result + f" The wolf hits you for {retaliation} damage. You are defeated."

    return (
        result
        + f" The wolf hits you for {retaliation} damage. "
        + f"You have {player.health} health remaining."
    )