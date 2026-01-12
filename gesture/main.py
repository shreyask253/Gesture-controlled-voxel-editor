import time
import pygame

from camera.camera_feed import CameraFeed
from gestures.hand_tracker import HandTracker
from gestures.gesture_mapper import map_gesture
from voxel_engine.voxel_grid import VoxelGrid
from renderer.renderer_3d import Renderer3D


# ================= HELPER =================
def detect_face(base, target):
    dx = target[0] - base[0]
    dy = target[1] - base[1]
    dz = target[2] - base[2]

    if abs(dx) >= abs(dy) and abs(dx) >= abs(dz):
        return "x", 1 if dx > 0 else -1
    elif abs(dy) >= abs(dx) and abs(dy) >= abs(dz):
        return "y", 1 if dy > 0 else -1
    else:
        return "z", 1 if dz > 0 else -1


# ================= INIT =================
camera = CameraFeed()
tracker = HandTracker()
grid = VoxelGrid()
renderer = Renderer3D()

ACTION_DELAY = 0.35
DELETE_DELAY = 0.6

ghost = None
hover = None
face = None

last_built = None
build_axis = None
build_direction = None
add_start = None

delete_cooldown = 0

print("Gesture Controlled Voxel Editor (Surface Locked – Crash Proof)")


# ================= MAIN LOOP =================
running = True
while running:
    frame = camera.read()
    if frame is None:
        break

    hand = tracker.detect(frame)
    hover = None
    face = None

    if hand:
        # -------- GRID POSITION --------
        wx = round((hand.landmark[8].x - 0.5) * 8)
        wz = round((hand.landmark[8].y - 0.5) * 8)
        wy = 0.5
        cursor = (wx, wy, wz)

        mode = map_gesture(hand.landmark)
        now = time.time()

        # ================= HOVER =================
        for i, v in enumerate(grid.voxels):
            if (v[0] - wx)**2 + (v[1] - wy)**2 + (v[2] - wz)**2 < 2:
                hover = i
                break

        # ================= DELETE =================
        if mode == "DELETE":
            if now - delete_cooldown > DELETE_DELAY and hover is not None:
                grid.voxels.pop(hover)
                delete_cooldown = now

            ghost = None
            last_built = None
            build_axis = None
            build_direction = None
            add_start = None

        # ================= ADD =================
        elif mode == "ADD":

            # ---------- FIRST CUBE ----------
            if last_built is None:

                if hover is not None:
                    base = grid.voxels[hover]
                    axis, direction = detect_face(base, cursor)

                    build_axis = axis
                    build_direction = direction
                    face = (base, axis, direction)

                    if axis == "x":
                        ghost = (base[0] + direction, base[1], base[2])
                    elif axis == "y":
                        ghost = (base[0], base[1] + direction, base[2])
                    else:
                        ghost = (base[0], base[1], base[2] + direction)

                else:
                    # Free placement (no drag build allowed)
                    ghost = cursor
                    build_axis = None
                    build_direction = None

            # ---------- SURFACE-LOCKED DRAG BUILD ----------
            else:
                if build_axis is not None and build_direction is not None:
                    bx, by, bz = last_built

                    if build_axis == "x":
                        ghost = (bx + build_direction, by, bz)
                    elif build_axis == "y":
                        ghost = (bx, by + build_direction, bz)
                    else:
                        ghost = (bx, by, bz + build_direction)
                else:
                    ghost = None  # drag disabled if no face

            # ---------- CONFIRM ----------
            if ghost:
                if add_start is None:
                    add_start = now

                if now - add_start > ACTION_DELAY:
                    if not grid.exists(*ghost):
                        grid.add_voxel(*ghost)
                        last_built = ghost
                        add_start = now

        # ================= RESET =================
        else:
            ghost = None
            last_built = None
            build_axis = None
            build_direction = None
            add_start = None

    else:
        ghost = None
        last_built = None
        build_axis = None
        build_direction = None
        add_start = None

    # ================= RENDER =================
    renderer.render(
        frame,
        grid.voxels,
        ghost=ghost,
        selected=None,
        hover=hover,
        face=face
    )

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False


# ================= CLEANUP =================
camera.release()
pygame.quit()
