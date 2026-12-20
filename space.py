import moderngl
import numpy as np

import pygame
import random

screen_height = 1000
screen_width = 1000

# in case pi ever change ¯\_(ツ)_/¯
pi = 3.14159265358979323846
G = 6.674e-11
day = 60*60*24

# 1 scale = 0.5 screen = 0.0 to 1.0 or -1.0 to 0.0
scale = 1.495979e+11 * 4 # 4ua 
time_scale = 60*60*24 * 40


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
    # i and j make sure that it does not calculate the gravitationnal pull of itself
    i = 0
    for Main_body in bodies:
        i+= 1

        M1 = Main_body.mass
        pos1 = Main_body.pos

        j = 0
        for Second_body in bodies:
            j+= 1
            if j == i:
                continue

            M2 = Second_body.mass
            pos2 = Second_body.pos

            r = np.sqrt((pos2[0] - pos1[0])**2 + (pos2[1] - pos1[1])**2)
            #print(f"r  : {r}")
            #print(f"M1 : {M1}")
            #print(f"M2 : {M2}")

            f = G * (M2)/r**2   # divided by M1 to have the force in m/s

            f_x = f * (pos2[0] - pos1[0]) / r
            f_y = f * (pos2[1] - pos1[1]) / r
            #print(f"f  : {f}")            
            #print(f"fx : {f_x}")
            #print(f"fy : {f_y}")

            Main_body.acc[0] += f_x
            Main_body.acc[1] += f_y
        

def wall(bodies):
    for body in bodies:

        # body.radius is in fraction of screen but pos is in meter
        if body.pos[0] <= -scale + body.radius * scale:
            body.pos[0] = -scale + body.radius * scale
            body.vel[0] = -body.vel[0]

        if body.pos[0] >=  scale - body.radius * scale:
            body.pos[0] =  scale - body.radius * scale
            body.vel[0] = -body.vel[0]

        if body.pos[1] <= -scale + body.radius * scale: 
            body.pos[1] = -scale + body.radius * scale
            body.vel[1] = -body.vel[1]

        if body.pos[1] >=  scale - body.radius * scale:
            body.pos[1] =  scale - body.radius * scale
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
            self.prog["offset"].value = (body.pos[0] / scale, body.pos[1] / scale)

            #render the vertex
            self.vao[i].render()
            i+=1

class Text:
    def __init__(self, ctx):

        self.font = pygame.font.SysFont("monospace", 24)
        self.ctx = ctx

        self.prog = self.ctx.program(
            vertex_shader="""
                #version 330

                in vec2 in_vert; // j'envoie la pos des vertex
                in vec2 in_uv;   // j'envoie la pos des uv

                out vec2 v_uv; // je recois pos des sommet UV

                void main() {
                    v_uv = in_uv;
                    gl_Position = vec4(in_vert, 0, 1);
                }
            
            """,
            fragment_shader="""
                #version 330

                in vec2 v_uv;

                uniform sampler2D tex;

                out vec4 f_color;

                void main() {
                    f_color = texture(tex, v_uv);
                }
            """,
        )

        self.vbo = self.ctx.buffer(reserve=64) # 4 vertex * 4 floats * 4 octets = 64 octet
        self.vao = self.ctx.vertex_array(self.prog, self.vbo, "in_vert", "in_uv")

    def update_text(self, text):

        
        surf = self.font.render(f"day : {text:.1f}", True, (222, 214, 193))

        data = pygame.image.tostring(surf, "RGBA", True)

        if hasattr(self, "texture"):
            self.texture.release()

        self.texture = self.ctx.texture(surf.get_size(), 4, data)

        # change the pos of the point in function of the size of the texture
        width, height = self.texture.size

        x_max = -1 + 2*width/screen_width
        x_min = -1
        y_max = 1 - 2/screen_height
        y_min = 1 - 2*height/screen_height

        #print(width)
        #print(height)
        #print(x_max)
        #print(x_min)
        #print(y_max)
        #print(y_min)
        #print("-------")

        quad = np.asarray([
            x_min, y_max, 0, 1, 
            x_max, y_max, 1, 1,
            x_min, y_min, 0, 0,
            x_max, y_min, 1, 0,
        ], dtype='f4')

        self.vbo.write(quad.tobytes()) # send the data of the vertex that are in the cpu ram to the gpu ram

    def render(self):
        self.ctx.enable(moderngl.BLEND)
        self.texture.use(0)
        self.vao.render(moderngl.TRIANGLE_STRIP)
        self.ctx.disable(moderngl.BLEND)
        
# 5 -- setup --

def setup_bodies():
    result = []

    result.append(Body(pos=(0.0, 0.0),   acc=(0.0, 0.0), vel=(0.0, 0)  , mass= 1.9884e+30, radius= 0.05, quality= 60, color= color.yellow))
    result.append(Body(pos=(0.5, 0.0), acc=(0.0, 0.0), vel=(0.0, 20000), mass= 5.9722e+24, radius= 0.02, quality= 60, color= color.green_light))
    #result.append(Body(pos=(0.0, 0.75),  acc=(0.0, 0.0), vel=(0.0, 0.0),  mass= 5.9722e+30, radius= 0.1, quality= 12, color= color.yellow))

    for body in result:
        body.pos[0] *= scale
        body.pos[1] *= scale


    return result

def setup_pygame():
    #display setting
    pygame.display.init()
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_FORWARD_COMPATIBLE_FLAG, 1)

    pygame.init()
    pygame.display.set_mode((screen_width, screen_height), flags=pygame.OPENGL | pygame.DOUBLEBUF, vsync=True)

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

    text = Text(ctx)
    
    clock = pygame.time.Clock()

    k=0
    sim_time = 0.0
    running = True
    while running:
        dt = clock.tick(60) / 1000 # 60 fps
        sim_dt = dt * time_scale

        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
                running = False

        world.update(sim_dt)
        render.render(world.bodies)

        sim_time += sim_dt
        days = sim_time / day

        if k%10 == 0 :
            text.update_text(days)

        text.render()

        pygame.display.flip()

        k+=1


        #running = False

    pygame.quit()


start()
