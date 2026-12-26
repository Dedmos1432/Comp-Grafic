import numpy as np
import math as m

class MathUtils:
    @staticmethod
    def get_rotation_matrix(a):
        c = m.cos(a)
        s = m.sin(a)
        return np.array([
            [c, s, 0],
            [-s, c, 0],
            [0, 0, 1]
        ])

    @staticmethod
    def get_translation_matrix(tx, ty):
        return np.array([
            [1, 0, 0],
            [0, 1, 0],
            [tx, ty, 1]
        ])

    @staticmethod
    def get_dilatation_matrix(dx, dy):
        return np.array([
            [dx, 0, 0],
            [0, dy, 0],
            [0, 0, 1]
        ])

    @staticmethod
    def get_reflection_matrix():
        return np.array([
            [1, 0, 0],
            [0, -1, 0],
            [0, 0, 1]
        ])