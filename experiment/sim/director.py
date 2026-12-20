"""Sim director: wind and gusts on the drone, the chase camera and target markers.

Talks to Gazebo through gz-transport; runs in the experiment environment, which sees the
Gazebo Python bindings of the PX4 setup. All forces are known and exposed to the flight
recorder, so the disturbance is a logged, controlled cause.
"""
from dataclasses import dataclass, field
import math
import multiprocessing as mp
import queue
import threading
import time

import numpy as np
from gz.msgs10.boolean_pb2 import Boolean
from gz.msgs10.entity_factory_pb2 import EntityFactory
from gz.msgs10.entity_pb2 import Entity
from gz.msgs10.entity_wrench_pb2 import EntityWrench
from gz.msgs10.pose_pb2 import Pose
from gz.msgs10.pose_v_pb2 import Pose_V
from gz.transport13 import Node

from sim import course

AIR_DENSITY = 1.225   # kg/m^3
DRAG_AREA = 0.15      # drag coefficient x frontal area of the X500 frame, m^2 (assumed)
UPDATE_HZ = 30
WRENCH_RESET_S = 1.0
CHASE_TOPIC = '/pilot/chase/image'


@dataclass
class WindState:
    speed: float = 0.0        # m/s, mean + turbulence + gust
    direction: float = 0.0    # rad, direction the air moves to (ENU, 0 = east)
    gust: float = 0.0         # m/s, discrete gust part
    force: tuple = (0.0, 0.0)  # N, horizontal force applied to the drone (east, north)


class Wind:
    """Mean wind with turbulence (Ornstein-Uhlenbeck) and discrete 1-cosine gusts."""

    def __init__(self, mean, gust_peak, rng):
        self.mean, self.peak, self.rng = mean, gust_peak, rng
        self.direction = rng.uniform(0, 2 * math.pi)
        self.turbulence = 0.0
        self.sigma, self.tau = 0.15 * gust_peak, 2.0
        self.gust = None                       # (start, duration, amplitude)
        self.next_gust = rng.uniform(8, 20)

    def step(self, t, dt):
        if self.mean == 0 and self.peak == 0:
            return 0.0, self.direction, 0.0
        noise = self.rng.normal() * math.sqrt(dt)
        self.turbulence += -self.turbulence / self.tau * dt + self.sigma * math.sqrt(2 / self.tau) * noise
        self.direction += self.rng.normal(0, 0.02) * math.sqrt(dt)
        gust = 0.0
        if self.gust is None and t >= self.next_gust:
            self.gust = (t, self.rng.uniform(2, 5), self.rng.uniform(0.5, 1.0) * self.peak)
        if self.gust is not None:
            start, duration, amplitude = self.gust
            phase = (t - start) / duration
            if phase >= 1:
                self.gust, self.next_gust = None, t + self.rng.uniform(8, 20)
            else:
                gust = amplitude / 2 * (1 - math.cos(2 * math.pi * phase))
        return max(0.0, self.mean + self.turbulence + gust), self.direction, gust


def _quaternion(yaw, pitch):
    """Rotation about z by yaw, then about y by pitch (positive looks down)."""
    cy, sy, cp, sp = math.cos(yaw / 2), math.sin(yaw / 2), math.cos(pitch / 2), math.sin(pitch / 2)
    return cy * cp, -sy * sp, cy * sp, sy * cp


CHASE_SDF = f"""<?xml version="1.0"?><sdf version="1.9"><model name="chase_cam"><static>true</static>
<link name="link"><sensor name="camera" type="camera"><always_on>1</always_on><update_rate>30</update_rate>
<topic>{CHASE_TOPIC}</topic><camera><horizontal_fov>1.4</horizontal_fov>
<image><width>640</width><height>480</height></image><clip><near>0.1</near><far>1500</far></clip>
</camera></sensor></link></model></sdf>"""

TARGET_SDF = """<?xml version="1.0"?><sdf version="1.9"><model name="{name}"><static>true</static>
<pose>{x:.2f} {y:.2f} {z:.2f} 0 0 0</pose><link name="link"><visual name="v">
<geometry><sphere><radius>0.45</radius></sphere></geometry>
<material><ambient>1 0 0.8 1</ambient><diffuse>1 0 0.8 1</diffuse><emissive>0.6 0 0.5 1</emissive></material>
</visual></link></model></sdf>"""


