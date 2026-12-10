"""Starts and stops PX4 SITL with Gazebo for one course world, and checks QGroundControl.

Each flight gets a fresh simulator: the world holds the gates of one variant and level, and a
fresh start also resets the battery, the estimator and the wind state.
"""
import os
from pathlib import Path
import signal
import subprocess
import time

SIM_SCRIPT = Path.home() / 'tools' / 'px4-sim.sh'
QGC_APP = Path.home() / 'tools' / 'qgc' / 'QGroundControl.app'
READY = 'Ready for takeoff'
NO_GCS = 'No connection to the GCS'


class Simulator:
    def __init__(self, log_path):
        self.log_path = Path(log_path)
        self.proc = None
        self.world = None
        self.started = None
        self._log = None

    def start(self, world):
        self.stop()
        stop_leftovers()
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._log = open(self.log_path, 'w')
        env = dict(os.environ, HEADLESS='1')
        # own process group, so PX4, make and the Gazebo server stop together
        self.proc = subprocess.Popen(['bash', str(SIM_SCRIPT), 'gz_x500_mono_cam', world],
                                     stdout=self._log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                     env=env, start_new_session=True)
        self.world, self.started = world, time.time()

    def status(self):
        """'off', 'starting', 'no_gcs' (PX4 waits for QGroundControl), 'ready' or 'failed'."""
        if self.proc is None:
            return 'off'
        if self.proc.poll() is not None:
            return 'failed'
        text = self.log_path.read_text(errors='replace') if self.log_path.exists() else ''
        if READY in text:
            return 'ready'
        if NO_GCS in text and time.time() - self.started > 25:
            return 'no_gcs'
        return 'starting'

    def stop(self):
        if self.proc is not None:
            pgid = self.proc.pid             # the group made by start_new_session
            # the launcher may exit on the first signal while the Gazebo server is still shutting
            # down, so the whole group is watched, not only the launcher
            for sig, wait in ((signal.SIGINT, 6), (signal.SIGTERM, 3), (signal.SIGKILL, 2)):
                try:
                    os.killpg(pgid, sig)
                except ProcessLookupError:
                    break
                if _wait_group(pgid, wait):
                    break
            try:
                self.proc.wait(1)
            except subprocess.TimeoutExpired:
                pass
        if self._log:
            self._log.close()
            self._log = None
        self.proc = None
        stop_leftovers()


def _wait_group(pgid, timeout):
    end = time.time() + timeout
    while time.time() < end:
        if subprocess.run(['pgrep', '-g', str(pgid)], capture_output=True).returncode != 0:
            return True
        time.sleep(0.2)
    return False


def stop_leftovers():
    """Gazebo servers or PX4 instances left by an earlier run would take the ports and topics."""
    # exact command shapes of the launcher and its children, so no other process can match
    for pattern in ('^bash .*/tools/px4-sim.sh', '^make px4_sitl', '^gz sim --verbose',
                    'px4_sitl_default/bin/px4 '):
        subprocess.run(['pkill', '-9', '-f', pattern], capture_output=True)
    for _ in range(20):
        if subprocess.run(['pgrep', '-f', 'gz sim --verbose'], capture_output=True).returncode != 0:
            break
        time.sleep(0.2)


def qgc_running():
    return subprocess.run(['pgrep', '-f', 'QGroundControl'], capture_output=True).returncode == 0


def open_qgc():
    if not qgc_running():
        subprocess.Popen(['open', str(QGC_APP)])
