"""Gamepad check before a flight: shows the connected gamepad, its sticks and buttons live.

    experiment/.venv/bin/python experiment/pilot/padcheck.py

The sticks are drawn as the pilot window reads them (mode 2: left stick climb and yaw, right stick
forward and sideways); the dead zone is shaded. A gamepad that connects while the window is open is
picked up. Esc or closing the window ends the check.
"""
import pygame
from pygame._sdl2 import controller

DEADZONE = 0.06
BG, FG, DIM, ACCENT = (18, 20, 24), (230, 232, 236), (120, 124, 132), (80, 170, 255)
BUTTONS = [('A', pygame.CONTROLLER_BUTTON_A), ('B', pygame.CONTROLLER_BUTTON_B),
           ('X', pygame.CONTROLLER_BUTTON_X), ('Y', pygame.CONTROLLER_BUTTON_Y),
           ('View', pygame.CONTROLLER_BUTTON_BACK), ('Menu', pygame.CONTROLLER_BUTTON_START),
           ('D-down', pygame.CONTROLLER_BUTTON_DPAD_DOWN), ('D-left', pygame.CONTROLLER_BUTTON_DPAD_LEFT),
           ('D-right', pygame.CONTROLLER_BUTTON_DPAD_RIGHT),
           ('D-up', pygame.CONTROLLER_BUTTON_DPAD_UP), ('LB', pygame.CONTROLLER_BUTTON_LEFTSHOULDER),
           ('RB', pygame.CONTROLLER_BUTTON_RIGHTSHOULDER)]
ROLE = {'A': 'acknowledge', 'B': 'mark target', 'X': 'restart (twice)', 'Y': 'switch view',
        'View': 'land', 'Menu': 'take off', 'D-down': 'band 1', 'D-left': 'band 1', 'D-right': 'band 2', 'D-up': 'band 3',
        'RB': 'acknowledge', 'LB': 'mark target'}


def stick(screen, font, centre, x, y, title, horizontal, vertical):
    r = 90
    pygame.draw.circle(screen, DIM, centre, r, 2)
    pygame.draw.circle(screen, (40, 44, 52), centre, max(2, int(r * DEADZONE)))
    pygame.draw.circle(screen, ACCENT, (centre[0] + int(x * r), centre[1] + int(y * r)), 10)
    screen.blit(font.render(title, True, FG), (centre[0] - r, centre[1] - r - 46))
    screen.blit(font.render(f'{horizontal} {x:+.2f}   {vertical} {-y:+.2f}', True, DIM),
                (centre[0] - r, centre[1] + r + 12))


def main():
    pygame.init()
    controller.init()
    screen = pygame.display.set_mode((760, 520))
    pygame.display.set_caption('Gamepad check')
    font, big = pygame.font.SysFont('menlo', 16), pygame.font.SysFont('menlo', 22, bold=True)
    pad = controller.Controller(0) if controller.get_count() else None
    pad_id = pad.as_joystick().get_instance_id() if pad else None
    drops = 0
    last = ''
    clock = pygame.time.Clock()
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                return
            if e.type == pygame.CONTROLLERDEVICEADDED and pad is None:
                pad = controller.Controller(e.device_index)
                pad_id = pad.as_joystick().get_instance_id()
            if e.type == pygame.CONTROLLERDEVICEREMOVED and e.instance_id == pad_id:
                pad, pad_id = None, None            # the device is gone: do not touch it any more
                drops += 1
            if e.type == pygame.CONTROLLERBUTTONDOWN:
                name = next((n for n, b in BUTTONS if b == e.button), f'button {e.button}')
                last = f'{name}' + (f'  ->  {ROLE[name]}' if name in ROLE else '')
        screen.fill(BG)
        if pad is None:
            screen.blit(big.render('No gamepad found' + (f' (dropped {drops}x)' if drops else ''), True, FG),
                        (30, 30))
            screen.blit(font.render('Pair it in System Settings > Bluetooth; it is picked up here at once.',
                                    True, DIM), (30, 70))
        else:
            screen.blit(big.render(pad.name, True, FG), (30, 24))
            ax = [pad.get_axis(a) / 32767 for a in (pygame.CONTROLLER_AXIS_LEFTX, pygame.CONTROLLER_AXIS_LEFTY,
                                                       pygame.CONTROLLER_AXIS_RIGHTX, pygame.CONTROLLER_AXIS_RIGHTY)]
            stick(screen, font, (200, 230), ax[0], ax[1], 'LEFT: climb / turn', 'turn', 'climb')
            stick(screen, font, (560, 230), ax[2], ax[3], 'RIGHT: fly', 'side', 'fwd')
            held = [n for n, b in BUTTONS if pad.get_button(b)]
            screen.blit(font.render('held: ' + (' '.join(held) or '-'), True, FG), (30, 420))
            screen.blit(font.render('last pressed: ' + (last or '-'), True, ACCENT), (30, 448))
        screen.blit(font.render('Esc to close', True, DIM), (30, 488))
        pygame.display.flip()
        clock.tick(60)


if __name__ == '__main__':
    main()
