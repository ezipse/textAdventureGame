from contextlib import closing
from pathlib import Path
import sqlite3

from map import reset_locations
from player import Character, reset_player


DATABASE_PATH = Path(__file__).with_name("game.db")


def _create_schema(connection):
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS player_state (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            name TEXT NOT NULL,
            health INTEGER NOT NULL,
            max_health INTEGER NOT NULL,
            location_id TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS inventory (
            item_name TEXT PRIMARY KEY,
            position INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS location_objects (
            location_id TEXT NOT NULL,
            item_name TEXT NOT NULL,
            available INTEGER NOT NULL CHECK (available IN (0, 1)),
            PRIMARY KEY (location_id, item_name)
        );

        CREATE TABLE IF NOT EXISTS enemy_state (
            location_id TEXT PRIMARY KEY,
            health INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS chest_state (
            location_id TEXT PRIMARY KEY,
            opened INTEGER NOT NULL CHECK (opened IN (0, 1))
        );
        """
    )


def _seed_defaults(connection, player, locations):
    connection.execute(
        """
        INSERT OR IGNORE INTO player_state
            (id, name, health, max_health, location_id)
        VALUES (1, ?, ?, ?, ?)
        """,
        (player.name, player.health, player.max_health, player.location),
    )

    for location_id, location in locations.items():
        for item_name in location.get("objects", []):
            connection.execute(
                """
                INSERT OR IGNORE INTO location_objects
                    (location_id, item_name, available)
                VALUES (?, ?, 1)
                """,
                (location_id, item_name),
            )

        enemy = location.get("enemy")
        if enemy is not None:
            connection.execute(
                """
                INSERT OR IGNORE INTO enemy_state (location_id, health)
                VALUES (?, ?)
                """,
                (location_id, enemy["health"]),
            )

        chest = location.get("chest")
        if chest is not None:
            connection.execute(
                """
                INSERT OR IGNORE INTO chest_state (location_id, opened)
                VALUES (?, ?)
                """,
                (location_id, int(chest["opened"])),
            )


def load_game(player: Character, locations, database_path=DATABASE_PATH):
    with closing(sqlite3.connect(database_path)) as connection:
        _create_schema(connection)
        with connection:
            _seed_defaults(connection, player, locations)

            saved_player = connection.execute(
                """
                SELECT name, health, max_health, location_id
                FROM player_state WHERE id = 1
                """
            ).fetchone()
            player.name, player.health, player.max_health, location_id = saved_player
            if location_id in locations:
                player.location = location_id

            player.inventory = [
                row[0]
                for row in connection.execute(
                    "SELECT item_name FROM inventory ORDER BY position"
                )
            ]

            for current_location_id, location in locations.items():
                availability = dict(
                    connection.execute(
                        """
                        SELECT item_name, available FROM location_objects
                        WHERE location_id = ?
                        """,
                        (current_location_id,),
                    )
                )
                location["objects"] = [
                    item_name
                    for item_name in location.get("objects", [])
                    if availability.get(item_name, True)
                ]

                enemy = location.get("enemy")
                if enemy is not None:
                    saved_enemy = connection.execute(
                        "SELECT health FROM enemy_state WHERE location_id = ?",
                        (current_location_id,),
                    ).fetchone()
                    if saved_enemy is not None:
                        enemy["health"] = saved_enemy[0]

                chest = location.get("chest")
                if chest is not None:
                    saved_chest = connection.execute(
                        "SELECT opened FROM chest_state WHERE location_id = ?",
                        (current_location_id,),
                    ).fetchone()
                    if saved_chest is not None:
                        chest["opened"] = bool(saved_chest[0])


def save_game(player: Character, locations, database_path=DATABASE_PATH):
    with closing(sqlite3.connect(database_path)) as connection:
        _create_schema(connection)
        with connection:
            _seed_defaults(connection, player, locations)
            connection.execute(
                """
                UPDATE player_state
                SET name = ?, health = ?, max_health = ?, location_id = ?
                WHERE id = 1
                """,
                (player.name, player.health, player.max_health, player.location),
            )

            connection.execute("DELETE FROM inventory")
            connection.executemany(
                "INSERT INTO inventory (item_name, position) VALUES (?, ?)",
                [(item_name, position) for position, item_name in enumerate(player.inventory)],
            )

            for location_id, location in locations.items():
                available_items = set(location.get("objects", []))
                saved_items = connection.execute(
                    "SELECT item_name FROM location_objects WHERE location_id = ?",
                    (location_id,),
                )
                connection.executemany(
                    """
                    UPDATE location_objects SET available = ?
                    WHERE location_id = ? AND item_name = ?
                    """,
                    [
                        (int(item_name in available_items), location_id, item_name)
                        for (item_name,) in saved_items
                    ],
                )

                enemy = location.get("enemy")
                if enemy is not None:
                    connection.execute(
                        "UPDATE enemy_state SET health = ? WHERE location_id = ?",
                        (enemy["health"], location_id),
                    )

                chest = location.get("chest")
                if chest is not None:
                    connection.execute(
                        "UPDATE chest_state SET opened = ? WHERE location_id = ?",
                        (int(chest["opened"]), location_id),
                    )


def reset_game(player: Character, locations, database_path=DATABASE_PATH):
    reset_player(player)
    reset_locations(locations)

    with closing(sqlite3.connect(database_path)) as connection:
        _create_schema(connection)
        with connection:
            for table in (
                "inventory",
                "location_objects",
                "enemy_state",
                "chest_state",
                "player_state",
            ):
                connection.execute(f"DELETE FROM {table}")
            _seed_defaults(connection, player, locations)