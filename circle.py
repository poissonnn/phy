import moderngl
import numpy as np
import math
import pygame

# --- color monolith ---

red_dark    = [97 /255, 0  /255, 6  /255]
red_light   = [220/255, 100/255, 100/255]
orange_dark = [214/255, 40 /255, 40 /255]
orange      = [255/255, 127/255, 17 /255]
peach       = [255/255, 176/255, 144/255]
yellow      = [252/255, 191/255, 73 /255]

green_dark  = [91 /255, 126/255, 60 /255]
green_light = [100/255, 200/255, 100/255]

teal_dark   = [40 /255, 90 /255, 72 /255]
teal_medium = [64 /255, 138/255, 113/255]
teal_light  = [176/255, 228/255, 204/255]

blue_dark   = [56 /255, 82 /255, 180/255]
blue_light  = [100/255, 100/255, 220/255]

purple      = [93 /255, 28 /255, 106/255]
pink        = [202/255, 89 /255, 149/255]

black       = [50 /255, 51 /255, 57 /255]
true_black  = [0.1,0.1,0.1]
gray        = [150/255, 150/255, 150/255]
white       = [1, 1, 1]

#create a scene
class Scene:
    def __init__(self, ctx, circle_vertices1):

        self.vertices = circle_vertices1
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

        # create vbo and vao shader and buffer at init
        self.vbo = ctx.buffer(self.vertices.tobytes())
        self.vao = ctx.vertex_array(self.prog, self.vbo, "in_vert", "in_color")

    def render(self):
        #now = pygame.time.get_ticks() / 1000.0

        screen_color = [255/255, 255/255, 255/255]
        self.ctx.screen.clear(color=(screen_color[0], screen_color[1], screen_color[2], 1.0))

        #render the vertex
        self.vao.render()

def circle_vertices(radius, segment, color):
    angle_segment = math.radians(360/segment)

    x = round((np.cos(angle_segment) / radius), 4)
    y = round((np.sin(angle_segment) / radius), 4)

    print(x)
    print(y)
    
    vertices = np.asarray([
        x  , y  , 0, 0, 0,
        0.0, 0.0, 0, 0, 0,
        x  , 0.0, 0, 0, 0
    ], dtype='f4')

    return vertices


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


    circle_vertices1 = circle_vertices(0.5, 16, orange)


    scene = Scene(ctx,circle_vertices1)    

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