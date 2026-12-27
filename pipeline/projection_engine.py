import math
from math3d.vector_matrix import Mat4


class ProjectionEngine:
    """Proyeksi Perspective (Frustum) dan Orthographic (Parallelepiped) manual."""

    @staticmethod
    def perspective(fov_deg, aspect, near, far):
        """Matriks Perspective Frustum -> memetakan Camera Space ke Clip Space."""
        f = 1.0 / math.tan(math.radians(fov_deg) / 2.0)
        nf = near - far
        return Mat4([
            [f / max(1e-6, aspect), 0.0, 0.0, 0.0],
            [0.0, f, 0.0, 0.0],
            [0.0, 0.0, (far + near) / nf, (2.0 * far * near) / nf],
            [0.0, 0.0, -1.0, 0.0],
        ])

    @staticmethod
    def orthographic(left, right, bottom, top, near, far):
        """Matriks Orthographic Parallelepiped -> mempertahankan dimensi metrik."""
        rl = right - left
        tb = top - bottom
        fn = far - near
        return Mat4([
            [2.0 / rl, 0.0, 0.0, -(right + left) / rl],
            [0.0, 2.0 / tb, 0.0, -(top + bottom) / tb],
            [0.0, 0.0, -2.0 / fn, -(far + near) / fn],
            [0.0, 0.0, 0.0, 1.0],
        ])

    @staticmethod
    def get_matrix(camera, aspect):
        if camera.projection == "Orthographic":
            h = camera.ortho_size
            w = h * aspect
            return ProjectionEngine.orthographic(-w, w, -h, h, camera.near, camera.far)
        return ProjectionEngine.perspective(camera.fov, aspect, camera.near, camera.far)
