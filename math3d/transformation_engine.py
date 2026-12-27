import copy
import math
from math3d.vector_matrix import Mat4


class TransformationEngine:
    """Generator matriks affine 3D 4x4 manual dan Composite Matrix."""

    @staticmethod
    def translation(tx, ty, tz):
        return Mat4([
            [1.0, 0.0, 0.0, tx],
            [0.0, 1.0, 0.0, ty],
            [0.0, 0.0, 1.0, tz],
            [0.0, 0.0, 0.0, 1.0],
        ])

    @staticmethod
    def rotation_x(deg):
        r = math.radians(deg)
        c, s = math.cos(r), math.sin(r)
        return Mat4([
            [1.0, 0.0, 0.0, 0.0],
            [0.0, c, -s, 0.0],
            [0.0, s, c, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ])

    @staticmethod
    def rotation_y(deg):
        r = math.radians(deg)
        c, s = math.cos(r), math.sin(r)
        return Mat4([
            [c, 0.0, s, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [-s, 0.0, c, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ])

    @staticmethod
    def rotation_z(deg):
        r = math.radians(deg)
        c, s = math.cos(r), math.sin(r)
        return Mat4([
            [c, -s, 0.0, 0.0],
            [s, c, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ])

    @staticmethod
    def scaling(sx, sy, sz):
        return Mat4([
            [sx, 0.0, 0.0, 0.0],
            [0.0, sy, 0.0, 0.0],
            [0.0, 0.0, sz, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ])

    @staticmethod
    def shearing(sh_xy=0.0, sh_xz=0.0, sh_yx=0.0, sh_yz=0.0, sh_zx=0.0, sh_zy=0.0):
        return Mat4([
            [1.0, sh_xy, sh_xz, 0.0],
            [sh_yx, 1.0, sh_yz, 0.0],
            [sh_zx, sh_zy, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ])

    @staticmethod
    def reflection(plane="none"):
        """Refleksi terhadap bidang XY (z=-z), XZ (y=-y), atau YZ (x=-x)."""
        if plane == "XY":
            return TransformationEngine.scaling(1.0, 1.0, -1.0)
        if plane == "XZ":
            return TransformationEngine.scaling(1.0, -1.0, 1.0)
        if plane == "YZ":
            return TransformationEngine.scaling(-1.0, 1.0, 1.0)
        return Mat4.identity()

    @staticmethod
    def composite_matrix(
        pos=(0.0, 0.0, 0.0),
        rot=(0.0, 0.0, 0.0),
        scale=(1.0, 1.0, 1.0),
        shear=(0.0, 0.0, 0.0),
        reflect_plane="none",
    ):
        """
        Composite Matrix (Current Transformation Matrix):
        M = T * Rz * Ry * Rx * Sh * Ref * S
        Urutan: Scale -> Reflect -> Shear -> Rotate (X, Y, Z) -> Translate.
        """
        T = TransformationEngine.translation(*pos)
        Rx = TransformationEngine.rotation_x(rot[0])
        Ry = TransformationEngine.rotation_y(rot[1])
        Rz = TransformationEngine.rotation_z(rot[2])
        Sh = TransformationEngine.shearing(sh_xy=shear[0], sh_yz=shear[1], sh_zx=shear[2])
        Ref = TransformationEngine.reflection(reflect_plane)
        S = TransformationEngine.scaling(*scale)
        return T @ Rz @ Ry @ Rx @ Sh @ Ref @ S


class TransformHistory:
    """Undo / Redo stack untuk transformasi objek."""

    def __init__(self, limit=40):
        self.undo_stack = []
        self.redo_stack = []
        self.limit = limit

    def push(self, state):
        self.undo_stack.append(copy.deepcopy(state))
        if len(self.undo_stack) > self.limit:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def undo(self, current_state):
        if not self.undo_stack:
            return None
        self.redo_stack.append(copy.deepcopy(current_state))
        return self.undo_stack.pop()

    def redo(self, current_state):
        if not self.redo_stack:
            return None
        self.undo_stack.append(copy.deepcopy(current_state))
        return self.redo_stack.pop()
