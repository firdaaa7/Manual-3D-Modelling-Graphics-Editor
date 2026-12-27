from math3d.vector_matrix import Vec3, Vec4


class ClipVertex:
    """Vertex pada Clip Space lengkap dengan atribut (normal, world_pos, uv) untuk interpolasi saat clipping."""
    __slots__ = ("clip", "world", "normal", "uv")

    def __init__(self, clip, world, normal, uv):
        self.clip = clip
        self.world = world
        self.normal = normal
        self.uv = uv


class ClippingEngine:
    """
    3D Clipping Volume manual terhadap 6 bidang:
    Left (x >= -w), Right (x <= w), Bottom (y >= -w), Top (y <= w),
    Near (z >= -w), Far (z <= w) menggunakan algoritma Sutherland-Hodgman 4D.
    """

    PLANES = (
        lambda c: c.x + c.w,   # Left:   x + w >= 0
        lambda c: c.w - c.x,   # Right:  w - x >= 0
        lambda c: c.y + c.w,   # Bottom: y + w >= 0
        lambda c: c.w - c.y,   # Top:    w - y >= 0
        lambda c: c.z + c.w,   # Near:   z + w >= 0
        lambda c: c.w - c.z,   # Far:    w - z >= 0
    )

    @staticmethod
    def _lerp_vertex(a, b, t):
        c = Vec4(
            a.clip.x + t * (b.clip.x - a.clip.x),
            a.clip.y + t * (b.clip.y - a.clip.y),
            a.clip.z + t * (b.clip.z - a.clip.z),
            a.clip.w + t * (b.clip.w - a.clip.w),
        )
        w = a.world + (b.world - a.world) * t
        n = (a.normal + (b.normal - a.normal) * t).normalized()
        uv = (a.uv[0] + t * (b.uv[0] - a.uv[0]), a.uv[1] + t * (b.uv[1] - a.uv[1]))
        return ClipVertex(c, w, n, uv)

    @staticmethod
    def clip_triangle(v0, v1, v2):
        """Memotong segitiga terhadap 6 bidang frustum -> mengembalikan daftar segitiga hasil potong."""
        poly = [v0, v1, v2]
        for plane_fn in ClippingEngine.PLANES:
            if not poly:
                return []
            out = []
            prev = poly[-1]
            prev_d = plane_fn(prev.clip)
            for curr in poly:
                curr_d = plane_fn(curr.clip)
                if curr_d >= 0.0:
                    if prev_d < 0.0:
                        t = prev_d / (prev_d - curr_d)
                        out.append(ClippingEngine._lerp_vertex(prev, curr, t))
                    out.append(curr)
                elif prev_d >= 0.0:
                    t = prev_d / (prev_d - curr_d)
                    out.append(ClippingEngine._lerp_vertex(prev, curr, t))
                prev = curr
                prev_d = curr_d
            poly = out

        if len(poly) < 3:
            return []
        # Triangulasi fan untuk poligon hasil clipping
        result = []
        for i in range(1, len(poly) - 1):
            result.append((poly[0], poly[i], poly[i + 1]))
        return result

    @staticmethod
    def clip_line(c0, c1):
        """Memotong segmen garis 4D terhadap 6 bidang frustum."""
        t0, t1 = 0.0, 1.0
        for plane_fn in ClippingEngine.PLANES:
            d0 = plane_fn(c0)
            d1 = plane_fn(c1)
            if d0 < 0.0 and d1 < 0.0:
                return None
            if d0 < 0.0:
                t = d0 / (d0 - d1)
                if t > t0:
                    t0 = t
            elif d1 < 0.0:
                t = d0 / (d0 - d1)
                if t < t1:
                    t1 = t
            if t0 > t1:
                return None

        def interp(t):
            return Vec4(
                c0.x + t * (c1.x - c0.x),
                c0.y + t * (c1.y - c0.y),
                c0.z + t * (c1.z - c0.z),
                c0.w + t * (c1.w - c0.w),
            )
        return interp(t0), interp(t1)
