from math3d.vector_matrix import Vec3
from math3d.transformation_engine import TransformationEngine


class Material:
    """Konfigurasi surface shading / Phong material."""

    def __init__(
        self,
        base_color=(100, 160, 235),
        ambient_color=(35, 45, 65),
        diffuse_color=(100, 160, 235),
        specular_color=(255, 255, 255),
        specular_power=32.0,
        texture_type="none",
    ):
        self.base_color = tuple(base_color)
        self.ambient_color = tuple(ambient_color)
        self.diffuse_color = tuple(diffuse_color)
        self.specular_color = tuple(specular_color)
        self.specular_power = float(specular_power)
        self.texture_type = texture_type  # 'none', 'checker', 'brick', 'glass'


class MeshObject:
    """
    Struktur Triangle Mesh / Polygon Mesh:
    - vertices: list[Vec3]
    - triangles: list[tuple[int, int, int]] (Triangle Index List)
    - uvs: list[tuple[float, float]]
    - lines: list[tuple[int, int]] (untuk primitif LINES)
    - is_point_cloud: bool (untuk primitif POINTS)
    """

    def __init__(
        self,
        name,
        primitive_type,
        vertices,
        triangles=None,
        uvs=None,
        lines=None,
        is_point_cloud=False,
        material=None,
        brep=None,
    ):
        self.name = name
        self.primitive_type = primitive_type
        self.vertices = [v if isinstance(v, Vec3) else Vec3(*v) for v in vertices]
        self.triangles = list(triangles) if triangles else []
        self.uvs = list(uvs) if uvs else [(0.0, 0.0)] * len(self.vertices)
        self.lines = list(lines) if lines else []
        self.is_point_cloud = is_point_cloud
        self.material = material if material else Material()
        self.brep = brep

        # Parameter Transformasi Affine
        self.position = [0.0, 0.0, 0.0]
        self.rotation = [0.0, 0.0, 0.0]
        self.scale = [1.0, 1.0, 1.0]
        self.shear = [0.0, 0.0, 0.0]
        self.reflect_plane = "none"
        self.visible = True

    def get_model_matrix(self):
        return TransformationEngine.composite_matrix(
            pos=self.position,
            rot=self.rotation,
            scale=self.scale,
            shear=self.shear,
            reflect_plane=self.reflect_plane,
        )

    def reset_transform(self):
        self.position = [0.0, 0.0, 0.0]
        self.rotation = [0.0, 0.0, 0.0]
        self.scale = [1.0, 1.0, 1.0]
        self.shear = [0.0, 0.0, 0.0]
        self.reflect_plane = "none"

    def get_edges(self):
        """Ekstrak daftar edge unik dari triangle index list atau line list."""
        edge_set = set()
        for a, b, c in self.triangles:
            for u, v in ((a, b), (b, c), (c, a)):
                edge_set.add((min(u, v), max(u, v)))
        for u, v in self.lines:
            edge_set.add((min(u, v), max(u, v)))
        return list(edge_set)

    def get_transform_state(self):
        return {
            "position": list(self.position),
            "rotation": list(self.rotation),
            "scale": list(self.scale),
            "shear": list(self.shear),
            "reflect_plane": self.reflect_plane,
        }

    def set_transform_state(self, state):
        self.position = list(state["position"])
        self.rotation = list(state["rotation"])
        self.scale = list(state["scale"])
        self.shear = list(state["shear"])
        self.reflect_plane = state["reflect_plane"]

    def merge_mesh(self, other, offset=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)):
        """Gabungkan mesh lain ke dalam mesh ini (untuk membangun model bangunan 3D kompleks)."""
        M = TransformationEngine.composite_matrix(pos=offset, rot=rot, scale=scale)
        base_idx = len(self.vertices)
        for v in other.vertices:
            self.vertices.append(M.mul_vec3_point(v))
        self.uvs.extend(other.uvs)
        for a, b, c in other.triangles:
            self.triangles.append((a + base_idx, b + base_idx, c + base_idx))
        for u, v in other.lines:
            self.lines.append((u + base_idx, v + base_idx))
