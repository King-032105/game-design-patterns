# game.py
# Implementation based on Refactored Class Diagram - Interact with Object + Interact with Character
# Design used: Refactored Class Diagram according to Design Patterns


# Strategy Pattern - InteractionType interface
class InteractionType:
    def execute(self, target):
        raise NotImplementedError
    def needs_options(self):
        return False

class Look(InteractionType):
    def execute(self, target):
        status = ""
        if hasattr(target, "is_on"):
            status = " It is currently ON." if target.is_on else " It is currently OFF."
        return f"You look at {target.name}.{status}"

class Open(InteractionType):
    def execute(self, target):
        return f"You open {target.name}."

class Move(InteractionType):
    def execute(self, target):
        return f"You move {target.name}."

class TurnOn(InteractionType):
    def execute(self, target):
        target.is_on = True
        return f"You turn on {target.name}."

class TurnOff(InteractionType):
    def execute(self, target):
        target.is_on = False
        return f"You turn off {target.name}."

class Taste(InteractionType):
    def execute(self, target):
        return f"You taste {target.name}."

class PickUp(InteractionType):
    def execute(self, target):
        return f"You pick up {target.name}."

class Drop(InteractionType):
    def execute(self, target):
        return f"You drop {target.name}."


# GameElement - basklass for alla element i spelet
class GameElement:
    def __init__(self, name):
        self.name = name


# GameObject - Context i Strategy Pattern
class GameObject(GameElement):
    def __init__(self, name):
        super().__init__(name)
        self.interactions = []
        self.is_on = False

    def add_interaction(self, interaction_type):
        self.interactions.append(interaction_type)

    def get_interactions(self):
        return self.interactions

    def do_interaction(self, interaction_type):
        return interaction_type.execute(self)


# Character - en karaktar som spelaren kan prata med
class Character(GameElement):
    def __init__(self, name, greeting):
        super().__init__(name)
        self.greeting = greeting
        self.responses = {}
        self.offer = None

    def add_response(self, keyword, response):
        self.responses[keyword.lower()] = response

    def set_offer(self, game_object):
        self.offer = game_object

    def respond(self, question):
        question_lower = question.lower()
        for keyword, response in self.responses.items():
            if keyword in question_lower:
                return response
        return f"{self.name} says: I don't know about that."


# Scene - en plats i spelet
class Scene(GameElement):
    def __init__(self, name):
        super().__init__(name)
        self.elements = []

    def add_element(self, element):
        self.elements.append(element)

    def list_elements(self):
        return self.elements

    def has_element(self, name):
        return any(e.name == name for e in self.elements)

    def get_element(self, name):
        for e in self.elements:
            if e.name == name:
                return e
        return None


# Inventory - spelarens ryggsack
class Inventory(Scene):
    def __init__(self):
        super().__init__("Inventory")

    def add_object(self, game_object):
        self.elements.append(game_object)

    def remove_object(self, name):
        element = self.get_element(name)
        if element:
            self.elements.remove(element)
            return element
        return None


# GameObjectRepository - central plats for alla objekt
class GameObjectRepository:
    def __init__(self):
        self._objects = {}

    def add_object(self, game_object):
        self._objects[game_object.name] = game_object

    def get_object(self, name):
        return self._objects.get(name, None)


# Singleton - EventManager - det finns bara EN i hela systemet
class EventManager:
    _instance = None

    def __init__(self):
        self._events = []

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = EventManager()
        return cls._instance

    def create_event(self, condition, event):
        self._events.append((condition, event))

    def trigger_events(self, condition):
        return [e for c, e in self._events if c == condition]


# Use Case Controllers
class UseCaseController:
    def execute(self):
        raise NotImplementedError


class InteractWithObjectController(UseCaseController):
    def __init__(self, scene, repository, inventory):
        self.scene = scene
        self.repository = repository
        self.inventory = inventory  # Behövs för att flytta objekt vid PickUp
        self.current_object = None
        self.current_interaction = None
        self.interaction_options = None

    def select_game_object(self, name):
        if not self.scene.has_element(name):
            return None
        self.current_object = self.scene.get_element(name)
        return self.current_object

    def select_interaction(self, interaction_type):
        if self.current_object is None:
            return False
        if interaction_type not in self.current_object.get_interactions():
            return False
        self.current_interaction = interaction_type
        return True

    def set_interaction_options(self, options):
        self.interaction_options = options

    def start_interaction(self):
        if self.current_object is None or self.current_interaction is None:
            return None
        result = self.current_object.do_interaction(self.current_interaction)
        # Om spelaren plockar upp objektet, flytta det till inventariet
        if isinstance(self.current_interaction, PickUp):
            self.scene.elements.remove(self.current_object)
            self.inventory.add_object(self.current_object)
        # Om spelaren droppar objektet, flytta det till scenen
        if isinstance(self.current_interaction, Drop):
            if self.inventory.has_element(self.current_object.name):
                self.inventory.elements.remove(self.current_object)
                self.scene.add_element(self.current_object)
        return result

    def execute(self):
        pass


class InteractWithCharacterController(UseCaseController):
    def __init__(self, scene, inventory):
        self.scene = scene
        self.inventory = inventory
        self.current_character = None
        self.conversation_active = False

    def select_character(self, name):
        element = self.scene.get_element(name)
        if element is None or not isinstance(element, Character):
            return None
        self.current_character = element
        return self.current_character

    def initiate_conversation(self):
        if self.current_character is None:
            return None
        self.conversation_active = True
        return f"{self.current_character.name} says: {self.current_character.greeting}"

    def send_query(self, question):
        if not self.conversation_active or self.current_character is None:
            return None
        return self.current_character.respond(question)

    def accept_offer(self):
        if self.current_character is None or self.current_character.offer is None:
            return None
        obj = self.current_character.offer
        self.inventory.add_object(obj)
        self.current_character.offer = None
        return f"You received {obj.name} and added it to your inventory."

    def end_conversation(self):
        self.conversation_active = False
        name = self.current_character.name if self.current_character else "character"
        self.current_character = None
        return f"You end the conversation with {name}."

    def execute(self):
        pass


# Game - startar spelet och valjer use case
class Game:
    def __init__(self):
        self.repository = GameObjectRepository()
        self.current_scene = None
        self.inventory = Inventory()

    def set_scene(self, scene):
        self.current_scene = scene

    def select_use_case(self, name):
        if name == "InteractWithObject":
            return InteractWithObjectController(self.current_scene, self.repository, self.inventory)
        if name == "InteractWithCharacter":
            return InteractWithCharacterController(self.current_scene, self.inventory)
        return None
