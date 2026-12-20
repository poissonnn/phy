import moderngl
import numpy as np

import pygame
import random

# in case pi ever change ¯\_(ツ)_/¯
pi = 3.14159265358979323846
g = 9.81


# --- color ---
import color


# 1 -- bodies --
class Body:
    def __init__(self, pos, acc, vel, mass, radius, quality = 16, color = color.red_light):
        self.pos     = np.array(pos, dtype = float)
        self.acc     = np.array(acc, dtype = float)
        self.vel     = np.array(vel, dtype = float)
        self.quality = quality
        self.mass    = mass
        self.radius  = radius
        self.color   = color

# 2 -- relation --
# pas correcte mais utile pour le debug
# ABRUTIS OUBLIE DE D AJOUTER LES RULES A RULESS
def gravity(bodies):
    for body in bodies:
        force = 0.5
        body.acc[1] = body.acc[1] - force
        

def wall(bodies):
    for body in bodies:

        if body.pos[0] <= -1 + body.radius:
            body.pos[0] = -1 + body.radius
            body.vel[0] = -body.vel[0]

        if body.pos[0] >=  1 - body.radius:
            body.pos[0] =  1 - body.radius
            body.vel[0] = -body.vel[0]

        if body.pos[1] <= -1 + body.radius:
            body.pos[1] = -1 + body.radius
            body.vel[1] = -body.vel[1]

        if body.pos[1] >=  1 - body.radius:
            body.pos[1] =  1 - body.radius
            body.vel[1] = -body.vel[1]


rules = [gravity, wall]
# 3 -- world -- 
class ZAWARUDO:
    def __init__(self, bodies, rules):
        print("init")
        self.bodies = bodies
        self.rules = rules


    def update(self, dt):
        for body in self.bodies:
            body.acc[:] = 0 # clear the list

        for rule in self.rules:
            rule(self.bodies)

        for body in self.bodies:
            body.vel += body.acc * dt
            body.pos += body.vel * dt

            #print("------------")

# 4 -- render --
def circle_vertices(body):
    segment_angle_degrees = 360 / body.quality
    #print(segment_angle_degrees)

    segment_angle_radian = (pi / 180) * segment_angle_degrees
    #print(segment_angle_radian)

    circle_x = []
    circle_y = []
    
    #manually create the first vertex to allow the first triangle to generate
    circle_x.append(body.radius)
    circle_y.append(0.0)
    
    for i in range(body.quality):

        circle_x.append((np.cos( (i+1) * segment_angle_radian) * body.radius))
        circle_y.append((np.sin( (i+1) * segment_angle_radian) * body.radius))
        # add the center and last triangle vertex to generate fully
        circle_x.append(0.0)
        circle_y.append(0.0)

        circle_x.append((np.cos( (i+1) * segment_angle_radian) * body.radius))
        circle_y.append((np.sin( (i+1) * segment_angle_radian) * body.radius))


    xs = np.array(circle_x)
    ys = np.array(circle_y)
    # fill every column with the same color
    r = np.full(len(circle_x), body.color[0])
    g = np.full(len(circle_x), body.color[1])
    b = np.full(len(circle_x), body.color[2])
    
    vertices = np.column_stack((xs, ys, r, g, b)).astype("f4")

    return vertices

class Scene:
    def __init__(self, ctx, vertices):

        self.vertices = vertices
        self.ctx = ctx

        self.prog = ctx.program(
            vertex_shader="""
                #version 330

                in vec2 in_vert;
                in vec3 in_color;

                uniform vec2 offset;

                out vec3 v_color;

                void main() {
                    v_color = in_color;
                    gl_Position = vec4(in_vert + offset, 0.0, 1.0);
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

        self.vbo = []
        self.vao = []

        # create vbo and vao shader and buffer at init
        for i in range(len(self.vertices)):
            self.vbo.append(ctx.buffer(self.vertices[i].tobytes()))
            self.vao.append(ctx.vertex_array(self.prog, self.vbo[i], "in_vert", "in_color"))


    def render(self, bodies):
        self.ctx.screen.clear(color=(color.black[0], color.black[1], color.black[2], 1.0))

        i=0
        for body in bodies:
            self.prog["offset"].value = (body.pos[0], body.pos[1])

            #render the vertex
            self.vao[i].render()
            i+=1

# 5 -- setup --

def setup_bodies():
    result = []
    color_base = color.green_dark
    for i in range(1000):
        circle_color = [
            color_base[0] + 0.0005 *i,
            color_base[1] + 0.0005 *i,
            color_base[2] + 0.0005 *i,]

        result.append(Body(pos=(0.0, 0.0),  acc=(0.0, 0.0), vel=(random.uniform(-1.0, 1.0)  , random.uniform(-1.0, 1.0)), mass= 500, radius= 0.05, quality= 12, color= circle_color))

    return result

def setup_pygame():
    #display setting
    pygame.display.init()
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_FORWARD_COMPATIBLE_FLAG, 1)

    pygame.init()
    pygame.display.set_mode((600, 600), flags=pygame.OPENGL | pygame.DOUBLEBUF, vsync=True)

    ctx = moderngl.get_context()

    return ctx


# 6 -- loop --

def start():
    bodies = setup_bodies()
    world = ZAWARUDO(bodies, rules)

    vertices = []

    for body in bodies:
        vertices.append(circle_vertices(body))

    ctx = setup_pygame()
    render = Scene(ctx, vertices)
    
    clock = pygame.time.Clock()

    running = True
    while running:
        dt = clock.tick(60) / 1000

        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
                running = False

        world.update(dt)
        render.render(world.bodies)


        pygame.display.flip()

    pygame.quit()


start()