def _service_worker(world, jobs):
    """Runs Gazebo service calls in a separate process.

    The Python bindings keep the interpreter lock during a service call, while the reply needs
    the transport thread that also delivers subscription callbacks; in a process with
    subscriptions this deadlocks until the timeout. This process has no subscriptions.
    """
    node = Node()
    while True:
        job = jobs.get()
        latest_pose = None
        while job is not None and job[0] == 'pose':       # only the newest camera pose matters
            latest_pose = job
            try:
                job = jobs.get_nowait()
            except queue.Empty:
                job = None
        for j in (latest_pose, job):
            if j is None:
                continue
            kind = j[0]
            if kind == 'stop':
                return
            if kind == 'pose':
                _, name, position, q = j
                req = Pose()
                req.name = name
                req.position.x, req.position.y, req.position.z = position
                req.orientation.w, req.orientation.x, req.orientation.y, req.orientation.z = q
                node.request(f'/world/{world}/set_pose', req, Pose, Boolean, 500)
            elif kind == 'create':
                req = EntityFactory()
                req.sdf = j[1]
                node.request(f'/world/{world}/create', req, EntityFactory, Boolean, 3000)
            elif kind == 'remove':
                req = Entity()
                req.name, req.type = j[1], Entity.MODEL
                node.request(f'/world/{world}/remove', req, Entity, Boolean, 3000)


@dataclass
class DronePose:
    position: np.ndarray = field(default_factory=lambda: np.zeros(3))
    velocity: np.ndarray = field(default_factory=lambda: np.zeros(3))
    yaw: float = 0.0
    stamp: float = 0.0


