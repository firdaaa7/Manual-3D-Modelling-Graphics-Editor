from rendering.texture_mapping import TextureMapper


class ShadingEngine:
    """
    Software Surface Shading manual menggunakan Phong Illumination Model:
    I = Ambient + Diffuse * max(0, N.L) + Specular * (max(0, R.V))^shininess
    """

    @staticmethod
    def compute_phong(
        world_pos,
        normal,
        cam_pos,
        light_pos,
        light_intensity,
        material,
        uv=(0.0, 0.0),
    ):
        N = normal.normalized()
        L = (light_pos - world_pos).normalized()
        V = (cam_pos - world_pos).normalized()

        # Pastikan normal menghadap ke sisi cahaya/kamera untuk dua sisi jika diperlukan
        ndotl = max(0.0, N.dot(L))

        # Ambient
        ka = 0.28
        ar = material.ambient_color[0] * ka
        ag = material.ambient_color[1] * ka
        ab = material.ambient_color[2] * ka

        # Base / Texture sampling manual
        tex_rgb = TextureMapper.sample(material.texture_type, uv[0], uv[1], material.base_color)
        diff_scale = ndotl * light_intensity * 0.85
        dr = tex_rgb[0] * diff_scale
        dg = tex_rgb[1] * diff_scale
        db = tex_rgb[2] * diff_scale

        # Specular (Phong reflection vector R = 2*(N.L)*N - L)
        sr = sg = sb = 0.0
        if ndotl > 0.0:
            R = (N * (2.0 * ndotl) - L).normalized()
            rdotv = max(0.0, R.dot(V))
            if rdotv > 0.0:
                spec_factor = (rdotv ** material.specular_power) * light_intensity * 0.65
                sr = material.specular_color[0] * spec_factor
                sg = material.specular_color[1] * spec_factor
                sb = material.specular_color[2] * spec_factor

        r = max(0, min(255, int(ar + dr + sr)))
        g = max(0, min(255, int(ag + dg + sg)))
        b = max(0, min(255, int(ab + db + sb)))
        return (r, g, b)
