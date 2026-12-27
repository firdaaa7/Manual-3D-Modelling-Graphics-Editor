import math
from math3d.vector_matrix import Vec3
from geometry.mesh_system import MeshObject, Material
from geometry.brep_system import BRepModel


class PrimitiveGenerator:
    """Generator manual 6 bentuk solid dasar, Graphics Primitives, Points, dan Lines."""

    @staticmethod
    def create_block(width=1.6, height=1.6, depth=1.6, name="Block", color=(96, 165, 250)):
        hx, hy, hz = width / 2.0, height / 2.0, depth / 2.0
        # 8 vertex kubus
        verts = [
            Vec3(-hx, -hy,  hz), Vec3( hx, -hy,  hz), Vec3( hx,  hy,  hz), Vec3(-hx,  hy,  hz),  # Front
            Vec3(-hx, -hy, -hz), Vec3( hx, -hy, -hz), Vec3( hx,  hy, -hz), Vec3(-hx,  hy, -hz),  # Back
        ]
        uvs = [
            (0, 1), (1, 1), (1, 0), (0, 0),
            (1, 1), (0, 1), (0, 0), (1, 0),
        ]
        # 12 segitiga (CCW dari luar)
        tris = [
            (0, 1, 2), (0, 2, 3),  # Front (+Z)
            (5, 4, 7), (5, 7, 6),  # Back (-Z)
            (4, 0, 3), (4, 3, 7),  # Left (-X)
            (1, 5, 6), (1, 6, 2),  # Right (+X)
            (3, 2, 6), (3, 6, 7),  # Top (+Y)
            (4, 5, 1), (4, 1, 0),  # Bottom (-Y)
        ]
        brep = BRepModel.from_mesh(verts, tris)
        return MeshObject(name, "Block", verts, tris, uvs, material=Material(base_color=color, diffuse_color=color), brep=brep)

    @staticmethod
    def create_sphere(radius=1.0, stacks=10, slices=14, name="Sphere", color=(52, 211, 153)):
        verts = []
        uvs = []
        tris = []
        for i in range(stacks + 1):
            phi = math.pi * i / stacks
            y = radius * math.cos(phi)
            r_ring = radius * math.sin(phi)
            v_coord = i / stacks
            for j in range(slices + 1):
                theta = 2.0 * math.pi * j / slices
                x = r_ring * math.cos(theta)
                z = r_ring * math.sin(theta)
                verts.append(Vec3(x, y, z))
                uvs.append((j / slices, v_coord))

        ring_len = slices + 1
        for i in range(stacks):
            for j in range(slices):
                a = i * ring_len + j
                b = a + ring_len
                c = b + 1
                d = a + 1
                if i != 0:
                    tris.append((a, d, b))
                if i != stacks - 1:
                    tris.append((d, c, b))

        brep = BRepModel.from_mesh(verts, tris)
        return MeshObject(name, "Sphere", verts, tris, uvs, material=Material(base_color=color, diffuse_color=color), brep=brep)

    @staticmethod
    def create_cylinder(radius=0.8, height=1.8, segments=16, name="Cylinder", color=(251, 191, 36)):
        hy = height / 2.0
        verts = [Vec3(0, hy, 0), Vec3(0, -hy, 0)]  # 0: top center, 1: bottom center
        uvs = [(0.5, 0.5), (0.5, 0.5)]
        tris = []

        for i in range(segments):
            ang = 2.0 * math.pi * i / segments
            x, z = radius * math.cos(ang), radius * math.sin(ang)
            verts.append(Vec3(x, hy, z))   # top ring: 2 + 2*i
            uvs.append((i / segments, 0.0))
            verts.append(Vec3(x, -hy, z))  # bot ring: 3 + 2*i
            uvs.append((i / segments, 1.0))

        for i in range(segments):
            ni = (i + 1) % segments
            t0, b0 = 2 + 2 * i, 3 + 2 * i
            t1, b1 = 2 + 2 * ni, 3 + 2 * ni
            # Side quad -> 2 triangles (CCW outward)
            tris.append((t0, t1, b0))
            tris.append((t1, b1, b0))
            # Top cap
            tris.append((0, t1, t0))
            # Bottom cap
            tris.append((1, b0, b1))

        brep = BRepModel.from_mesh(verts, tris)
        return MeshObject(name, "Cylinder", verts, tris, uvs, material=Material(base_color=color, diffuse_color=color), brep=brep)

    @staticmethod
    def create_cone(radius=0.9, height=1.8, segments=16, name="Cone", color=(248, 113, 113)):
        hy = height / 2.0
        verts = [Vec3(0, hy, 0), Vec3(0, -hy, 0)]  # 0: apex, 1: base center
        uvs = [(0.5, 0.0), (0.5, 1.0)]
        tris = []

        for i in range(segments):
            ang = 2.0 * math.pi * i / segments
            verts.append(Vec3(radius * math.cos(ang), -hy, radius * math.sin(ang)))
            uvs.append((i / segments, 1.0))

        for i in range(segments):
            ni = (i + 1) % segments
            b0, b1 = 2 + i, 2 + ni
            tris.append((0, b1, b0))  # Side
            tris.append((1, b0, b1))  # Base

        brep = BRepModel.from_mesh(verts, tris)
        return MeshObject(name, "Cone", verts, tris, uvs, material=Material(base_color=color, diffuse_color=color), brep=brep)

    @staticmethod
    def create_torus(major_r=1.0, minor_r=0.35, major_seg=18, minor_seg=10, name="Torus", color=(192, 132, 252)):
        verts = []
        uvs = []
        tris = []
        for i in range(major_seg):
            theta = 2.0 * math.pi * i / major_seg
            ct, st = math.cos(theta), math.sin(theta)
            for j in range(minor_seg):
                phi = 2.0 * math.pi * j / minor_seg
                cp, sp = math.cos(phi), math.sin(phi)
                r = major_r + minor_r * cp
                verts.append(Vec3(r * ct, minor_r * sp, r * st))
                uvs.append((i / major_seg, j / minor_seg))

        for i in range(major_seg):
            ni = (i + 1) % major_seg
            for j in range(minor_seg):
                nj = (j + 1) % minor_seg
                a = i * minor_seg + j
                b = ni * minor_seg + j
                c = ni * minor_seg + nj
                d = i * minor_seg + nj
                tris.append((a, b, d))
                tris.append((b, c, d))

        brep = BRepModel.from_mesh(verts, tris)
        return MeshObject(name, "Torus", verts, tris, uvs, material=Material(base_color=color, diffuse_color=color), brep=brep)

    @staticmethod
    def create_wedge(width=1.6, height=1.4, depth=1.6, name="Wedge", color=(251, 146, 60)):
        hx, hy, hz = width / 2.0, height / 2.0, depth / 2.0
        verts = [
            Vec3(-hx, -hy,  hz), Vec3( hx, -hy,  hz), Vec3(-hx,  hy,  hz),  # Front triangle
            Vec3(-hx, -hy, -hz), Vec3( hx, -hy, -hz), Vec3(-hx,  hy, -hz),  # Back triangle
        ]
        uvs = [(0, 1), (1, 1), (0, 0), (1, 1), (0, 1), (1, 0)]
        tris = [
            (0, 1, 2),              # Front
            (4, 3, 5),              # Back
            (3, 0, 2), (3, 2, 5),   # Left vertical
            (3, 4, 1), (3, 1, 0),   # Bottom
            (1, 4, 5), (1, 5, 2),   # Sloped face
        ]
        brep = BRepModel.from_mesh(verts, tris)
        return MeshObject(name, "Wedge", verts, tris, uvs, material=Material(base_color=color, diffuse_color=color), brep=brep)

    # ------------------------------------------------------------------------
    # 3.3 GRAPHICS PRIMITIVES (TRIANGLES, TRIANGLE_STRIP, TRIANGLE_FAN, QUADS, QUADS_STRIP)
    # ------------------------------------------------------------------------
    @staticmethod
    def from_graphics_primitive(mode, vertices, name=None, color=(56, 189, 248)):
        """Konversi manual primitif grafis menjadi Triangle Index List."""
        verts = [v if isinstance(v, Vec3) else Vec3(*v) for v in vertices]
        tris = []
        n = len(verts)

        if mode == "TRIANGLES":
            for i in range(0, n - 2, 3):
                tris.append((i, i + 1, i + 2))
        elif mode == "TRIANGLE_STRIP":
            for i in range(n - 2):
                if i % 2 == 0:
                    tris.append((i, i + 1, i + 2))
                else:
                    tris.append((i + 1, i, i + 2))
        elif mode == "TRIANGLE_FAN":
            for i in range(1, n - 1):
                tris.append((0, i, i + 1))
        elif mode == "QUADS":
            for i in range(0, n - 3, 4):
                tris.append((i, i + 1, i + 2))
                tris.append((i, i + 2, i + 3))
        elif mode == "QUADS_STRIP":
            for i in range(0, n - 3, 2):
                tris.append((i, i + 1, i + 3))
                tris.append((i, i + 3, i + 2))

        uvs = [(i / max(1, n - 1), (i % 2)) for i in range(n)]
        brep = BRepModel.from_mesh(verts, tris)
        return MeshObject(
            name or f"Prim_{mode}", mode, verts, tris, uvs,
            material=Material(base_color=color, diffuse_color=color), brep=brep
        )

    @staticmethod
    def create_demo_graphics_primitive(mode):
        if mode == "TRIANGLES":
            pts = [(-1.5, -0.6, 0), (-0.2, -0.6, 0), (-0.85, 0.9, 0.3),
                   (0.2, -0.6, 0), (1.5, -0.6, 0), (0.85, 0.9, -0.3)]
        elif mode == "TRIANGLE_STRIP":
            pts = [(-1.6, -0.7, 0.2), (-1.2, 0.7, -0.2), (-0.4, -0.7, -0.2),
                   (0.0, 0.7, 0.2), (0.8, -0.7, 0.2), (1.4, 0.7, -0.2)]
        elif mode == "TRIANGLE_FAN":
            pts = [(0.0, 0.0, 0.4)] + [
                (1.2 * math.cos(2 * math.pi * i / 7), 1.2 * math.sin(2 * math.pi * i / 7), 0.0)
                for i in range(8)
            ]
        elif mode == "QUADS":
            pts = [(-1.5, -0.6, 0.2), (-0.2, -0.6, 0.2), (-0.2, 0.8, 0.2), (-1.5, 0.8, 0.2),
                   (0.2, -0.6, -0.2), (1.5, -0.6, -0.2), (1.5, 0.8, -0.2), (0.2, 0.8, -0.2)]
        else:  # QUADS_STRIP
            pts = [(-1.6, -0.7, 0.0), (-1.6, 0.7, 0.0),
                   (-0.5, -0.7, 0.5), (-0.5, 0.7, 0.5),
                   (0.5, -0.7, 0.5), (0.5, 0.7, 0.5),
                   (1.6, -0.7, 0.0), (1.6, 0.7, 0.0)]
        return PrimitiveGenerator.from_graphics_primitive(mode, pts)

    # ------------------------------------------------------------------------
    # 3.5 POINTS & LINES PRIMITIVES
    # ------------------------------------------------------------------------
    @staticmethod
    def create_points_cloud(name="Points3D", color=(244, 63, 94)):
        pts = []
        for i in range(24):
            t = i * 0.45
            pts.append(Vec3(math.cos(t) * 1.1, -1.0 + i * 0.09, math.sin(t) * 1.1))
        return MeshObject(name, "POINTS", pts, is_point_cloud=True, material=Material(base_color=color, diffuse_color=color))

    @staticmethod
    def create_lines_object(name="Lines3D", color=(234, 179, 8)):
        pts = [
            Vec3(-1.2, -0.8, 0.0), Vec3(1.2, -0.8, 0.0),
            Vec3(1.2, 0.8, 0.0), Vec3(-1.2, 0.8, 0.0),
            Vec3(0.0, 0.0, 1.4), Vec3(0.0, 0.0, -1.4),
        ]
        lines = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 4), (1, 4), (2, 4), (3, 4), (4, 5)]
        return MeshObject(name, "LINES", pts, lines=lines, material=Material(base_color=color, diffuse_color=color))