class SimDirector:
    def __init__(self, world, level, seed=None, chase=True):
        self.world, self.level = world, level
        name = world.split('_')
        self.variant = name[1] if name[0] == 'course' and len(name) > 1 else None   # gives the ground height
        self.rng = np.random.default_rng(seed)
        self.wind = Wind(level.wind_mean, level.gust_peak, self.rng)
        self.wind_state = WindState(direction=self.wind.direction)
        self.drone = DronePose()
        self.model = None                    # drone model name, found on the pose topic
        self.applied = np.zeros(2)           # total persistent force currently on the drone
        self.chase = chase
        self.chase_yaw = None
        self.targets = {}
        self.node = Node()
        self._lock = threading.Lock()
        self._running = False
        self.node.subscribe(Pose_V, f'/world/{world}/dynamic_pose/info', self._on_pose)
        self.wrench_pub = self.node.advertise(f'/world/{world}/wrench/persistent', EntityWrench)
        self.clear_pub = self.node.advertise(f'/world/{world}/wrench/clear', Entity)
        self._last_reset = 0.0

    # -- Gazebo input
    def _on_pose(self, msg):
        # simulation time of the sample: host arrival times bunch up and would distort the velocity
        now = msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9
        for p in msg.pose:
            if self.model is None and p.name.startswith('x500'):
                self.model = p.name
            if p.name != self.model:
                continue
            pos = np.array([p.position.x, p.position.y, p.position.z])
            q = p.orientation
            yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
            with self._lock:
                dt = now - self.drone.stamp
                if 1e-3 < dt < 0.5:
                    vel = (pos - self.drone.position) / dt
                    self.drone.velocity = 0.7 * self.drone.velocity + 0.3 * vel
                self.drone.position, self.drone.yaw, self.drone.stamp = pos, yaw, now

    def wait_for_drone(self, timeout=10.0):
        end = time.time() + timeout
        while self.model is None and time.time() < end:
            time.sleep(0.05)
        return self.model is not None

    # -- wind
    def _publish_force(self, force):
        msg = EntityWrench()
        msg.entity.name, msg.entity.type = self.model, Entity.MODEL
        msg.wrench.force.x, msg.wrench.force.y = float(force[0]), float(force[1])
        self.wrench_pub.publish(msg)

    def _apply_force(self, force):
        """Persistent wrenches add up in Gazebo, so only the change is sent.

        Every change stays in Gazebo's list of persistent wrenches and is summed on each physics
        step; a long list slows the whole simulation (real-time factor 0.17 after a few minutes).
        Once a second the list is cleared and the current force set as one entry.
        """
        now = time.time()
        if now - self._last_reset > WRENCH_RESET_S:
            entity = Entity()
            entity.name, entity.type = self.model, Entity.MODEL
            self.clear_pub.publish(entity)
            time.sleep(0.03)            # a few physics steps, so the clear is applied before the new force
            self._publish_force(force)
            self.applied, self._last_reset = force, now
            return
        delta = force - self.applied
        if not np.any(np.abs(delta) > 1e-4):
            return
        self._publish_force(delta)
        self.applied = force

    def _update_wind(self, t, dt):
        speed, direction, gust = self.wind.step(t, dt)
        wind = speed * np.array([math.cos(direction), math.sin(direction)])
        with self._lock:
            relative = wind - self.drone.velocity[:2]
            airborne = self.drone.position[2] - self._ground(*self.drone.position[:2]) > 0.3
        force = 0.5 * AIR_DENSITY * DRAG_AREA * np.linalg.norm(relative) * relative if airborne else np.zeros(2)
        self._apply_force(force)
        self.wind_state = WindState(speed, direction, gust, (float(force[0]), float(force[1])))

    def _ground(self, x, y):
        return course.ground(self.variant, float(x), float(y)) if self.variant else 0.0

    # -- Gazebo services, through the worker process
    def _spawn(self, sdf):
        self.jobs.put(('create', sdf))
        return True

    def _remove(self, name):
        self.jobs.put(('remove', name))

    def _set_pose(self, name, position, quaternion):
        self.jobs.put(('pose', name, tuple(float(v) for v in position), quaternion))

    def _update_chase(self, dt):
        with self._lock:
            pos, yaw = self.drone.position.copy(), self.drone.yaw
        if self.chase_yaw is None:
            self.chase_yaw = yaw
        # follow the heading with a lag, along the shortest way round
        error = math.atan2(math.sin(yaw - self.chase_yaw), math.cos(yaw - self.chase_yaw))
        self.chase_yaw += error * min(1.0, dt / 0.4)
        back = np.array([math.cos(self.chase_yaw), math.sin(self.chase_yaw), 0.0])
        cam = pos - 4.0 * back + np.array([0, 0, 1.6])
        cam[2] = max(cam[2], self._ground(cam[0], cam[1]) + 0.5)
        self._set_pose('chase_cam', cam, _quaternion(self.chase_yaw, math.radians(14)))

    # -- targets for the spotting task (D6)
    def spawn_target(self, name, ahead=(12, 20), side=4.0, height=(1.0, 4.0)):
        """Place a marker ahead of the drone, inside the camera view. Returns its position."""
        with self._lock:
            pos, yaw = self.drone.position.copy(), self.drone.yaw
        d, s, z = self.rng.uniform(*ahead), self.rng.uniform(-side, side), self.rng.uniform(*height)
        x = pos[0] + d * math.cos(yaw) - s * math.sin(yaw)
        y = pos[1] + d * math.sin(yaw) + s * math.cos(yaw)
        z += self._ground(x, y)                 # the height drawn is above the ground at the marker
        if self._spawn(TARGET_SDF.format(name=name, x=x, y=y, z=z)):
            self.targets[name] = (x, y, z)
            return x, y, z
        return None

    def remove_target(self, name):
        if self.targets.pop(name, None) is not None:
            self._remove(name)

    # -- lifecycle
    def start(self):
        ctx = mp.get_context('spawn')
        self.jobs = ctx.Queue()
        self.worker = ctx.Process(target=_service_worker, args=(self.world, self.jobs), daemon=True)
        self.worker.start()
        if not self.wait_for_drone():
            raise RuntimeError(f'no drone in Gazebo world {self.world}')
        if self.chase:
            self._remove('chase_cam')
            self._spawn(CHASE_SDF)
        self._running = True
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        t0 = last = time.time()
        while self._running:
            now = time.time()
            dt = now - last
            last = now
            self._update_wind(now - t0, dt)
            if self.chase:
                self._update_chase(dt)
            time.sleep(max(0.0, 1 / UPDATE_HZ - (time.time() - now)))

    def stop(self):
        self._running = False
        time.sleep(2 / UPDATE_HZ)
        entity = Entity()
        entity.name, entity.type = self.model, Entity.MODEL
        self.clear_pub.publish(entity)          # no wind force and no wrench entries left behind
        self.applied = np.zeros(2)
        for name in list(self.targets):
            self.remove_target(name)
        if self.chase:
            self._remove('chase_cam')
        self.jobs.put(('stop',))
        self.worker.join(timeout=5)
