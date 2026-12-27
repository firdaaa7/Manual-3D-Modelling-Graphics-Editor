import math
from math3d.vector_matrix import Vec3, Mat4


class Camera:
    """
    Viewing Transformation manual:
    - Viewing Point (Vp / position)
    - Centre Point (Cp / target)
    - Up Vector (up)
    - Viewing Axis (n, u, v)
    """

    def __init__(
        self,
        position=(4.5, 3.5, 6.5),
        target=(0.0, 0.0, 0.0),
        up=(0.0, 1.0, 0.0),
        fov=50.0,
        near=0.2,
        far=100.0,
        projection="Perspective",
        ortho_size=4.5,
    ):
        self.position = Vec3(*position)
        self.target = Vec3(*target)
        self.up = Vec3(*up)
        self.fov = float(fov)
        self.near = float(near)
        self.far = float(far)
        self.projection = projection  # 'Perspective' atau 'Orthographic'
        self.ortho_size = float(ortho_size)

    def get_basis(self):
        """Menghitung basis ortonormal kamera (u=right, v=true_up, n=viewing_axis)."""
        n = (self.position - self.target).normalized()
        if n.length() < 1e-6:
            n = Vec3(0.0, 0.0, 1.0)
        up_vec = self.up
        if abs(n.dot(up_vec.normalized())) > 0.999:
            up_vec = Vec3(0.0, 0.0, -1.0) if n.y > 0 else Vec3(0.0, 0.0, 1.0)
        u = up_vec.cross(n).normalized()
        v = n.cross(u).normalized()
        return u, v, n

    def get_view_matrix(self):
        """Matriks LookAt manual (World Space -> Camera/Eye Space)."""
        u, v, n = self.get_basis()
        p = self.position
        return Mat4([
            [u.x, u.y, u.z, -u.dot(p)],
            [v.x, v.y, v.z, -v.dot(p)],
            [n.x, n.y, n.z, -n.dot(p)],
            [0.0, 0.0, 0.0, 1.0],
        ])

    def orbit(self, d_yaw_deg, d_pitch_deg):
        """Memutar kamera mengelilingi target (orbit) secara manual."""
        offset = self.position - self.target
        r = max(0.5, offset.length())
        yaw = math.atan2(offset.x, offset.z) + math.radians(d_yaw_deg)
        pitch = math.asin(max(-0.99, min(0.99, offset.y / r))) + math.radians(d_pitch_deg)
        pitch = max(math.radians(-85.0), min(math.radians(85.0), pitch))
        self.position = Vec3(
            self.target.x + r * math.cos(pitch) * math.sin(yaw),
            self.target.y + r * math.sin(pitch),
            self.target.z + r * math.cos(pitch) * math.cos(yaw),
        )

    def pan(self, dx, dy):
        u, v, _ = self.get_basis()
        shift = u * (-dx) + v * dy
        self.position = self.position + shift
        self.target = self.target + shift

    def zoom(self, factor):
        if self.projection == "Orthographic":
            self.ortho_size = max(0.5, min(30.0, self.ortho_size * factor))
        else:
            offset = self.position - self.target
            new_len = max(1.0, min(50.0, offset.length() * factor))
            self.position = self.target + offset.normalized() * new_len

    def set_preset(self, preset):
        dist = max(3.5, (self.position - self.target).length())
        t = self.target
        if preset == "Front":
            self.position = Vec3(t.x, t.y, t.z + dist)
            self.up = Vec3(0, 1, 0)
        elif preset == "Back":
            self.position = Vec3(t.x, t.y, t.z - dist)
            self.up = Vec3(0, 1, 0)
        elif preset == "Right":
            self.position = Vec3(t.x + dist, t.y, t.z)
            self.up = Vec3(0, 1, 0)
        elif preset == "Left":
            self.position = Vec3(t.x - dist, t.y, t.z)
            self.up = Vec3(0, 1, 0)
        elif preset == "Top":
            self.position = Vec3(t.x, t.y + dist, t.z + 0.01)
            self.up = Vec3(0, 0, -1)
        elif preset == "Bottom":
            self.position = Vec3(t.x, t.y - dist, t.z + 0.01)
            self.up = Vec3(0, 0, 1)
        elif preset == "Perspective":
            self.position = Vec3(t.x + 5.0, t.y + 4.0, t.z + 7.0)
            self.up = Vec3(0, 1, 0)
            self.projection = "Perspective"
