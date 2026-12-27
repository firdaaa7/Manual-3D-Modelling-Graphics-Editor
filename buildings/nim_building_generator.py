from geometry.mesh_system import MeshObject, Material
from geometry.primitive_generator import PrimitiveGenerator
from geometry.brep_system import BRepModel


class NIMBuildingGenerator:
    """
    Generator 5 Model Bangunan 3D berdasarkan 3 Digit Terakhir NIM Anggota:
    - NIM 015 (Firdausy Ilmi Febiyanti): Bangunan Modern Bertingkat
    - NIM 002 (Fakhri Sabda Lazuardi): Bangunan Minimalis Geometris
    - NIM 025 (Marsciano Tri Julian): Bangunan Futuristik
    - NIM 035 (Marcello Airlangga): Gedung Perkantoran Modern
    - NIM 008 (Muhammad Rizki A Yudha): Bangunan Arsitektur Kreatif
    Semua komponen (pondasi, lantai, dinding, atap, pintu, jendela, balkon, dekorasi,
    dan angka NIM 3D pada fasad depan) dibangun murni dari PrimitiveGenerator manual.
    """

    DIGIT_SEGMENTS = {
        "0": ["A", "B", "C", "D", "E", "F"],
        "1": ["B", "C"],
        "2": ["A", "B", "G", "E", "D"],
        "3": ["A", "B", "G", "C", "D"],
        "4": ["F", "G", "B", "C"],
        "5": ["A", "F", "G", "C", "D"],
        "6": ["A", "F", "E", "D", "C", "G"],
        "7": ["A", "B", "C"],
        "8": ["A", "B", "C", "D", "E", "F", "G"],
        "9": ["A", "B", "C", "D", "F", "G"],
    }

    @staticmethod
    def _add_3d_nim_sign(target_mesh, nim_str, center_x, center_y, front_z, scale=0.22):
        """Membentuk 3 digit angka NIM sebagai blok 3D ekstrusi (bukan teks 2D) pada fasad bangunan."""
        w = 0.8 * scale
        h = 1.4 * scale
        t = 0.18 * scale
        d = 0.14 * scale
        spacing = 1.15 * scale
        start_x = center_x - spacing

        for idx, ch in enumerate(nim_str[:3]):
            cx = start_x + idx * spacing
            segs = NIMBuildingGenerator.DIGIT_SEGMENTS.get(ch, [])
            for s in segs:
                if s == "A":
                    bar = PrimitiveGenerator.create_block(w, t, d)
                    target_mesh.merge_mesh(bar, offset=(cx, center_y + h / 2.0, front_z))
                elif s == "D":
                    bar = PrimitiveGenerator.create_block(w, t, d)
                    target_mesh.merge_mesh(bar, offset=(cx, center_y - h / 2.0, front_z))
                elif s == "G":
                    bar = PrimitiveGenerator.create_block(w, t, d)
                    target_mesh.merge_mesh(bar, offset=(cx, center_y, front_z))
                elif s == "B":
                    bar = PrimitiveGenerator.create_block(t, h / 2.0, d)
                    target_mesh.merge_mesh(bar, offset=(cx + w / 2.0, center_y + h / 4.0, front_z))
                elif s == "C":
                    bar = PrimitiveGenerator.create_block(t, h / 2.0, d)
                    target_mesh.merge_mesh(bar, offset=(cx + w / 2.0, center_y - h / 4.0, front_z))
                elif s == "F":
                    bar = PrimitiveGenerator.create_block(t, h / 2.0, d)
                    target_mesh.merge_mesh(bar, offset=(cx - w / 2.0, center_y + h / 4.0, front_z))
                elif s == "E":
                    bar = PrimitiveGenerator.create_block(t, h / 2.0, d)
                    target_mesh.merge_mesh(bar, offset=(cx - w / 2.0, center_y - h / 4.0, front_z))

    @staticmethod
    def build_015(name="NIM 015 - Modern Bertingkat"):
        """Bangunan Modern Bertingkat dengan pondasi, 3 tingkat, balkon, pintu, jendela, dan atap pelana."""
        m = MeshObject(name, "Building_015", [], [], material=Material(base_color=(96, 165, 250), diffuse_color=(96, 165, 250)))
        # Pondasi
        m.merge_mesh(PrimitiveGenerator.create_block(2.6, 0.25, 2.2), offset=(0, 0.125, 0))
        # Lantai 1 & 2 (Dinding utama)
        m.merge_mesh(PrimitiveGenerator.create_block(2.2, 1.3, 1.8), offset=(0, 0.9, 0))
        # Balkon lantai 2
        m.merge_mesh(PrimitiveGenerator.create_block(1.4, 0.12, 0.55), offset=(0, 1.55, 1.12))
        # Lantai 3 (Setback modern)
        m.merge_mesh(PrimitiveGenerator.create_block(1.6, 0.95, 1.4), offset=(0, 2.02, -0.1))
        # Atap miring (2 Wedge)
        m.merge_mesh(PrimitiveGenerator.create_wedge(0.95, 0.55, 1.6), offset=(0.45, 2.75, -0.1))
        m.merge_mesh(PrimitiveGenerator.create_wedge(0.95, 0.55, 1.6), offset=(-0.45, 2.75, -0.1), rot=(0, 180, 0))
        # Pintu & Jendela 3D
        m.merge_mesh(PrimitiveGenerator.create_block(0.45, 0.72, 0.12), offset=(0, 0.61, 0.92))
        m.merge_mesh(PrimitiveGenerator.create_block(0.42, 0.42, 0.1), offset=(-0.68, 1.0, 0.92))
        m.merge_mesh(PrimitiveGenerator.create_block(0.42, 0.42, 0.1), offset=(0.68, 1.0, 0.92))
        # Identitas NIM 015 di fasad lantai 3
        NIMBuildingGenerator._add_3d_nim_sign(m, "015", 0.0, 2.05, 0.68, scale=0.30)
        m.brep = BRepModel.from_mesh(m.vertices, m.triangles)
        return m

    @staticmethod
    def build_002(name="NIM 002 - Minimalis Geometris"):
        """Bangunan Minimalis Geometris dengan blok asimetris, pilar silinder, kanopi, dan teras."""
        m = MeshObject(name, "Building_002", [], [], material=Material(base_color=(52, 211, 153), diffuse_color=(52, 211, 153)))
        # Pondasi bertangga
        m.merge_mesh(PrimitiveGenerator.create_block(2.7, 0.22, 2.2), offset=(0, 0.11, 0))
        # Sayap kiri (tinggi) & kanan (rendah)
        m.merge_mesh(PrimitiveGenerator.create_block(1.3, 2.1, 1.6), offset=(-0.5, 1.27, 0))
        m.merge_mesh(PrimitiveGenerator.create_block(1.1, 1.2, 1.5), offset=(0.65, 0.82, 0.05))
        # Atap datar overhang minimalis
        m.merge_mesh(PrimitiveGenerator.create_block(1.55, 0.14, 1.85), offset=(-0.5, 2.38, 0.08))
        m.merge_mesh(PrimitiveGenerator.create_block(1.35, 0.12, 1.75), offset=(0.65, 1.48, 0.1))
        # Pilar silinder dekoratif
        m.merge_mesh(PrimitiveGenerator.create_cylinder(0.11, 1.2, 10), offset=(1.08, 0.82, 0.82))
        # Pintu & Jendela
        m.merge_mesh(PrimitiveGenerator.create_block(0.42, 0.72, 0.1), offset=(0.55, 0.58, 0.82))
        m.merge_mesh(PrimitiveGenerator.create_block(0.75, 0.35, 0.1), offset=(-0.5, 0.95, 0.82))
        # Identitas NIM 002
        NIMBuildingGenerator._add_3d_nim_sign(m, "002", -0.5, 1.82, 0.88, scale=0.28)
        m.brep = BRepModel.from_mesh(m.vertices, m.triangles)
        return m

    @staticmethod
    def build_025(name="NIM 025 - Futuristik"):
        """Bangunan Futuristik dengan menara silinder, cincin torus melayang, kubah bola, dan podium."""
        m = MeshObject(name, "Building_025", [], [], material=Material(base_color=(192, 132, 252), diffuse_color=(192, 132, 252)))
        # Pondasi & Podium
        m.merge_mesh(PrimitiveGenerator.create_cylinder(1.35, 0.25, 14), offset=(0, 0.125, 0))
        # Menara utama silinder
        m.merge_mesh(PrimitiveGenerator.create_cylinder(0.85, 2.2, 14), offset=(0, 1.35, 0))
        # Cincin observasi (Torus)
        m.merge_mesh(PrimitiveGenerator.create_torus(1.05, 0.16, 14, 8), offset=(0, 1.65, 0))
        # Kubah atas (Sphere) + Puncak Cone
        m.merge_mesh(PrimitiveGenerator.create_sphere(0.68, 8, 12), offset=(0, 2.55, 0))
        m.merge_mesh(PrimitiveGenerator.create_cone(0.22, 0.75, 10), offset=(0, 3.35, 0))
        # Pintu masuk futuristik
        m.merge_mesh(PrimitiveGenerator.create_block(0.5, 0.75, 0.35), offset=(0, 0.62, 0.85))
        # Papan fasad + Identitas NIM 025
        m.merge_mesh(PrimitiveGenerator.create_block(1.3, 0.55, 0.12), offset=(0, 2.05, 0.95))
        NIMBuildingGenerator._add_3d_nim_sign(m, "025", 0.0, 2.05, 1.06, scale=0.28)
        m.brep = BRepModel.from_mesh(m.vertices, m.triangles)
        return m

    @staticmethod
    def build_035(name="NIM 035 - Gedung Perkantoran"):
        """Gedung Perkantoran Modern bertingkat tinggi dengan tekstur kaca, lobi, dan mahkota atap."""
        mat = Material(base_color=(56, 189, 248), diffuse_color=(56, 189, 248), texture_type="glass")
        m = MeshObject(name, "Building_035", [], [], material=mat)
        # Pondasi & Lobi bawah
        m.merge_mesh(PrimitiveGenerator.create_block(2.5, 0.25, 2.2), offset=(0, 0.125, 0))
        m.merge_mesh(PrimitiveGenerator.create_block(2.2, 0.75, 1.9), offset=(0, 0.625, 0))
        # Badan menara perkantoran
        m.merge_mesh(PrimitiveGenerator.create_block(1.85, 2.2, 1.55), offset=(0, 2.1, 0))
        # Mahkota atap (Penthouse + Antena silinder)
        m.merge_mesh(PrimitiveGenerator.create_block(1.25, 0.35, 1.05), offset=(0, 3.38, 0))
        m.merge_mesh(PrimitiveGenerator.create_cylinder(0.06, 0.75, 8), offset=(0, 3.9, 0))
        # Kanopi & Pintu lobi
        m.merge_mesh(PrimitiveGenerator.create_block(1.1, 0.1, 0.45), offset=(0, 0.95, 1.1))
        m.merge_mesh(PrimitiveGenerator.create_block(0.55, 0.65, 0.1), offset=(0, 0.58, 0.96))
        # Identitas NIM 035 di bagian atas fasad
        NIMBuildingGenerator._add_3d_nim_sign(m, "035", 0.0, 2.65, 0.86, scale=0.30)
        m.brep = BRepModel.from_mesh(m.vertices, m.triangles)
        return m

    @staticmethod
    def build_008(name="NIM 008 - Arsitektur Kreatif"):
        """Bangunan Arsitektur Kreatif dengan sayap wedge miring, menara kerucut, dan jembatan penghubung."""
        m = MeshObject(name, "Building_008", [], [], material=Material(base_color=(251, 146, 60), diffuse_color=(251, 146, 60)))
        # Pondasi
        m.merge_mesh(PrimitiveGenerator.create_block(2.8, 0.24, 2.2), offset=(0, 0.12, 0))
        # Sayap kiri (Wedge miring kreatif)
        m.merge_mesh(PrimitiveGenerator.create_block(1.1, 1.4, 1.5), offset=(-0.65, 0.94, 0))
        m.merge_mesh(PrimitiveGenerator.create_wedge(1.1, 0.85, 1.5), offset=(-0.65, 2.06, 0))
        # Menara kanan (Silinder + Atap Cone)
        m.merge_mesh(PrimitiveGenerator.create_cylinder(0.58, 1.85, 12), offset=(0.75, 1.16, 0))
        m.merge_mesh(PrimitiveGenerator.create_cone(0.72, 0.95, 12), offset=(0.75, 2.55, 0))
        # Jembatan penghubung tengah + Pintu
        m.merge_mesh(PrimitiveGenerator.create_block(0.85, 0.45, 0.9), offset=(0.05, 1.25, 0))
        m.merge_mesh(PrimitiveGenerator.create_block(0.42, 0.72, 0.12), offset=(-0.65, 0.6, 0.78))
        # Identitas NIM 008
        NIMBuildingGenerator._add_3d_nim_sign(m, "008", 0.0, 1.25, 0.56, scale=0.28)
        m.brep = BRepModel.from_mesh(m.vertices, m.triangles)
        return m

    @staticmethod
    def create_gallery():
        """Scene khusus NIM Building Gallery yang menampilkan kelima bangunan sekaligus."""
        b1 = NIMBuildingGenerator.build_015()
        b1.position = [-6.0, 0.0, 0.0]

        b2 = NIMBuildingGenerator.build_002()
        b2.position = [-3.0, 0.0, 0.0]

        b3 = NIMBuildingGenerator.build_025()
        b3.position = [0.0, 0.0, 0.0]

        b4 = NIMBuildingGenerator.build_035()
        b4.position = [3.0, 0.0, 0.0]

        b5 = NIMBuildingGenerator.build_008()
        b5.position = [6.0, 0.0, 0.0]

        return [b1, b2, b3, b4, b5]
