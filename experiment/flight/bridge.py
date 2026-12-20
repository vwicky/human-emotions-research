"""Flight bridge: MAVLink link to PX4, gate tracking, error measures and the flight recorder.

Positions are kept in Gazebo world coordinates (ENU: x east, y north, z up), the same frame
as the course file; PX4 reports NED, which is converted on arrival. Every row and event is
stamped with the host clock, the same clock as the webcam and the other signals.
"""
import csv
from dataclasses import asdict, dataclass, field
import json
import math
from pathlib import Path
import struct
import time

import numpy as np
from pymavlink import mavutil

from sim import course

GRAVITY = 9.81
IMPACT_ACCEL = 25.0     # m/s^2 above gravity counted as an impact (collision or hard landing)
NEAR_GATE = 10.0        # m from the gate centre within which a plane crossing counts
PAD_RADIUS = 1.5        # m, landing on the pad
END_DWELL = 3.0         # s on the ground (outside the yard) after which the flight ends
YARD_GRACE = 30.0       # s more allowed on the ground in the yard after the delivery
ON_GROUND = mavutil.mavlink.MAV_LANDED_STATE_ON_GROUND
SIM_ERROR_SPEED = 60.0  # m/s; a multirotor of this size cannot move faster: the physics has failed
SIM_ERROR_DEPTH = -1.0  # m; below the ground the physics has failed too
UPSET_TILT = 70.0       # deg; beyond this the drone is out of control (an upset)
RECOVERED_TILT = 30.0   # deg; back under this the upset counts as recovered
CRASH_TILT = 45.0       # deg; a flight that ends tilted more than this ended on its side or back (a crash)
FLIPPED_AFTER = 3.0     # s beyond the upset tilt without recovery: the drone lies flipped, it will not fly again
FORCE_DISARM = 21196    # PX4's magic number: disarm in any state (a flipped drone does not count as landed)


# ---------------------------------------------------------------- MAVLink

@dataclass
class VehicleState:
    mode: str = '?'
    armed: bool = False
    position: np.ndarray = field(default_factory=lambda: np.zeros(3))   # ENU, m
    velocity: np.ndarray = field(default_factory=lambda: np.zeros(3))   # ENU, m/s
    attitude: tuple = (0.0, 0.0, 0.0)       # roll, pitch, yaw (rad, PX4 convention)
    rates: tuple = (0.0, 0.0, 0.0)          # roll, pitch, yaw rate (rad/s)
    accel: float = GRAVITY                  # magnitude of the measured acceleration, m/s^2
    battery: float = -1.0                   # remaining, %
    landed: int = 0                         # MAV_LANDED_STATE: 1 on ground, 2 in air, 3 takeoff, 4 landing
    boot_ms: int = 0
    messages: list = field(default_factory=list)
    ground: float = 0.0                     # height of the ground under the drone, m above the start pad

    @property
    def height(self):
        """Height above the ground under the drone, m. On level ground it is the z of the position;
        on the hill route the two differ, and everything that means 'how high am I' uses this."""
        return float(self.position[2]) - self.ground


