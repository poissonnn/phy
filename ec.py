import math
import numpy as np

import color

orange      = [255/255, 127/255, 17 /255]
pi = 3.14159265358979323846

def circle_vertices(x, y, radius, number_segment, color):
    segment_angle_degrees = 360 / number_segment
    print(segment_angle_degrees)

    segment_angle_radian = (pi / 180) * segment_angle_degrees
    print(segment_angle_radian)

    circle_x = []
    circle_y = []

    for i in range(number_segment):
        
        circle_x.append((np.cos( (i+1) * segment_angle_radian) * radius + x))
        circle_y.append((np.sin( (i+1) * segment_angle_radian) * radius + y))

    print(circle_x)
    print(circle_y)


circle_vertices1 = circle_vertices(0, 0, 1, 6, color.orange)
