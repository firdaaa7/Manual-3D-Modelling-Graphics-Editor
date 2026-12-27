import math
from rendering.depth_buffer import DepthBuffer
from rendering.shading_engine import ShadingEngine


class RasterizationEngine:
    """
    Manual 2D Pixel Framebuffer + Rasterizer:
    - set_pixel(x, y, rgb)
    - draw_line_bresenham (dengan & tanpa uji depth buffer)
    - rasterize_triangle_barycentric (Flat, Smooth, Textured, & Depth-Only pass)
    """

    def __init__(self, width, height, bg_rgb=(18, 22, 31)):
        self.width = width
        self.height = height
        self.bg_rgb = bg_rgb
        self.strict_edge_test = False  # False: w >= -1e-4 (bawaan) | True: w > 0.0 (uji pixel cracks)
        self.framebuffer = bytearray(width * height * 3)
        self.zbuffer = DepthBuffer(width, height)
        self.clear()

    def clear(self):
        r, g, b = self.bg_rgb
        self.framebuffer[:] = bytes([r, g, b]) * (self.width * self.height)
        self.zbuffer.clear(1.0)

    def set_pixel(self, x, y, rgb):
        if 0 <= x < self.width and 0 <= y < self.height:
            idx = (y * self.width + x) * 3
            self.framebuffer[idx] = rgb[0]
            self.framebuffer[idx + 1] = rgb[1]
            self.framebuffer[idx + 2] = rgb[2]

    def draw_point(self, x, y, rgb, size=2, clip_rect=None):
        ix, iy = int(round(x)), int(round(y))
        for dy in range(-size, size + 1):
            for dx in range(-size, size + 1):
                px, py = ix + dx, iy + dy
                if clip_rect and not (clip_rect[0] <= px < clip_rect[2] and clip_rect[1] <= py < clip_rect[3]):
                    continue
                self.set_pixel(px, py, rgb)

    def draw_line_bresenham(self, x0, y0, z0, x1, y1, z1, rgb, use_depth=False, depth_bias=0.004, clip_rect=None):
        """Algoritma garis Bresenham manual dengan interpolasi kedalaman Z."""
        ix0, iy0 = int(round(x0)), int(round(y0))
        ix1, iy1 = int(round(x1)), int(round(y1))
        dx = abs(ix1 - ix0)
        dy = abs(iy1 - iy0)
        sx = 1 if ix0 < ix1 else -1
        sy = 1 if iy0 < iy1 else -1
        err = dx - dy
        total_steps = max(dx, dy, 1)
        step = 0

        min_x, min_y, max_x, max_y = clip_rect if clip_rect else (0, 0, self.width, self.height)

        while True:
            if min_x <= ix0 < max_x and min_y <= iy0 < max_y:
                if use_depth:
                    t = step / total_steps
                    z = z0 + t * (z1 - z0)
                    if self.zbuffer.test(ix0, iy0, z, bias=depth_bias):
                        self.set_pixel(ix0, iy0, rgb)
                else:
                    self.set_pixel(ix0, iy0, rgb)
            if ix0 == ix1 and iy0 == iy1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                ix0 += sx
            if e2 < dx:
                err += dx
                iy0 += sy
            step += 1

    def draw_viewport_border(self, vp_x, vp_y, vp_w, vp_h, rgb=(71, 85, 105)):
        """Menggambar batas persegi panjang viewport dengan Bresenham manual."""
        top = self.height - (vp_y + vp_h)
        bot = self.height - 1 - vp_y
        left = vp_x
        right = vp_x + vp_w - 1
        self.draw_line_bresenham(left, top, 0, right, top, 0, rgb)
        self.draw_line_bresenham(right, top, 0, right, bot, 0, rgb)
        self.draw_line_bresenham(right, bot, 0, left, bot, 0, rgb)
        self.draw_line_bresenham(left, bot, 0, left, top, 0, rgb)

    def rasterize_triangle(
        self,
        p0, p1, p2,
        v0_clip, v1_clip, v2_clip,
        material,
        shading_mode,
        cam_pos,
        light_pos,
        light_intensity,
        flat_rgb=None,
        clip_rect=None,
        depth_only=False,
    ):
        """
        Rasterisasi segitiga manual dengan koordinat barycentric + manual Z-Buffer.
        p0, p1, p2 = (sx, sy, depth_z)
        """
        x0, y0, z0 = p0
        x1, y1, z1 = p1
        x2, y2, z2 = p2

        area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        if abs(area) < 1e-4:
            return
        inv_area = 1.0 / area

        min_cx, min_cy, max_cx, max_cy = clip_rect if clip_rect else (0, 0, self.width, self.height)
        min_x = max(min_cx, int(math.floor(min(x0, x1, x2))))
        max_x = min(max_cx - 1, int(math.ceil(max(x0, x1, x2))))
        min_y = max(min_cy, int(math.floor(min(y0, y1, y2))))
        max_y = min(max_cy - 1, int(math.ceil(max(y0, y1, y2))))

        if min_x > max_x or min_y > max_y:
            return

        w0_n, w1_n, w2_n = v0_clip.normal, v1_clip.normal, v2_clip.normal
        wp0, wp1, wp2 = v0_clip.world, v1_clip.world, v2_clip.world
        uv0, uv1, uv2 = v0_clip.uv, v1_clip.uv, v2_clip.uv
        use_tex = (material.texture_type != "none")
        strict = self.strict_edge_test

        for py in range(min_y, max_y + 1):
            cy = py + 0.5
            for px in range(min_x, max_x + 1):
                cx = px + 0.5
                w0 = ((x1 - cx) * (y2 - cy) - (y1 - cy) * (x2 - cx)) * inv_area
                w1 = ((x2 - cx) * (y0 - cy) - (y2 - cy) * (x0 - cx)) * inv_area
                w2 = 1.0 - w0 - w1

                inside = (
                    (w0 > 0.0 and w1 > 0.0 and w2 > 0.0)
                    if strict
                    else (w0 >= -1e-4 and w1 >= -1e-4 and w2 >= -1e-4)
                )

                if inside:
                    z = w0 * z0 + w1 * z1 + w2 * z2
                    if z < 0.0 or z > 1.0:
                        continue
                    if self.zbuffer.test_and_set(px, py, z):
                        if depth_only:
                            continue
                        if shading_mode == "Flat Shading" and not use_tex:
                            self.set_pixel(px, py, flat_rgb)
                        elif shading_mode == "Flat Shading" and use_tex:
                            u = w0 * uv0[0] + w1 * uv1[0] + w2 * uv2[0]
                            v = w0 * uv0[1] + w1 * uv1[1] + w2 * uv2[1]
                            wp = wp0 * w0 + wp1 * w1 + wp2 * w2
                            rgb = ShadingEngine.compute_phong(
                                wp, w0_n, cam_pos, light_pos, light_intensity, material, (u, v)
                            )
                            self.set_pixel(px, py, rgb)
                        else:
                            # Smooth Shading (Phong per-pixel normal interpolation)
                            interp_n = (w0_n * w0 + w1_n * w1 + w2_n * w2).normalized()
                            wp = wp0 * w0 + wp1 * w1 + wp2 * w2
                            u = w0 * uv0[0] + w1 * uv1[0] + w2 * uv2[0]
                            v = w0 * uv0[1] + w1 * uv1[1] + w2 * uv2[1]
                            rgb = ShadingEngine.compute_phong(
                                wp, interp_n, cam_pos, light_pos, light_intensity, material, (u, v)
                            )
                            self.set_pixel(px, py, rgb)