class MavLink:
    """Connection on PX4's offboard port; sends stick input like a ground station joystick."""

    def __init__(self, url='udpin:0.0.0.0:14540'):
        self.conn = mavutil.mavlink_connection(url, source_system=255, source_component=190)
        self.state = VehicleState()
        self.variant = None                 # course variant of the flight (set by Flight): gives the ground

    def wait_autopilot(self, timeout=30):
        end = time.time() + timeout
        while time.time() < end:
            hb = self.conn.recv_match(type='HEARTBEAT', blocking=True, timeout=1)
            if hb and hb.autopilot == mavutil.mavlink.MAV_AUTOPILOT_PX4 and hb.get_srcComponent() == 1:
                self.conn.target_system, self.conn.target_component = hb.get_srcSystem(), 1
                return True
        return False

    def poll(self):
        s = self.state
        while (m := self.conn.recv_match(blocking=False)) is not None:
            kind = m.get_type()
            if kind == 'HEARTBEAT' and m.get_srcComponent() == 1 and m.autopilot == mavutil.mavlink.MAV_AUTOPILOT_PX4:
                s.mode = mavutil.mode_string_v10(m)
                s.armed = bool(m.base_mode & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED)
            elif kind == 'LOCAL_POSITION_NED':
                s.position = np.array([m.y, m.x, -m.z])
                s.ground = course.ground(self.variant, m.y, m.x) if self.variant else 0.0
                s.velocity = np.array([m.vy, m.vx, -m.vz])
                s.boot_ms = m.time_boot_ms
            elif kind == 'ATTITUDE':
                s.attitude = (m.roll, m.pitch, m.yaw)
                s.rates = (m.rollspeed, m.pitchspeed, m.yawspeed)
            elif kind == 'HIGHRES_IMU':
                s.accel = math.sqrt(m.xacc ** 2 + m.yacc ** 2 + m.zacc ** 2)
            elif kind == 'SYS_STATUS':
                s.battery = m.battery_remaining
            elif kind == 'EXTENDED_SYS_STATE':
                s.landed = m.landed_state
            elif kind == 'STATUSTEXT':
                s.messages.append((time.time(), m.text, m.severity))

    def sticks(self, pitch, roll, climb, yaw):
        """All in -1..1; climb 0 holds the height in Position mode."""
        c = self.conn
        c.mav.manual_control_send(c.target_system, int(pitch * 1000), int(roll * 1000),
                                  int(500 + climb * 500), int(yaw * 1000), 0)

    def param_set(self, name, value):
        """Set a float parameter of PX4 (used for the simulated battery)."""
        c = self.conn
        c.mav.param_set_send(c.target_system, c.target_component, name.encode(), float(value),
                             mavutil.mavlink.MAV_PARAM_TYPE_REAL32)

    def param_set_int(self, name, value):
        """Set an integer parameter of PX4 (the value is sent bytewise in the float field)."""
        c = self.conn
        raw = struct.unpack('<f', struct.pack('<i', int(value)))[0]
        c.mav.param_set_send(c.target_system, c.target_component, name.encode(), raw,
                             mavutil.mavlink.MAV_PARAM_TYPE_INT32)

    def request_interval(self, message_id, hz):
        c = self.conn
        c.mav.command_long_send(c.target_system, c.target_component,
                                mavutil.mavlink.MAV_CMD_SET_MESSAGE_INTERVAL, 0,
                                message_id, 1e6 / hz, 0, 0, 0, 0, 0)

    def upload_plan(self, variant, timeout=6.0):
        """Store the course in PX4 as a mission plan, so the ground station draws it on its map:
        take-off at the start pad, one waypoint per gate at the gate's height, the delivery point
        and the landing on the H pad. The plan is never flown (the pilot flies in Position mode).
        Returns True when PX4 accepted it."""
        c, m = self.conn, mavutil.mavlink
        frame = m.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT
        items = [(m.MAV_CMD_NAV_TAKEOFF, 0.0, 0.0, 2.5, 0.0)]
        items += [(m.MAV_CMD_NAV_WAYPOINT, g.x, g.y, g.z, 0.0) for g in course.gates(variant)]
        items.append((m.MAV_CMD_NAV_WAYPOINT, *course.delivery(variant), 2.5, course.DELIVERY_DWELL))
        items.append((m.MAV_CMD_NAV_LAND, *course.landing_pad(variant), 0.0, 0.0))
        c.mav.mission_count_send(c.target_system, c.target_component, len(items), m.MAV_MISSION_TYPE_MISSION)
        end = time.time() + timeout
        while time.time() < end:
            msg = c.recv_match(type=['MISSION_REQUEST_INT', 'MISSION_REQUEST', 'MISSION_ACK'], blocking=True,
                               timeout=1)
            if msg is None:
                continue
            if msg.get_type() == 'MISSION_ACK':
                return msg.type == m.MAV_MISSION_ACCEPTED
            command, x, y, z, hold = items[msg.seq]
            lat, lon = course.to_global(x, y)
            c.mav.mission_item_int_send(c.target_system, c.target_component, msg.seq, frame, command,
                                        0, 1, hold, 0, 0, math.nan, int(lat * 1e7), int(lon * 1e7), z,
                                        m.MAV_MISSION_TYPE_MISSION)
        return False

    def disarm(self, force=False):
        if not force:
            self.conn.arducopter_disarm()
            return
        self.conn.mav.command_long_send(self.conn.target_system, self.conn.target_component,
                                        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 0,
                                        0, FORCE_DISARM, 0, 0, 0, 0, 0)

    def takeoff(self):
        self.conn.set_mode('TAKEOFF')
        self.conn.arducopter_arm()

    def land(self):
        self.conn.set_mode('LAND')

    def position_mode(self):
        self.conn.set_mode('POSCTL')


