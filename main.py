# ui.py
# Textbaserat granssnitt - ALL input/output hanteras har
# Denna fil kommunicerar med klasserna fran game.py

from game import Game, Look, Open, Move, TurnOn, TurnOff, Taste, PickUp, Drop, GameObject, Character
from setup_scenes import create_start_scene, create_inventory_scene


# Mappning fran text till interaktionsklass
INTERACTION_MAP = {
    "look":    Look(),
    "open":    Open(),
    "move":    Move(),
    "turnon":  TurnOn(),
    "turnoff": TurnOff(),
    "taste":   Taste(),
    "pickup":  PickUp(),
    "drop":    Drop(),
}


def print_separator():
    print("-" * 40)


def show_scene(scene):
    print(f" You are in: {scene.name}")
    print_separator()
    objects = [e for e in scene.list_elements() if isinstance(e, GameObject)]
    characters = [e for e in scene.list_elements() if isinstance(e, Character)]
    if objects:
        print("Objects here:", ", ".join(o.name for o in objects))
    if characters:
        print("Characters here:", ", ".join(c.name for c in characters))
    if not objects and not characters:
        print("Nothing here.")
    print_separator()


def interact_with_object(game):
    controller = game.select_use_case("InteractWithObject")
    show_scene(game.current_scene)

    name = input("Select object (or back): ").strip().lower()
    if name == "back":
        return

    obj = controller.select_game_object(name)
    if obj is None:
        print(f"No object called {name} here.")
        return

    interactions = obj.get_interactions()
    interaction_names = [type(i).__name__.lower() for i in interactions]
    print(f"Available interactions: {chr(44).join(interaction_names)}")

    action = input("Select interaction (or back): ").strip().lower()
    if action == "back":
        return

    chosen = None
    for i in interactions:
        if type(i).__name__.lower() == action:
            chosen = i
            break

    if chosen is None:
        print(f"You cannot do that on {name}.")
        return

    ok = controller.select_interaction(chosen)
    if not ok:
        print("That interaction is not available.")
        return

    result = controller.start_interaction()
    print(f" {result}")

def interact_with_character(game):
    controller = game.select_use_case("InteractWithCharacter")
    show_scene(game.current_scene)

    name = input("Select character to talk to (or back): ").strip().lower()
    if name == "back":
        return

    character = controller.select_character(name)
    if character is None:
        print(f"No character called {name} here.")
        return

    greeting = controller.initiate_conversation()
    print(f" {greeting}")

    if character.offer:
        print(f"[{character.name} wants to give you: {character.offer.name}]")
        accept = input("Accept the offer? (yes/no): ").strip().lower()
        if accept == "yes":
            result = controller.accept_offer()
            print(result)

    while True:
        question = input(" Your question (or bye to end): ").strip()
        if question.lower() == "bye":
            break
        response = controller.send_query(question)
        print(response)

    result = controller.end_conversation()
    print(result)


def show_inventory(game):
    print(" --- Your Inventory ---")
    items = game.inventory.list_elements()
    if items:
        for item in items:
            print(f"  - {item.name}")
    else:
        print("  (empty)")
    print("----------------------")


def main():
    print("=" * 40)
    print("   Welcome to Mean Streets!")
    print("=" * 40)

    game = Game()
    start_scene = create_start_scene()
    game.inventory = create_inventory_scene()
    game.set_scene(start_scene)

    while True:
        print(" What do you want to do?")
        print("  1. Interact with object")
        print("  2. Talk to character")
        print("  3. Show inventory")
        print("  4. Quit")
        print_separator()

        choice = input("Your choice: ").strip()

        if choice == "1":
            interact_with_object(game)
        elif choice == "2":
            interact_with_character(game)
        elif choice == "3":
            show_inventory(game)
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
