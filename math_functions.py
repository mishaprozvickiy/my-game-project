import math

radian = 57.2958

def cos(angle):
    return math.cos(angle / radian)

def sin(angle):
    return math.sin(angle / radian)

def tg(angle):
    return math.tan(angle / radian)

def atg(tangens):
    return math.atan(tangens) * radian

def get_angle(dx, dy):
    # try:
    #     angle = atg(dy / (dx + 0.00000001))
    #
    # except ZeroDivisionError:
    #     angle = 10 ** 10
    #
    # if dx < 0 and dy <= 0:
    #     angle += 180
    #
    # elif dx < 0 and dy > 0:
    #     angle = 180 + angle
    #
    # elif dx > 0 and dy < 0:
    #     angle = 360 + angle
    #
    # return angle
    return math.degrees(math.atan2(dy, dx))

def get_length(a, b):
    # return (a ** 2 + b ** 2) ** (1 / 2)
    return math.hypot(a, b)