# ---------------------------------------------------------------- course progress

@dataclass
class GateEvent:
    time: float
    gate: int
    result: str            # passed or missed
    offset: float          # distance from the gate centre at the crossing, m (NaN if not crossed)


class GateTracker:
    """Follows the gates in order: a pass is a crossing of the gate plane inside the opening."""

    def __init__(self, variant, opening, limit=None):
        self.gates = course.gates(variant)[:limit]       # a drill may use only the first gates
        self.half = opening / 2
        self.current = 0
        self.events = []
        self._last = None

    def _local(self, gate, p):
        dx, dy, dz = p[0] - gate.x, p[1] - gate.y, p[2] - gate.z
        along = dx * math.cos(gate.yaw) + dy * math.sin(gate.yaw)
        across = -dx * math.sin(gate.yaw) + dy * math.cos(gate.yaw)
        return along, across, dz

    def update(self, t, p):
        """Feed a position; returns the new gate events."""
        new = []
        if self._last is not None and self.current < len(self.gates):
            # a crossing of the next gate's plane also settles the current one as missed
            for k in (self.current, self.current + 1):
                if k >= len(self.gates):
                    break
                gate = self.gates[k]
                a0, c0, z0 = self._local(gate, self._last)
                a1, c1, z1 = self._local(gate, p)
                if a0 < 0 <= a1:
                    f = -a0 / (a1 - a0)
                    across, up = c0 + f * (c1 - c0), z0 + f * (z1 - z0)
                    if abs(across) > NEAR_GATE:
                        continue
                    inside = abs(across) < self.half and abs(up) < self.half
                    for skipped in range(self.current, k):
                        new.append(GateEvent(t, skipped + 1, 'missed', float('nan')))
                    new.append(GateEvent(t, k + 1, 'passed' if inside else 'missed', math.hypot(across, up)))
                    self.current = k + 1
                    break
        self._last = p.copy()
        self.events += new
        return new

    @property
    def next_gate(self):
        return self.current + 1 if self.current < len(self.gates) else None


@dataclass
class SignEvent:
    time: float
    sign: int
    result: str            # passed, wrong_side, over or missed
    side: str              # the side the sign asks for: left or right
    offset: float          # distance to the side of the sign at the crossing, m (positive: on its left; NaN if missed)
    height: float          # height above the ground at the crossing, m (NaN if missed)


