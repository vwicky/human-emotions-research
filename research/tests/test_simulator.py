"""A frozen simulator start is made again by itself, and only a limited number of times."""
import os
import sys
import time
from pathlib import Path

EXPERIMENT = Path(__file__).resolve().parents[2] / "experiment"
sys.path.insert(0, str(EXPERIMENT))

from session import simulator  # noqa: E402


class Running:
    def poll(self):
        return None


def frozen(tmp_path, text, silent_s):
    sim = simulator.Simulator(tmp_path / "sim.log")
    sim.log_path.write_text(text)
    old = time.time() - silent_s
    os.utime(sim.log_path, (old, old))
    sim.proc, sim.world, sim.started = Running(), "course_f_medium", old
    launched = []

    def launch(world):
        launched.append(world)
        sim.started = time.time()

    sim._launch = launch
    return sim, launched


def test_frozen_start_is_made_again_then_given_up(tmp_path):
    sim, launched = frozen(tmp_path, "INFO  [param] selected parameter backup file\n", simulator.STALL_S + 5)
    for attempt in range(simulator.RESTARTS):
        assert sim.status() == "starting"
        assert len(launched) == attempt + 1
        sim.started = time.time() - simulator.STALL_S - 5        # frozen once more
    assert sim.status() == "stuck"
    assert len(launched) == simulator.RESTARTS
    assert sim.stalls[0]["last_line"].endswith("backup file")


def test_slow_but_alive_start_is_left_alone(tmp_path):
    sim, launched = frozen(tmp_path, "INFO  [init] Waiting for Gazebo world...\n", 40)
    assert sim.status() == "starting" and not launched


def test_waiting_for_the_ground_station_is_not_a_freeze(tmp_path):
    sim, launched = frozen(tmp_path, simulator.NO_GCS + "\n", simulator.STALL_S + 60)
    assert sim.status() == "no_gcs" and not launched
