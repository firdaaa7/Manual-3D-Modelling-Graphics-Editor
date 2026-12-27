from math3d.vector_matrix import Vec3
from geometry.primitive_generator import PrimitiveGenerator


class SceneManager:
    """Mengelola daftar objek 3D, lampu, dan preset scene."""

    def __init__(self):
        self.objects = []
        self.selected_index = 0
        self.light_pos = Vec3(6.0, 9.0, 8.0)
        self.light_intensity = 1.1
        self.load_default_scene()

    def load_default_scene(self):
        cube = PrimitiveGenerator.create_block(1.6, 1.6, 1.6, name="Cube_01", color=(96, 165, 250))
        cube.position = [-1.4, 0.8, 0.0]
        sphere = PrimitiveGenerator.create_sphere(0.95, 10, 14, name="Sphere_01", color=(52, 211, 153))
        sphere.position = [1.4, 0.95, 0.0]
        self.objects = [cube, sphere]
        self.selected_index = 0

    def add_object(self, obj):
        self.objects.append(obj)
        self.selected_index = len(self.objects) - 1
        return obj

    def remove_selected(self):
        if 0 <= self.selected_index < len(self.objects):
            self.objects.pop(self.selected_index)
            self.selected_index = min(self.selected_index, len(self.objects) - 1)

    def get_selected(self):
        if 0 <= self.selected_index < len(self.objects):
            return self.objects[self.selected_index]
        return None

    def clear(self):
        self.objects.clear()
        self.selected_index = -1
