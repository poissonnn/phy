import math
import numpy as np

orange      = [255/255, 127/255, 17 /255]


def circle_vertices(radius, segment, color):
    angle_segment = math.radians(360/segment)

    x = round((np.cos(angle_segment) / radius), 4)
    y = round((np.sin(angle_segment) / radius), 4)

    print(x)
    print(y)


circle_vertices1 = circle_vertices(1, 6, orange)
