# test_interact_with_object.py
# Unit tests for the "Interact with Object" use case
# Uses: Refactored Class Diagram according to Design Patterns

import unittest
from game import (
    Inventory,
    Game, Scene, GameObject, GameObjectRepository,
    InteractWithObjectController, EventManager,
    Look, Open, Move, TurnOn, TurnOff, Taste, PickUp, Drop
)


def make_test_scene():
    """Helper: creates a test scene with one test object that supports all interactions."""
    scene = Scene("TestScene")
    obj = GameObject("lamp")
    obj.add_interaction(Look())
    obj.add_interaction(Open())
    obj.add_interaction(Move())
    obj.add_interaction(TurnOn())
    obj.add_interaction(TurnOff())
    obj.add_interaction(Taste())
    obj.add_interaction(PickUp())
    obj.add_interaction(Drop())
    scene.add_element(obj)
    return scene, obj


class TestSelectGameObject(unittest.TestCase):
    """Tests for Step 1: Player selects a game object."""

    def setUp(self):
        self.scene, self.obj = make_test_scene()
        self.game = Game()
        self.game.set_scene(self.scene)
        self.controller = self.game.select_use_case("InteractWithObject")

    def tearDown(self):
        self.controller = None

    # Positive test
    def test_select_existing_object(self):
        result = self.controller.select_game_object("lamp")
        self.assertIsNotNone(result)
        self.assertEqual(result.name, "lamp")

    # Negative test
    def test_select_nonexistent_object(self):
        result = self.controller.select_game_object("chair")
        self.assertIsNone(result)


class TestSelectInteraction(unittest.TestCase):
    """Tests for Step 2: Player selects an interaction."""

    def setUp(self):
        self.scene, self.obj = make_test_scene()
        self.game = Game()
        self.game.set_scene(self.scene)
        self.controller = self.game.select_use_case("InteractWithObject")
        self.controller.select_game_object("lamp")
        self.look = self.obj.get_interactions()[0]  # Look

    def tearDown(self):
        self.controller = None

    # Positive test
    def test_select_valid_interaction(self):
        result = self.controller.select_interaction(self.look)
        self.assertTrue(result)

    # Negative test
    def test_select_interaction_without_object(self):
        fresh_controller = InteractWithObjectController(self.scene, GameObjectRepository(), Inventory())
        result = fresh_controller.select_interaction(self.look)
        self.assertFalse(result)

    # Negative test
    def test_select_interaction_not_on_object(self):
        other_interaction = Look()  # A new Look not added to the object
        obj2 = GameObject("box")  # box has no interactions
        self.scene.add_element(obj2)
        self.controller.select_game_object("box")
        result = self.controller.select_interaction(other_interaction)
        self.assertFalse(result)


class TestStartInteraction(unittest.TestCase):
    """Tests for Step 4: System executes the interaction."""

    def setUp(self):
        self.scene, self.obj = make_test_scene()
        self.game = Game()
        self.game.set_scene(self.scene)
        self.controller = self.game.select_use_case("InteractWithObject")
        self.controller.select_game_object("lamp")
        self.interactions = self.obj.get_interactions()

    def tearDown(self):
        self.controller = None

    def _pick_interaction(self, interaction_class):
        for i in self.interactions:
            if isinstance(i, interaction_class):
                return i
        return None

    # Positive tests - one for each interaction type

    def test_look(self):
        self.controller.select_interaction(self._pick_interaction(Look))
        result = self.controller.start_interaction()
        self.assertIn("look at lamp", result)

    def test_open(self):
        self.controller.select_interaction(self._pick_interaction(Open))
        result = self.controller.start_interaction()
        self.assertIn("open lamp", result)

    def test_move(self):
        self.controller.select_interaction(self._pick_interaction(Move))
        result = self.controller.start_interaction()
        self.assertIn("move lamp", result)

    def test_turn_on(self):
        self.controller.select_interaction(self._pick_interaction(TurnOn))
        result = self.controller.start_interaction()
        self.assertIn("turn on lamp", result)
        self.assertTrue(self.obj.is_on)

    def test_turn_off(self):
        self.obj.is_on = True  # lamp is on first
        self.controller.select_interaction(self._pick_interaction(TurnOff))
        result = self.controller.start_interaction()
        self.assertIn("turn off lamp", result)
        self.assertFalse(self.obj.is_on)

    def test_taste(self):
        self.controller.select_interaction(self._pick_interaction(Taste))
        result = self.controller.start_interaction()
        self.assertIn("taste lamp", result)

    def test_pick_up(self):
        self.controller.select_interaction(self._pick_interaction(PickUp))
        result = self.controller.start_interaction()
        self.assertIn("pick up lamp", result)

    def test_drop(self):
        self.controller.select_interaction(self._pick_interaction(Drop))
        result = self.controller.start_interaction()
        self.assertIn("drop lamp", result)

    # Negative test
    def test_start_interaction_without_selecting_object_or_interaction(self):
        fresh_controller = InteractWithObjectController(self.scene, GameObjectRepository(), Inventory())
        result = fresh_controller.start_interaction()
        self.assertIsNone(result)

    # Positive test - look shows on/off state
    def test_look_shows_on_state(self):
        self.obj.is_on = True
        self.controller.select_interaction(self._pick_interaction(Look))
        result = self.controller.start_interaction()
        self.assertIn("ON", result)

    def test_look_shows_off_state(self):
        self.obj.is_on = False
        self.controller.select_interaction(self._pick_interaction(Look))
        result = self.controller.start_interaction()
        self.assertIn("OFF", result)


class TestEventManagerSingleton(unittest.TestCase):
    """Test that EventManager is a Singleton."""

    def setUp(self):
        # Reset singleton before each test
        EventManager._instance = None

    def tearDown(self):
        EventManager._instance = None

    # Positive test
    def test_singleton_returns_same_instance(self):
        em1 = EventManager.get_instance()
        em2 = EventManager.get_instance()
        self.assertIs(em1, em2)

    # Positive test
    def test_create_and_trigger_event(self):
        em = EventManager.get_instance()
        em.create_event("open_drawer", "found_key")
        triggered = em.trigger_events("open_drawer")
        self.assertIn("found_key", triggered)

    # Negative test
    def test_trigger_event_with_wrong_condition(self):
        em = EventManager.get_instance()
        em.create_event("open_drawer", "found_key")
        triggered = em.trigger_events("close_drawer")
        self.assertEqual(triggered, [])


class TestGameSelectUseCase(unittest.TestCase):
    """Test that Game returns the correct controller."""

    def setUp(self):
        self.scene, _ = make_test_scene()
        self.game = Game()
        self.game.set_scene(self.scene)

    def tearDown(self):
        self.game = None

    # Positive test
    def test_select_interact_with_object_use_case(self):
        controller = self.game.select_use_case("InteractWithObject")
        self.assertIsInstance(controller, InteractWithObjectController)

    # Negative test
    def test_select_unknown_use_case(self):
        controller = self.game.select_use_case("UnknownUseCase")
        self.assertIsNone(controller)


if __name__ == "__main__":
    unittest.main()
