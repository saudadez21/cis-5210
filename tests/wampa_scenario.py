"""Run a Wampa World check with the assignment modules on the import path."""

import random
import sys
from contextlib import redirect_stdout
from itertools import combinations
from os import devnull

import scenarios
from wampa_world import WampaWorld


def check_handout_examples() -> str:
    world = WampaWorld(scenarios.S1)
    agent = world.agent
    kb = agent.KB
    assert agent.adjacent_rooms((2, 3)) == {(1, 3), (3, 3), (2, 2), (2, 4)}

    agent.record_percepts(world.get_percepts(), agent.loc)
    agent.inference_algorithm()
    assert agent.enumerate_possible_worlds(
        kb.all_rooms, kb.safe_rooms, kb.walls
    ) == {(frozenset(), None)}

    world.take_action("forward")
    agent.record_percepts(world.get_percepts(), agent.loc)
    worlds = agent.enumerate_possible_worlds(
        kb.all_rooms, kb.safe_rooms, kb.walls
    )
    rooms = {(-1, 1), (0, 2), (1, 1)}
    expected = {
        (frozenset(pits), wampa)
        for count in range(4)
        for pits in combinations(rooms, count)
        for wampa in (rooms - set(pits)) | {None}
    }
    assert worlds == expected, "Step 1 must enumerate all 20 worlds."
    assert agent.find_model_of_KB(worlds) == {
        (frozenset(), room) for room in rooms
    }
    assert agent.find_model_of_query("wampa_in_room", (0, 2), worlds) == {
        model for model in expected if model[1] == (0, 2)
    }

    for action in ("left", "left", "forward", "left", "forward"):
        agent.inference_algorithm()
        world.take_action(action)
        agent.record_percepts(world.get_percepts(), agent.loc)
    assert agent.loc == (1, 0)
    worlds = agent.enumerate_possible_worlds(
        kb.all_rooms, kb.safe_rooms, kb.walls
    )
    assert agent.find_model_of_KB(worlds) == {
        (frozenset(pits), wampa)
        for pits in (((1, -1),), ((2, 0),), ((2, 0), (1, -1)))
        for wampa in ((-1, 1), (0, 2))
    }
    return "Adjacency and all S1 model examples match."


def play_scenario(name: str, step_limit: int) -> str:
    random.seed(5210)
    with open(devnull, "w") as output, redirect_stdout(output):
        world = WampaWorld(getattr(scenarios, name))
        agent = world.agent
        for step in range(1, step_limit + 1):
            agent.record_percepts(world.get_percepts(), agent.loc)
            agent.inference_algorithm()
            world.take_action(agent.choose_next_action())

            location = world.get_location()
            if location in world.pits or (
                world.wampaAlive and location == world.wampa
            ):
                raise SystemExit(f"Hit a hazard at {location} on step {step}.")

            if not world.is_playing:
                if agent.has_luke and agent.loc == (0, 0):
                    score = agent.score
                    return f"Rescued Luke in {step} steps (score {score})."
                raise SystemExit(f"Game ended on step {step} without rescue.")

    raise SystemExit(
        f"Agent still playing after {step_limit} steps "
        f"(room {agent.loc}, score {agent.score})."
    )


if __name__ == "__main__":
    scenario_name, limit = sys.argv[1:]
    if scenario_name == "handout":
        print(check_handout_examples())
    else:
        print(play_scenario(scenario_name, int(limit)))
