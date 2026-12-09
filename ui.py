import customtkinter as ctk
from tkinter import messagebox

from combat import attack_enemy
from commands import move_player
from db import load_game, reset_game, save_game
from player import player
from map import locations


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")


class TextAdventureApp(ctk.CTk):
    def __init__(self):

        super().__init__()

        # Window GUI setup and color pallete

        self.title("Text Adventure Game")
        self.geometry("1000x680")
        self.minsize(720, 500)
        self.configure(fg_color="#101614")

        # Allow for the view to stretch and resize with the window. Fix sidebar to the side so nothing moves

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Tracks when we enter a room that has a battle, if there is a battle we will display the a GUI element to show an enemies health and name. Otherwise hide it.

        self.battle_active = False
        self._build_sidebar()
        self._build_adventure_view()

    def _build_sidebar(self):

        sidebar = ctk.CTkFrame(self, width=245, corner_radius=0, fg_color="#18221f")
        sidebar.grid(row=0, column=0, sticky="nsew")

        # Prevent label from going away if sidebar resizes.
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="Text Adventure",
            font=ctk.CTkFont(family="Georgia", size=28, weight="bold"),
            text_color="#e4c98a",
        ).pack(anchor="w", padx=24, pady=(28, 2))

        ctk.CTkLabel(
            sidebar,
            text="by Deven Berg",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#84948b",
        ).pack(anchor="w", padx=25, pady=(0, 26))

        ctk.CTkFrame(sidebar, height=1, fg_color="#304139").pack(fill="x", padx=24)

        # Player stats to display to the user. Set from player and map files.

        self.location_value = self._sidebar_section(sidebar, "LOCATION", "")
        self.health_value = self._sidebar_section(sidebar, "HEALTH", "")
        self.health_bar = ctk.CTkProgressBar(
            sidebar, height=8, progress_color="#a9b97a"
        )
        self.health_bar.pack(fill="x", padx=24, pady=(8, 24))
        self.inventory_value = self._sidebar_section(sidebar, "INVENTORY", "")
        self.refresh_character_status()

        # Reset game button for when we want to restart the game and flush the database. Resets to default values

        ctk.CTkButton(
            sidebar,
            text="Reset Game",
            fg_color="#7d4339",
            hover_color="#63352d",
            command=self._confirm_reset_game,
        ).pack(side="bottom", fill="x", padx=24, pady=22)

    @staticmethod
    def _sidebar_section(parent, heading, value):

        # Help keep sidebar stat headers consistent so I don't have to repeat code.

        ctk.CTkLabel(
            parent,
            text=heading,
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#84948b",
        ).pack(anchor="w", padx=24, pady=(24, 5))
        value_label = ctk.CTkLabel(
            parent,
            text=value,
            font=ctk.CTkFont(size=15),
            text_color="#e1e8e3",
        )
        value_label.pack(anchor="w", padx=24)
        return value_label

    # Handle character status updates, such as health and inventory, and update the GUI accordingly.
    def refresh_character_status(self):

        self.health_value.configure(text=f"{player.health} / {player.max_health}")
        health_ratio = player.health / player.max_health if player.max_health else 0

        # Checks to make sure the health bar doesn't go below 0 or above 1, which would cause an error in the GUI
        self.health_bar.set(max(0, min(health_ratio, 1)))
        self.inventory_value.configure(
            text=", ".join(player.inventory) or "Nothing carried"
        )

    def _save_game(self):
        save_game(player, locations)

    def _confirm_reset_game(self):
        confirmed = messagebox.askyesno(
            "Reset Game",
            "Delete saved progress and start a new game?",
            parent=self,
        )
        if not confirmed:
            return

        # Wipe all current data in the game and set GUI elements back to default values
        reset_game(player, locations)
        self.battle_active = False
        self.refresh_character_status()
        self.location_value.configure(text=locations[player.location]["Name"])
        self.location_title.configure(
            text=locations[player.location]["Name"].upper()
        )
        self._refresh_enemy_health_display()
        self.result_label.configure(text=self._location_description())
        self.command_entry.delete(0, "end")

    def _build_adventure_view(self):
        view = ctk.CTkFrame(self, corner_radius=0, fg_color="#101614")
        view.grid(row=0, column=1, sticky="nsew", padx=32, pady=28)
        view.grid_columnconfigure(0, weight=1)
        view.grid_rowconfigure(2, weight=1)

        # Handle room titles
        header = ctk.CTkFrame(view, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.grid_columnconfigure(0, weight=1)
        self.location_title = ctk.CTkLabel(
            header,
            text=locations[player.location]["Name"].upper(),
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#a9b97a",
        )
        self.location_title.grid(row=0, column=0, sticky="w")
        self.location_value.configure(text=locations[player.location]["Name"])


        # Handle enemy health display, hidden by default unless entering room
        self.enemy_health_frame = ctk.CTkFrame(view, fg_color="transparent")
        self.enemy_health_frame.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        self.enemy_health_frame.grid_columnconfigure(0, weight=1)
        self.enemy_name_label = ctk.CTkLabel(
            self.enemy_health_frame,
            text="",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#e1e8e3",
        )
        self.enemy_name_label.grid(row=0, column=0, sticky="w")
        self.enemy_hp_label = ctk.CTkLabel(
            self.enemy_health_frame,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="#d18b7e",
        )
        self.enemy_hp_label.grid(row=0, column=1, sticky="e")
        self.enemy_health_bar = ctk.CTkProgressBar(
            self.enemy_health_frame,
            height=8,
            progress_color="#b96b5d",
        )
        self.enemy_health_bar.grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(6, 0)
        )
        self.enemy_health_frame.grid_remove()

        # Main output area for the game, where the player will see all the data for the location they are in.
        self.result_label = ctk.CTkLabel(
            view,
            text=self._location_description(),
            text_color="#e1e8e3",
            font=ctk.CTkFont(family="Georgia", size=16),
            justify="left",
            anchor="nw",
            wraplength=560,
        )
        self.result_label.grid(row=2, column=0, sticky="new")


        # Handles command input at the bottom of the GUI screen. Allow freely typing of commands.
        command_row = ctk.CTkFrame(view, fg_color="transparent")
        command_row.grid(row=3, column=0, sticky="ew", pady=(18, 0))
        command_row.grid_columnconfigure(0, weight=1)

        self.command_entry = ctk.CTkEntry(
            command_row,
            height=44,
            placeholder_text="Enter an action...",
            border_color="#405348",
            fg_color="#18221f",
            font=ctk.CTkFont(size=14),
        )
        self.command_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.command_entry.bind("<Return>", self._submit_command)

        ctk.CTkButton(
            command_row,
            text="Send",
            width=88,
            height=44,
            command=self._submit_command,
        ).grid(row=0, column=1)

    def _location_description(self):

        # Display full room text dynamically and refresh the GUI based on current player actions.
        location = locations[player.location]
        description = location["description"]
        objects = location["objects"]
        if objects:
            description += "\n\nYou notice: " + ", ".join(objects)


        # Only show the chest on the screen if a flag is triggered by having the lamp in the inventory. Otherwise, hide it.
        chest = location.get("chest")
        if chest and self._player_has_item(chest["revealed_by"]):
            if chest["opened"]:
                description += "\n\nThe chest is open."
            else:
                description += "\n\nYou spot a locked chest."

        enemy = location.get("enemy")
        if enemy is not None:
            if enemy["health"] > 0:
                description += (
                    f"\n\nThe {enemy['Name']} has {enemy['health']} health. "
                    "Type 'attack' to fight."
                )
            else:
                description += f"\n\nThe {enemy['Name']} has been defeated."
        return description

    @staticmethod
    def _player_has_item(item_name):

        # Checks for item in inventory, make sure to ignore case sensitivity when checking for items in the inventory as to not error out.
        return any(item.casefold() == item_name.casefold() for item in player.inventory)

    def _refresh_enemy_health_display(self):
        enemy = locations[player.location].get("enemy")
        if not self.battle_active or enemy is None:
            self.enemy_health_frame.grid_remove()
            return

        self.enemy_name_label.configure(text=enemy["Name"])
        self.enemy_hp_label.configure(
            text=f"{enemy['health']} / {enemy['max_health']} HP"
        )
        health_ratio = enemy["health"] / enemy["max_health"]
        self.enemy_health_bar.set(max(0, min(health_ratio, 1)))
        self.enemy_health_frame.grid()

    def _handle_command(self, command):

        # Splits the commands up for the logic to handle. If a player takes an item it will read the take command + the items name and then checks if both are a valid choice.
        parts = command.split(maxsplit=1)
        action = parts[0].casefold()
        location = locations[player.location]

        if action in {"look", "l"}:
            return self._location_description()

        if action in {"take", "get"}:
            if len(parts) == 1:
                return "Take what?"

            requested_object = parts[1].casefold()

            # Allows partial match so you don't have to type out the full thing. aka lantern works for brass lantern.
            found_object = next(
                (
                    item
                    for item in location["objects"]
                    if requested_object in item.casefold()
                ),
                None,
            )
            if found_object is None:
                return "That item is not here."

            location["objects"].remove(found_object)
            player.inventory.append(found_object)
            self.refresh_character_status()
            self._save_game()
            if found_object.casefold() == "brass lantern".casefold():
                return f"You picked up the {found_object}.\n\n{self._location_description()}"
            return f"You picked up the {found_object}."

        if action == "open":
            if len(parts) == 1 or parts[1].casefold() not in {"chest", "locked chest"}:
                return "Open what?"

            chest = location.get("chest")
            if chest is None or not self._player_has_item(chest["revealed_by"]):
                return "You don't see a chest here."
            if chest["opened"]:
                return "The chest is already open."
            if not self._player_has_item(chest["key"]):
                return "The chest is locked. You cannot open it without the Rusty Key."

            chest["opened"] = True
            self._save_game()
            return "You unlock the chest with the Rusty Key and open it."

        if action in {"attack", "hit"}:
            self.battle_active = locations[player.location].get("enemy") is not None
            result = attack_enemy(player)
            self.refresh_character_status()
            self._refresh_enemy_health_display()
            self._save_game()
            return result

        directions = {"north", "south", "east", "west", "n", "s", "e", "w"}

        if action in {"go", "move"}:
            if len(parts) == 1:
                return "Go which direction?"
            direction = parts[1]
        elif action in directions:
            direction = action
        else:
            direction = None

        if direction is not None:
            destination = move_player(player, direction)
            if destination is None:
                return f"You cannot go {direction} from here."

            target = locations[destination]
            self.battle_active = False
            self._refresh_enemy_health_display()
            self.location_value.configure(text=target["Name"])
            self.location_title.configure(text=target["Name"].upper())
            self._save_game()
            return self._location_description()

        return "Try 'look', 'take <item>', 'attack', or a direction such as 'north'."

    def _submit_command(self, _event=None):
        command = self.command_entry.get().strip()
        if not command:
            return

        self.result_label.configure(text=self._handle_command(command))
        self.command_entry.delete(0, "end")
        self.command_entry.focus_set()


if __name__ == "__main__":
    load_game(player, locations)
    app = TextAdventureApp()
    try:
        app.mainloop()
    finally:
        save_game(player, locations)