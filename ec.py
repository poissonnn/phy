import math
import os

import moderngl
import pygame

print("hello")

#display initialasing
pygame.display.init()
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_FORWARD_COMPATIBLE_FLAG, 1)

pygame.init()
pygame.display.set_mode((1280, 720), flags=pygame.OPENGL | pygame.DOUBLEBUF, vsync=True)

#create a scene
class Scene:
    def __init__(self):
        self.ctx = moderngl.get_context()

    def render(self):
        now = pygame.time.get_ticks() / 1000.0

        screen_color = [120/255, 134/255, 199/255]
        self.ctx.screen.clear(color=(screen_color[0], screen_color[1], screen_color[2], 1.0))

        

scene = Scene()

#keep rendering the scene and check for input
running = True

while running:
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    scene.render()
    
    pygame.display.flip()

pygame.quit()