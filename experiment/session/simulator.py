"""Starts and stops PX4 SITL with Gazebo for one course world, and checks QGroundControl.

Each flight gets a fresh simulator: the world holds the gates of one variant and level, and a
fresh start also resets the battery, the estimator and the wind state.

The course is also stored in PX4 as a mission plan, so QGroundControl draws the gates, the
delivery point and the landing on its map. QGroundControl 5.1.5 reads the plan of a vehicle only
once, when QGroundControl itself has just started and PX4 connects: a plan changed later is not
drawn again, and neither is the plan of a restarted PX4 (both tested). PX4 keeps its plan over a
restart. So the plan of the next world is stored in the simulator that is about to be stopped
(when there is none, the new simulator gets the plan and is started once more), and
QGroundControl is started anew together with a simulator whose course differs from the one it shows.

A start can freeze: PX4 runs its start-up script command by command through its own command server,
and once in a while a command is accepted and never answered (seen on 20 Dec 2026 before flight 34:
the script stopped at a "param set-default", Gazebo was never started, the log stood still for nine
minutes). So a start whose log has been silent for STALL_S seconds is stopped and made again.
"""
import os
from pathlib import Path
import signal
import subprocess
import time

SIM_SCRIPT = Path.home() / 'tools' / 'px4-sim.sh'
QGC_APP = Path.home() / 'tools' / 'qgc' / 'QGroundControl.app'
PLAN_MARK = Path.home() / 'tools' / 'PX4-Autopilot' / 'build' / 'px4_sitl_default' / 'rootfs' / 'course_plan.txt'
READY = 'Ready for takeoff'
NO_GCS = 'No connection to the GCS'
STALL_S = 75        # a world loads in 18 to 30 s and the log is silent meanwhile
RESTARTS = 2        # automatic new starts of one flight's simulator, then the pilot decides


class Simulator:
    def __init__(self, log_path):
        self.log_path = Path(log_path)
        self.proc = None
        self.world = None
        self.started = None
        self._log = None
        self._plan_due = None           # variant whose plan PX4 still needs (then one more start)
        self._qgc_shows = None          # variant QGroundControl has read (unknown at first)
        self.restarts = 0               # automatic new starts after a frozen one (this flight)
        self.stalls = []                # what the log ended with at each frozen start

    # -- the course as a plan in PX4 (drawn by QGroundControl)
    @staticmethod
    def _stored_plan():
        return PLAN_MARK.read_text().strip() if PLAN_MARK.exists() else None

    def _store_plan(self, variant):
        """Upload the plan of a course variant to the running PX4. Only while no pilot console runs
        (the same MAVLink port)."""
        from flight.bridge import MavLink
        try:
            mav = MavLink()
            try:
                ok = mav.wait_autopilot(timeout=4) and mav.upload_plan(variant)
            finally:
                mav.conn.close()
        except OSError:
            ok = False
        if ok and PLAN_MARK.parent.exists():
            PLAN_MARK.write_text(variant + '\n')
        return ok

    def start(self, world):
        variant = world.split('_')[1]
        if self._stored_plan() != variant and self.status() == 'ready':
            self._store_plan(variant)               # into the simulator that is stopped now
        self._plan_due = variant if self._stored_plan() != variant else None
        self.restarts, self.stalls = 0, []
        self._launch(world)

    def _launch(self, world):
        self.stop()
        stop_leftovers()
        variant = world.split('_')[1]
        if self._plan_due is None and self._qgc_shows != variant:
            close_qgc()                             # it reads the plan again when it starts
            self._qgc_shows = variant
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._log = open(self.log_path, 'w')
        env = dict(os.environ, HEADLESS='1')
        # own process group, so PX4, make and the Gazebo server stop together
        self.proc = subprocess.Popen(['bash', str(SIM_SCRIPT), 'gz_x500_mono_cam', world],
                                     stdout=self._log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                     env=env, start_new_session=True)
        self.world, self.started = world, time.time()
        open_qgc()

    def status(self):
        """'off', 'starting', 'no_gcs' (PX4 waits for QGroundControl), 'ready', 'failed' (the
        simulator has ended) or 'stuck' (frozen again after the automatic new starts)."""
        if self.proc is None:
            return 'off'
        if self.proc.poll() is not None:
            return 'failed'
        text = self.log_path.read_text(errors='replace') if self.log_path.exists() else ''
        if READY in text:
            if self._plan_due:                      # no earlier simulator could take the plan
                variant, self._plan_due = self._plan_due, None
                if self._store_plan(variant):
                    self._launch(self.world)        # QGroundControl reads it on the new connection
                    return 'starting'
            return 'ready'
        if NO_GCS in text and time.time() - self.started > 25:
            return 'no_gcs'
        if self.silent_s() > STALL_S:
            if self.restarts >= RESTARTS:
                return 'stuck'
            lines = text.strip().splitlines()
            self.stalls.append({'after_s': round(time.time() - self.started),
                                'last_line': lines[-1][:200] if lines else ''})
            self.restarts += 1
            self._launch(self.world)
        return 'starting'

    def silent_s(self):
        """Seconds since the simulator last wrote to its log (or since it was started)."""
        last = self.started or time.time()
        if self.log_path.exists():
            last = max(last, self.log_path.stat().st_mtime)
        return time.time() - last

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
    return subprocess.run(['pgrep', '-x', 'QGroundControl'], capture_output=True).returncode == 0


def open_qgc():
    """Start QGroundControl if it is not running, without taking the keyboard focus."""
    if not qgc_running():
        subprocess.Popen(['open', '-g', str(QGC_APP)])


def close_qgc():
    """Stop QGroundControl. A plain quit asks for confirmation while a vehicle is known, so the
    process is ended; it keeps no state that would be lost."""
    subprocess.run(['pkill', '-x', 'QGroundControl'], capture_output=True)
    end = time.time() + 1.5
    while qgc_running() and time.time() < end:
        time.sleep(0.1)
    subprocess.run(['pkill', '-9', '-x', 'QGroundControl'], capture_output=True)
    while qgc_running():
        time.sleep(0.1)
