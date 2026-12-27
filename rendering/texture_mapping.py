import math


class TextureMapper:
    """
    Manual Texture Mapping berbasis koordinat UV (u, v in [0, 1]).
    Menghasilkan sampling warna RGB secara matematis tanpa fungsi tekstur library 3D.
    """

    @staticmethod
    def sample(texture_type, u, v, base_rgb):
        if texture_type == "none":
            return base_rgb

        u = u % 1.0
        v = v % 1.0

        if texture_type == "checker":
            cu = int(math.floor(u * 6.0))
            cv = int(math.floor(v * 6.0))
            if (cu + cv) % 2 == 0:
                return base_rgb
            return (int(base_rgb[0] * 0.45), int(base_rgb[1] * 0.45), int(base_rgb[2] * 0.45))

        if texture_type == "brick":
            row = int(math.floor(v * 8.0))
            fv = (v * 8.0) - row
            offset = 0.5 if (row % 2 == 1) else 0.0
            fu = (u * 4.0 + offset) % 1.0
            if fv < 0.12 or fu < 0.07:
                return (215, 210, 200)  # Garis semen
            return (
                min(255, int(base_rgb[0] * 0.95)),
                min(255, int(base_rgb[1] * 0.72)),
                min(255, int(base_rgb[2] * 0.65)),
            )

        if texture_type == "glass":
            fu = (u * 5.0) % 1.0
            fv = (v * 5.0) % 1.0
            if fu < 0.08 or fv < 0.08:
                return (55, 65, 81)  # Frame jendela kaca
            glint = 1.15 if (fu + fv) > 1.25 else 0.92
            return (
                min(255, int(base_rgb[0] * glint)),
                min(255, int(base_rgb[1] * glint)),
                min(255, int(base_rgb[2] * glint)),
            )

        return base_rgb