class SignTracker:
    """Follows the road signs of the sign route in order. A sign is settled when the drone crosses
    the line through it, square to the way, not farther to the side than course.SIGN_NEAR: passed
    on the side its arrow shows, on the wrong side, or flown over (higher than course.SIGN_OVER
    above the ground). A crossing of a later sign also settles the ones before it, as missed."""

    def __init__(self, variant):
        self.signs = course.signs(variant)
        self.current = 0
        self.events = []
        self._last = None

    @staticmethod
    def _local(sign, p):
        dx, dy = p[0] - sign.x, p[1] - sign.y
        return dx * math.cos(sign.yaw) + dy * math.sin(sign.yaw), -dx * math.sin(sign.yaw) + dy * math.cos(sign.yaw)

    def update(self, t, p, height):
        """Feed a position and the height above the ground; returns the new sign events."""
        new = []
        if self._last is not None:
            last_p, last_height = self._last
            for k in range(self.current, len(self.signs)):
                sign = self.signs[k]
                (a0, c0), (a1, c1) = self._local(sign, last_p), self._local(sign, p)
                if a0 < 0 <= a1:
                    f = -a0 / (a1 - a0)
                    across, high = c0 + f * (c1 - c0), last_height + f * (height - last_height)
                    if abs(across) > course.SIGN_NEAR:
                        continue
                    name = lambda s: 'left' if s.side > 0 else 'right'      # noqa: E731
                    for skipped in range(self.current, k):
                        new.append(SignEvent(t, skipped + 1, 'missed', name(self.signs[skipped]), float('nan'), float('nan')))
                    result = 'over' if high > course.SIGN_OVER else 'passed' if across * sign.side > 0 else 'wrong_side'
                    new.append(SignEvent(t, k + 1, result, name(sign), across, high))
                    self.current = k + 1
                    break
        self._last = (p.copy(), height)
        self.events += new
        return new

    @property
    def next_sign(self):
        return self.signs[self.current] if self.current < len(self.signs) else None


def route_points(variant):
    """Ideal route: start pad, gate centres, delivery, landing pad (at a takeoff height of 2.5 m; the
    three pads stand on level ground at the height of the start)."""
    pts = [(0.0, 0.0, 2.5)] + [(g.x, g.y, g.z) for g in course.gates(variant)]
    pts.append((*course.delivery(variant), 2.5))
    pts.append((*course.landing_pad(variant), 2.5))
    return np.array(pts)


def distance_to_route(p, pts):
    best = math.inf
    for a, b in zip(pts[:-1], pts[1:]):
        ab = b - a
        f = np.clip(np.dot(p - a, ab) / np.dot(ab, ab), 0, 1)
        best = min(best, float(np.linalg.norm(p - (a + f * ab))))
    return best


# ---------------------------------------------------------------- recorder

TELEMETRY_FIELDS = [
    'host_time', 'boot_ms', 'mode', 'armed', 'x', 'y', 'z', 'vx', 'vy', 'vz',
    'roll', 'pitch', 'yaw', 'roll_rate', 'pitch_rate', 'yaw_rate', 'accel', 'battery',
    'stick_pitch', 'stick_roll', 'stick_climb', 'stick_yaw',
    'wind_speed', 'wind_dir', 'wind_gust', 'wind_fx', 'wind_fy',
    'next_gate', 'route_dev', 'route_m', 'view',
    'height',               # above the ground under the drone (equal to z on level ground; added 20 Dec 2026)
]


class FlightRecorder:
    """Writes telemetry.csv (about 50 rows/s), events.jsonl and summary.json for one flight."""

    def __init__(self, folder, meta):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.meta = meta
        (self.folder / 'flight.json').write_text(json.dumps(meta, indent=2))
        self._tel = open(self.folder / 'telemetry.csv', 'w', newline='')
        self.telemetry = csv.DictWriter(self._tel, fieldnames=TELEMETRY_FIELDS)
        self.telemetry.writeheader()
        self._events = open(self.folder / 'events.jsonl', 'w')

    def row(self, **values):
        self.telemetry.writerow(values)

    def event(self, name, /, **data):
        record = {'host_time': time.time(), 'event': name, **data}
        self._events.write(json.dumps(record) + '\n')
        self._events.flush()
        return record

    def close(self, summary):
        self._tel.close()
        self._events.close()
        (self.folder / 'summary.json').write_text(json.dumps(summary, indent=2))


# ---------------------------------------------------------------- one flight

