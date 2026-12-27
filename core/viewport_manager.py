from pipeline.camera_system import Camera


class Viewport:
    """
    Viewport Boundaries:
    Ditentukan oleh sudut kiri bawah (x, y), width, height, serta kamera dan window-to-viewport mapping.
    """

    def __init__(self, name, x, y, width, height, camera=None):
        self.name = name
        self.x = int(x)
        self.y = int(y)
        self.width = max(10, int(width))
        self.height = max(10, int(height))
        self.camera = camera if camera else Camera()
        self.zoom_2d = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0

    @property
    def aspect(self):
        return self.width / max(1.0, float(self.height))

    def contains_screen_point(self, sx, sy, win_h):
        sy_bu = (win_h - 1) - sy
        return (self.x <= sx < self.x + self.width) and (self.y <= sy_bu < self.y + self.height)


class ViewportManager:
    """Mengelola Single Viewport dan Multiple Windowing (4-View: Perspective, Front, Side, Top)."""

    def __init__(self, total_w=760, total_h=540):
        self.total_w = total_w
        self.total_h = total_h
        self.multi_mode = False
        self.active_index = 0

        self.persp_cam = Camera(position=(5.5, 4.0, 7.5), target=(0, 0.5, 0), projection="Perspective")
        self.front_cam = Camera(position=(0.0, 1.0, 10.0), target=(0, 1.0, 0), projection="Orthographic", ortho_size=4.5)
        self.side_cam = Camera(position=(10.0, 1.0, 0.0), target=(0, 1.0, 0), projection="Orthographic", ortho_size=4.5)
        self.top_cam = Camera(position=(0.0, 10.0, 0.01), target=(0, 0.0, 0), up=(0, 0, -1), projection="Orthographic", ortho_size=4.5)

        self.viewports = []
        self.rebuild_layout()

    def rebuild_layout(self, custom_bounds=None):
        w, h = self.total_w, self.total_h
        if not self.multi_mode:
            if custom_bounds:
                bx, by, bw, bh = custom_bounds
            else:
                bx, by, bw, bh = 0, 0, w, h
            self.viewports = [Viewport("Perspective", bx, by, bw, bh, self.persp_cam)]
            self.active_index = 0
        else:
            hw, hh = w // 2, h // 2
            self.viewports = [
                Viewport("Perspective", 0, hh, hw, h - hh, self.persp_cam),      # Kiri Atas
                Viewport("Front View", hw, hh, w - hw, h - hh, self.front_cam),  # Kanan Atas
                Viewport("Side View", 0, 0, hw, hh, self.side_cam),              # Kiri Bawah
                Viewport("Top View", hw, 0, w - hw, hh, self.top_cam),           # Kanan Bawah
            ]

    def set_multi_window(self, enabled):
        self.multi_mode = bool(enabled)
        self.rebuild_layout()

    def get_active_viewport(self):
        if 0 <= self.active_index < len(self.viewports):
            return self.viewports[self.active_index]
        return self.viewports[0]

    def pick_viewport_at(self, sx, sy):
        for i, vp in enumerate(self.viewports):
            if vp.contains_screen_point(sx, sy, self.total_h):
                self.active_index = i
                return vp
        return self.viewports[0]
