# setup_scenes.py
# Skapar alla scener och objekt i spelet (hardcoded enligt uppgiften)
# Separerat från gränssnittet så det är latt att andra scener utan att andra UI

from game import (
    Scene, Inventory, GameObject, Character,
    Look, Open, Move, TurnOn, TurnOff, Taste, PickUp, Drop
)


def create_start_scene():
    """Skapar startscenen med objekt och en karaktar."""
    scene = Scene("Start Scene")

    # Objekt 1: Ett skrivbord
    desk = GameObject("desk")
    desk.add_interaction(Look())
    desk.add_interaction(Open())
    desk.add_interaction(Move())
    scene.add_element(desk)

    # Objekt 2: En lampa
    lamp = GameObject("lamp")
    lamp.add_interaction(Look())
    lamp.add_interaction(TurnOn())
    lamp.add_interaction(TurnOff())
    scene.add_element(lamp)

    # Objekt 3: En telefon (kan plockas upp)
    phone = GameObject("phone")
    phone.add_interaction(Look())
    phone.add_interaction(PickUp())
    phone.add_interaction(Taste())
    scene.add_element(phone)

    # Karaktar: En sekreterare som spelaren kan prata med
    secretary = Character("secretary", "Hello! How can I help you today?")
    secretary.add_response("murder", "secretary says: It happened last Tuesday night.")
    secretary.add_response("phone", "secretary says: Here, take this evidence phone!")
    secretary.add_response("clue", "secretary says: Check the desk drawer for clues.")

    # Sekreteraren erbjuder ett hemligt dokument
    secret_doc = GameObject("secret document")
    secret_doc.add_interaction(Look())
    secretary.set_offer(secret_doc)

    scene.add_element(secretary)

    return scene


def create_inventory_scene():
    """Skapar inventariet med ett startobjekt."""
    inventory = Inventory()

    # Spelaren börjar med en anteckningsbok
    notebook = GameObject("notebook")
    notebook.add_interaction(Look())
    notebook.add_interaction(Drop())
    inventory.add_object(notebook)

    return inventory
