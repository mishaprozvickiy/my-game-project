import math

# TODO: rename math_function.py -> functions.py, create class Functions and add more functions from other files .py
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
    return math.degrees(math.atan2(dy, dx))

def get_length(a, b):
    return math.hypot(a, b)