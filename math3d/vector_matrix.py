import math


class Vec3:
    """Vektor 3D manual untuk posisi, arah, dan normal."""
    __slots__ = ("x", "y", "z")

    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

    def __add__(self, o):
        return Vec3(self.x + o.x, self.y + o.y, self.z + o.z)

    def __sub__(self, o):
        return Vec3(self.x - o.x, self.y - o.y, self.z - o.z)

    def __mul__(self, s):
        return Vec3(self.x * s, self.y * s, self.z * s)

    def __rmul__(self, s):
        return Vec3(self.x * s, self.y * s, self.z * s)

    def __truediv__(self, s):
        return Vec3(self.x / s, self.y / s, self.z / s)

    def __neg__(self):
        return Vec3(-self.x, -self.y, -self.z)

    def dot(self, o):
        return self.x * o.x + self.y * o.y + self.z * o.z

    def cross(self, o):
        return Vec3(
            self.y * o.z - self.z * o.y,
            self.z * o.x - self.x * o.z,
            self.x * o.y - self.y * o.x,
        )

    def length(self):
        return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)

    def normalized(self):
        l = self.length()
        if l < 1e-9:
            return Vec3(0.0, 0.0, 0.0)
        return Vec3(self.x / l, self.y / l, self.z / l)

    def to_vec4(self, w=1.0):
        return Vec4(self.x, self.y, self.z, w)

    def to_tuple(self):
        return (self.x, self.y, self.z)

    def __repr__(self):
        return f"Vec3({self.x:.2f}, {self.y:.2f}, {self.z:.2f})"


class Vec4:
    """Vektor homogen 4D (x, y, z, w) untuk pipeline transformasi 4x4."""
    __slots__ = ("x", "y", "z", "w")

    def __init__(self, x=0.0, y=0.0, z=0.0, w=1.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)
        self.w = float(w)

    def to_vec3(self):
        return Vec3(self.x, self.y, self.z)

    def perspective_divide(self):
        if abs(self.w) < 1e-9:
            return Vec3(self.x, self.y, self.z)
        return Vec3(self.x / self.w, self.y / self.w, self.z / self.w)

    def __repr__(self):
        return f"Vec4({self.x:.2f}, {self.y:.2f}, {self.z:.2f}, {self.w:.2f})"


class Mat4:
    """Matriks homogen 4x4 (row-major) dengan operasi perkalian manual."""

    def __init__(self, m=None):
        if m is None:
            self.m = [
                [1.0, 0.0, 0.0, 0.0],
                [0.0, 1.0, 0.0, 0.0],
                [0.0, 0.0, 1.0, 0.0],
                [0.0, 0.0, 0.0, 1.0],
            ]
        else:
            self.m = [[float(val) for val in row] for row in m]

    @staticmethod
    def identity():
        return Mat4()

    def multiply(self, other):
        """Perkalian matriks 4x4 manual: C = A * B."""
        A = self.m
        B = other.m
        C = [[0.0] * 4 for _ in range(4)]
        for i in range(4):
            for j in range(4):
                C[i][j] = (
                    A[i][0] * B[0][j]
                    + A[i][1] * B[1][j]
                    + A[i][2] * B[2][j]
                    + A[i][3] * B[3][j]
                )
        return Mat4(C)

    def __matmul__(self, other):
        if isinstance(other, Mat4):
            return self.multiply(other)
        if isinstance(other, Vec4):
            return self.mul_vec4(other)
        if isinstance(other, Vec3):
            return self.mul_vec3_point(other)
        raise TypeError("Mat4 hanya mendukung perkalian dengan Mat4, Vec4, atau Vec3.")

    def mul_vec4(self, v):
        m = self.m
        return Vec4(
            m[0][0] * v.x + m[0][1] * v.y + m[0][2] * v.z + m[0][3] * v.w,
            m[1][0] * v.x + m[1][1] * v.y + m[1][2] * v.z + m[1][3] * v.w,
            m[2][0] * v.x + m[2][1] * v.y + m[2][2] * v.z + m[2][3] * v.w,
            m[3][0] * v.x + m[3][1] * v.y + m[3][2] * v.z + m[3][3] * v.w,
        )

    def mul_vec3_point(self, v):
        res = self.mul_vec4(Vec4(v.x, v.y, v.z, 1.0))
        return res.perspective_divide()

    def mul_vec3_dir(self, v):
        m = self.m
        return Vec3(
            m[0][0] * v.x + m[0][1] * v.y + m[0][2] * v.z,
            m[1][0] * v.x + m[1][1] * v.y + m[1][2] * v.z,
            m[2][0] * v.x + m[2][1] * v.y + m[2][2] * v.z,
        )

    def format_str(self):
        lines = []
        for row in self.m:
            lines.append("[ " + "  ".join(f"{val:6.2f}" for val in row) + " ]")
        return "\n".join(lines)
