import pygame
import cv2
import math

from OpenGL.GL import *
from OpenGL.GLU import *


class Renderer3D:
    def __init__(self, width=960, height=720):
        pygame.init()
        pygame.display.set_mode(
            (width, height),
            pygame.DOUBLEBUF | pygame.OPENGL
        )
        pygame.display.set_caption("Gesture Controlled Voxel Editor")

        self.width = width
        self.height = height
        self.start_time = pygame.time.get_ticks()

        # ---------------- OpenGL setup ----------------
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        glEnable(GL_TEXTURE_2D)

        glClearColor(0.05, 0.05, 0.05, 1.0)

        # Camera texture
        self.camera_texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, self.camera_texture)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)

    # =====================================================
    # CAMERA BACKGROUND (SAFE)
    # =====================================================
    def draw_camera_background(self, frame):
        frame = cv2.flip(frame, 0)
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = cv2.resize(frame, (self.width, self.height))

        glDisable(GL_DEPTH_TEST)

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        glOrtho(0, 1, 0, 1, -1, 1)

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        glBindTexture(GL_TEXTURE_2D, self.camera_texture)
        glTexImage2D(
            GL_TEXTURE_2D,
            0,
            GL_RGB,
            self.width,
            self.height,
            0,
            GL_RGB,
            GL_UNSIGNED_BYTE,
            frame
        )

        glColor3f(1, 1, 1)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex2f(0, 0)
        glTexCoord2f(1, 0); glVertex2f(1, 0)
        glTexCoord2f(1, 1); glVertex2f(1, 1)
        glTexCoord2f(0, 1); glVertex2f(0, 1)
        glEnd()

        glEnable(GL_DEPTH_TEST)

    # =====================================================
    # 3D CAMERA
    # =====================================================
    def setup_3d(self):
        glViewport(0, 0, self.width, self.height)

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45.0, self.width / self.height, 0.1, 100.0)

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        glTranslatef(0.0, -2.0, -20.0)
        glRotatef(25, 1, 0, 0)
        glRotatef(-45, 0, 1, 0)

    # =====================================================
    # WIREFRAME CUBE
    # =====================================================
    def draw_cube(self, x, y, z, color, line_width=1, alpha=1.0):
        glPushMatrix()
        glTranslatef(x, y, z)

        glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)
        glLineWidth(line_width)

        if alpha < 1.0:
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glColor4f(color[0], color[1], color[2], alpha)
        else:
            glColor3f(color[0], color[1], color[2])

        s = 1.0
        glBegin(GL_QUADS)
        faces = [
            [(-s,-s, s),( s,-s, s),( s, s, s),(-s, s, s)],
            [(-s,-s,-s),(-s, s,-s),( s, s,-s),( s,-s,-s)],
            [(-s, s,-s),(-s, s, s),( s, s, s),( s, s,-s)],
            [(-s,-s,-s),( s,-s,-s),( s,-s, s),(-s,-s, s)],
            [( s,-s,-s),( s, s,-s),( s, s, s),( s,-s, s)],
            [(-s,-s,-s),(-s,-s, s),(-s, s, s),(-s, s,-s)],
        ]
        for face in faces:
            for v in face:
                glVertex3f(*v)
        glEnd()

        glDisable(GL_BLEND)
        glLineWidth(1)
        glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)
        glPopMatrix()

    # =====================================================
    # FACE HIGHLIGHT
    # =====================================================
    def draw_face_highlight(self, x, y, z, axis, direction):
        glPushMatrix()
        glTranslatef(x, y, z)
        glColor3f(1.0, 0.6, 0.0)
        glLineWidth(4)

        s = 1.0
        o = direction * 1.01

        glBegin(GL_LINE_LOOP)
        if axis == "x":
            glVertex3f(o,-s,-s); glVertex3f(o,s,-s)
            glVertex3f(o,s,s);   glVertex3f(o,-s,s)
        elif axis == "y":
            glVertex3f(-s,o,-s); glVertex3f(s,o,-s)
            glVertex3f(s,o,s);   glVertex3f(-s,o,s)
        else:
            glVertex3f(-s,-s,o); glVertex3f(s,-s,o)
            glVertex3f(s,s,o);   glVertex3f(-s,s,o)
        glEnd()

        glLineWidth(1)
        glPopMatrix()

    # =====================================================
    # MAIN RENDER
    # =====================================================
    def render(self, frame, voxels, ghost=None, selected=None, hover=None, face=None):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # 1️⃣ Camera background
        self.draw_camera_background(frame)

        # 2️⃣ 3D overlay
        self.setup_3d()

        t = pygame.time.get_ticks() / 300.0
        pulse = 2 + abs(math.sin(t)) * 3

        # Ghost cube
        if ghost:
            self.draw_cube(*ghost, color=(0.2, 0.8, 0.2), line_width=2, alpha=0.4)

        # Real cubes
        for i, v in enumerate(voxels):
            if i == selected:
                self.draw_cube(*v, color=(1.0, 0.2, 0.2), line_width=pulse)
            elif i == hover:
                self.draw_cube(*v, color=(1.0, 1.0, 0.2), line_width=pulse)
            else:
                self.draw_cube(*v, color=(0.15, 0.25, 0.4), line_width=1)

        # Face highlight
        if face:
            base, axis, direction = face
            self.draw_face_highlight(base[0], base[1], base[2], axis, direction)

        pygame.display.flip()