class Flight:
    """Ties the MAVLink state, the gate tracker and the recorder; computes the error measures."""

    def __init__(self, mav, variant, level_name, recorder, gates_limit=None, crash_ends=False):
        """crash_ends: a drone that stays flipped ends the flight (measured flights, which are never
        restarted); otherwise the pilot restarts or ends it."""
        level = course.level(variant, level_name)
        self.crash_ends = crash_ends
        self.crash_ended = False                # the flight was ended because the drone stayed flipped
        self.crash_ended_at = None
        self._upset_since = None
        self.mav, self.recorder = mav, recorder
        self.variant, self.level = variant, level
        mav.variant = variant                   # the state now knows the ground under the drone
        self.tracker = GateTracker(variant, level.gate_opening, gates_limit)
        self.signs = SignTracker(variant)       # empty but on the sign route
        self.sign_note = None                   # (text, good) of the latest sign, read and cleared by the console
        self.route = route_points(variant)
        legs = np.linalg.norm(np.diff(self.route[:, :2], axis=0), axis=1)
        self._leg_start = np.concatenate([[0.0], np.cumsum(legs)])     # route length at each route point
        self.route_length = float(self._leg_start[-1])
        self.progress = 0.0                     # m of the route flown; never decreases
        self.pad = np.array(course.landing_pad(variant))
        self.t_armed = self.t_disarmed = None
        self.was_armed = False
        self.impacts = 0
        self._last_impact = 0.0
        self.deviation, self.rates = [], []
        self.max_tilt = 0.0
        self.tilt = 0.0                         # latest tilt while armed, deg
        self.upsets = 0                         # recovered upsets
        self._in_upset = False
        self.drop = np.array(course.delivery(variant))
        self.delivered_at = self.delivery_offset = None
        self.just_delivered = False             # read and cleared by the console
        self.end_requested = False              # the console disarms the drone when set
        self._airborne = False
        self._ground_since = None
        self.sim_error = False                  # the physics failed (for example after a fast hit on a gate)
        self.notice = None                      # (text, time) of PX4's latest warning, shown by the console

    def step(self, sticks, wind, view):
        s, now = self.mav.state, time.time()
        if s.armed and not self.was_armed:
            self.t_armed = now
            self.recorder.event('armed')
        if self.was_armed and not s.armed:
            self.t_disarmed = now
            self.recorder.event('disarmed', x=float(s.position[0]), y=float(s.position[1]))
        self.was_armed = s.armed
        if s.armed and not self.sim_error and (not np.all(np.isfinite(s.position))
                                               or float(np.linalg.norm(s.velocity)) > SIM_ERROR_SPEED
                                               or s.height < SIM_ERROR_DEPTH):
            self.sim_error = True
            self.recorder.event('sim_error', speed=float(np.linalg.norm(s.velocity)),
                                x=float(s.position[0]), y=float(s.position[1]), z=float(s.position[2]))
        if self.sim_error:
            return                  # nothing after a physics failure is flight data

        dev = float('nan')
        if s.armed and s.height > 0.5:
            dev = distance_to_route(s.position, self.route)
            self.deviation.append(dev)
            self.rates.append(s.rates)
            for e in self.tracker.update(now, s.position):
                self.recorder.event('gate', **asdict(e))
            for e in self.signs.update(now, s.position, s.height):
                self.recorder.event('sign', **asdict(e))
                self.sign_note = (f'SIGN {e.sign}: ' + {'passed': 'PASSED', 'wrong_side': 'WRONG SIDE', 'over': 'FLOWN OVER',
                                                       'missed': 'MISSED'}[e.result], e.result == 'passed')
            self._advance(s.position)
        if s.armed:
            self._track_tilt(math.degrees(max(abs(s.attitude[0]), abs(s.attitude[1]))), now)
        if s.armed and abs(s.accel - GRAVITY) > IMPACT_ACCEL and now - self._last_impact > 1.0:
            self.impacts += 1
            self._last_impact = now
            self.recorder.event('impact', accel=s.accel, z=float(s.position[2]), height=round(s.height, 2))
        self._ground(s, now)
        while s.messages:
            t, text, severity = s.messages.pop(0)
            self.recorder.event('px4_message', text=text, severity=severity, px4_time=t)
            if severity <= mavutil.mavlink.MAV_SEVERITY_WARNING:
                self.notice = (text, now)

        if not s.armed:
            return                  # telemetry covers the flight only, not the wait on the pad
        self.recorder.row(
            host_time=f'{now:.4f}', boot_ms=s.boot_ms, mode=s.mode, armed=int(s.armed),
            x=f'{s.position[0]:.3f}', y=f'{s.position[1]:.3f}', z=f'{s.position[2]:.3f}',
            vx=f'{s.velocity[0]:.3f}', vy=f'{s.velocity[1]:.3f}', vz=f'{s.velocity[2]:.3f}',
            roll=f'{s.attitude[0]:.4f}', pitch=f'{s.attitude[1]:.4f}', yaw=f'{s.attitude[2]:.4f}',
            roll_rate=f'{s.rates[0]:.4f}', pitch_rate=f'{s.rates[1]:.4f}', yaw_rate=f'{s.rates[2]:.4f}',
            accel=f'{s.accel:.3f}', battery=s.battery,
            stick_pitch=f'{sticks[0]:.3f}', stick_roll=f'{sticks[1]:.3f}',
            stick_climb=f'{sticks[2]:.3f}', stick_yaw=f'{sticks[3]:.3f}',
            wind_speed=f'{wind.speed:.3f}', wind_dir=f'{wind.direction:.4f}', wind_gust=f'{wind.gust:.3f}',
            wind_fx=f'{wind.force[0]:.3f}', wind_fy=f'{wind.force[1]:.3f}',
            next_gate=self.tracker.next_gate or 0, route_dev='' if math.isnan(dev) else f'{dev:.3f}',
            route_m=f'{self.progress:.1f}', view=view, height=f'{s.height:.3f}')

    def _advance(self, p):
        """Route progress: the leg follows from the gates settled and the delivery, the place on the
        leg from the position projected on it. Events of the flight are placed on this scale."""
        gates = len(course.gates(self.variant))
        leg = self.tracker.current if self.tracker.current < gates else gates + (self.delivered_at is not None)
        leg = min(leg, len(self.route) - 2)
        a, b = self.route[leg, :2], self.route[leg + 1, :2]
        along = float(np.clip(np.dot(p[:2] - a, b - a) / np.dot(b - a, b - a), 0, 1))
        self.progress = max(self.progress, float(self._leg_start[leg] + along * np.linalg.norm(b - a)))

    def _ground(self, s, now):
        """Delivery and the end of the flight. PX4's own disarm after landing is switched off
        (COM_DISARM_LAND 0), so a landing in the farm yard does not end the flight."""
        if s.armed and s.height > 1.0:
            self._airborne = True
        if not (s.armed and self._airborne and s.landed == ON_GROUND):
            self._ground_since = None
            return
        d = float(np.linalg.norm(s.position[:2] - self.drop))
        if self._ground_since is None:
            self._ground_since = now
            self.recorder.event('touchdown', x=float(s.position[0]), y=float(s.position[1]), drop_distance=d)
        dwell = now - self._ground_since
        in_yard = d <= course.DELIVERY_RADIUS
        if in_yard and self.delivered_at is None:
            if dwell >= course.DELIVERY_DWELL:
                self.delivered_at, self.delivery_offset = now, d
                self.just_delivered = True
                self.recorder.event('delivered', drop_distance=d)
        elif dwell >= END_DWELL + (YARD_GRACE if in_yard else 0) and not self.end_requested:
            self.end_requested = True
            self.recorder.event('landed_end', x=float(s.position[0]), y=float(s.position[1]))

    def _track_tilt(self, tilt, now):
        """Upsets: tilt beyond 70 degrees; recovered when back under 30 degrees. An upset that lasts
        ends a measured flight as a crash."""
        self.tilt = tilt
        self.max_tilt = max(self.max_tilt, tilt)
        if not self._in_upset and tilt > UPSET_TILT:
            self._in_upset, self._upset_since = True, now
            self.recorder.event('upset', tilt=tilt)
        elif self._in_upset and tilt < RECOVERED_TILT:
            self._in_upset, self._upset_since = False, None
            self.upsets += 1
            self.recorder.event('upset_recovered', tilt=tilt)
        if self.crash_ends and self.flipped and not self.end_requested:
            self.end_requested = self.crash_ended = True
            self.crash_ended_at = now
            s = self.mav.state
            self.recorder.event('crash_end', tilt=tilt, x=float(s.position[0]), y=float(s.position[1]),
                                z=float(s.position[2]), route_m=round(self.progress, 1))

    @property
    def in_upset(self):
        return self._in_upset

    @property
    def flipped(self):
        """The drone has been beyond the upset tilt for some seconds: it lies on its side or back."""
        return self._upset_since is not None and time.time() - self._upset_since >= FLIPPED_AFTER

    @property
    def yard_time_left(self):
        """Seconds left to take off from the yard after the delivery (None when not waiting there)."""
        if self.delivered_at is None or self._ground_since is None:
            return None
        if float(np.linalg.norm(self.mav.state.position[:2] - self.drop)) > course.DELIVERY_RADIUS:
            return None
        return max(0.0, END_DWELL + YARD_GRACE - (time.time() - self._ground_since))

    @property
    def finished(self):
        return self.t_disarmed is not None

    def summary(self):
        events = self.tracker.events
        passed = [e for e in events if e.result == 'passed']
        rates = np.array(self.rates) if self.rates else np.zeros((1, 3))
        s = self.mav.state
        landing = float(np.linalg.norm(s.position[:2] - self.pad))
        return {
            **self.recorder.meta,
            'gates_total': len(self.tracker.gates),
            'gates_passed': len(passed),
            'gates_missed': len(self.tracker.gates) - len(passed),
            'mean_gate_offset_m': float(np.mean([e.offset for e in passed])) if passed else None,
            'route_dev_mean_m': float(np.mean(self.deviation)) if self.deviation else None,
            'route_dev_max_m': float(np.max(self.deviation)) if self.deviation else None,
            'jiggle_rate_rms_deg_s': float(np.degrees(np.sqrt(np.mean(rates[:, :2] ** 2)))),
            'max_tilt_deg': self.max_tilt,
            'impacts': self.impacts,
            'upsets': self.upsets,
            # a crash: the flight ended with the drone on its side or back, or the physics failed
            'crashed': self.sim_error or self.crash_ended or (self.t_armed is not None and self.tilt > CRASH_TILT),
            'crash_ended': self.crash_ended,
            'final_tilt_deg': self.tilt,
            'delivered': self.delivered_at is not None,
            'delivery_offset_m': self.delivery_offset,
            'delivery_time_s': self.delivered_at - self.t_armed if self.delivered_at and self.t_armed else None,
            'landing_distance_m': landing,
            'landed_on_pad': landing <= PAD_RADIUS,
            'flight_time_s': (self.t_disarmed or time.time()) - self.t_armed if self.t_armed else None,
            **self._sign_summary(),
        }

    def _sign_summary(self):
        """The road signs of the sign route (no entries on the other routes)."""
        if not self.signs.signs:
            return {}
        count = lambda result: sum(e.result == result for e in self.signs.events)       # noqa: E731
        passed = count('passed')
        return {'signs_total': len(self.signs.signs), 'signs_passed': passed, 'signs_wrong_side': count('wrong_side'),
                'signs_over': count('over'), 'signs_missed': len(self.signs.signs) - passed - count('wrong_side') - count('over')}
