from math3d.vector_matrix import Vec3


class NormalCalculator:
    """Menghitung Face Normal (untuk Flat Shading) dan Averaged Vertex Normal (untuk Smooth Shading)."""

    @staticmethod
    def face_normal(v0, v1, v2):
        e1 = v1 - v0
        e2 = v2 - v0
        return e1.cross(e2).normalized()

    @staticmethod
    def compute_vertex_normals(world_verts, triangles):
        acc = [Vec3(0.0, 0.0, 0.0) for _ in world_verts]
        for a, b, c in triangles:
            fn = NormalCalculator.face_normal(world_verts[a], world_verts[b], world_verts[c])
            acc[a] = acc[a] + fn
            acc[b] = acc[b] + fn
            acc[c] = acc[c] + fn
        return [n.normalized() if n.length() > 1e-8 else Vec3(0.0, 1.0, 0.0) for n in acc]
