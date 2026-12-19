import moderngl
import numpy as np

import pygame

#create a scene
class Scene:
    def __init__(self, ctx):

        self.ctx = ctx

        self.prog = ctx.program(
            vertex_shader="""
                #version 330

                in vec2 in_vert;
                in vec3 in_color;

                out vec3 v_color;

                void main() {
                    v_color = in_color;
                    gl_Position = vec4(in_vert, 0.0, 1.0);
                }
            
            """,
            fragment_shader="""
                #version 330

                in vec3 v_color;

                out vec3 f_color;

                void main() {
                    f_color = v_color;
                }
            """,
        )

        self.vertices = np.asarray([
            -0.75, -0.75,  0, 0, 0,
            0.75, -0.75,  0, 0, 0,
            0.0, 0.649,  0, 0, 0
        ], dtype='f4')

        # create vbo and vao shader and buffer at init
        self.vbo = ctx.buffer(self.vertices.tobytes())
        self.vao = ctx.vertex_array(self.prog, self.vbo, "in_vert", "in_color")

    def render(self):
        #now = pygame.time.get_ticks() / 1000.0

        screen_color = [255/255, 255/255, 255/255]
        self.ctx.screen.clear(color=(screen_color[0], screen_color[1], screen_color[2], 1.0))

        #render the vertex
        self.vao.render()


def main():
    #display setting
    pygame.display.init()
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_FORWARD_COMPATIBLE_FLAG, 1)

    pygame.init()
    pygame.display.set_mode((600, 600), flags=pygame.OPENGL | pygame.DOUBLEBUF, vsync=True)

    ctx = moderngl.get_context()

    scene = Scene(ctx)

    #keep rendering the scene and check for input
    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.KEYDOWN:
                running = False

        scene.render()

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()