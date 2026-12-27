import time
import tkinter as tk
from tkinter import ttk, messagebox, colorchooser

from math3d.vector_matrix import Vec3
from math3d.transformation_engine import TransformHistory
from geometry.primitive_generator import PrimitiveGenerator
from core.viewport_manager import ViewportManager
from core.window_manager import WindowManager
from core.coordinate_system import CoordinatePipeline
from pipeline.projection_engine import ProjectionEngine
from pipeline.clipping_engine import ClippingEngine
from rendering.rasterization_engine import RasterizationEngine
from rendering.wireframe_renderer import WireframeRenderer
from rendering.hidden_line_renderer import HiddenLineRenderer
from rendering.hsr_renderer import HSRRenderer
from scene.scene_manager import SceneManager
from scene.object_selection import ObjectSelector
from buildings.nim_building_generator import NIMBuildingGenerator


class EditorUIController:
    """Antarmuka 3D Graphics Editor modern & interaktif terhubung penuh ke Manual 3D Engine."""

    def __init__(self, root):
        self.root = root
        self.root.title("Manual 3D Modeling & Graphics Editor — Grafika Komputer")
        self.root.geometry("1240x760")
        self.root.configure(bg="#0f172a")

        self.vp_w = 760
        self.vp_h = 580

        self.scene = SceneManager()
        self.vp_manager = ViewportManager(self.vp_w, self.vp_h)
        self.raster = RasterizationEngine(self.vp_w, self.vp_h)
        self.history = TransformHistory()

        self.render_mode = tk.StringVar(value="Flat Shading")
        self.active_tool = tk.StringVar(value="Select")
        self.show_grid = tk.BooleanVar(value=True)
        self.show_axes = tk.BooleanVar(value=True)
        self.multi_view_var = tk.BooleanVar(value=False)
        self.zbuffer_enabled_var = tk.BooleanVar(value=True)
        self.strict_edge_var = tk.BooleanVar(value=False)

        self._drag_last = None
        self._drag_button = None
        self._photo = None

        self._setup_styles()
        self._build_top_menu()
        self._build_layout()
        self._sync_ui_from_selection()
        self.render_scene()

    def _setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TFrame", background="#1e293b")
        style.configure("TLabel", background="#1e293b", foreground="#e2e8f0", font=("Segoe UI", 9))
        style.configure("Header.TLabel", background="#1e293b", foreground="#38bdf8", font=("Segoe UI", 10, "bold"))
        style.configure("TButton", background="#334155", foreground="#f8fafc", padding=4)
        style.map("TButton", background=[("active", "#475569")])
        style.configure("TNotebook", background="#0f172a", borderwidth=0)
        style.configure("TNotebook.Tab", background="#1e293b", foreground="#cbd5e1", padding=(8, 4))
        style.map("TNotebook.Tab", background=[("selected", "#0284c7")], foreground=[("selected", "#ffffff")])

    # ========================================================================
    # 8.2 TOP NAVIGATION
    # ========================================================================
    def _build_top_menu(self):
        menubar = tk.Menu(self.root)

        m_file = tk.Menu(menubar, tearoff=0)
        m_file.add_command(label="New Empty Scene", command=self._cmd_clear_scene)
        m_file.add_command(label="Reset Default Scene", command=self._cmd_default_scene)
        m_file.add_separator()
        m_file.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="File", menu=m_file)

        m_edit = tk.Menu(menubar, tearoff=0)
        m_edit.add_command(label="Undo Transform", command=self._cmd_undo)
        m_edit.add_command(label="Redo Transform", command=self._cmd_redo)
        m_edit.add_separator()
        m_edit.add_command(label="Delete Selected Object", command=self._cmd_delete_selected)
        menubar.add_cascade(label="Edit", menu=m_edit)

        m_view = tk.Menu(menubar, tearoff=0)
        m_view.add_checkbutton(label="Show 3D Grid", variable=self.show_grid, command=self.render_scene)
        m_view.add_checkbutton(label="Show X/Y/Z Axes", variable=self.show_axes, command=self.render_scene)
        m_view.add_checkbutton(label="Multiple Windowing (4-View)", variable=self.multi_view_var, command=self._cmd_toggle_multiview)
        menubar.add_cascade(label="View", menu=m_view)

        m_obj = tk.Menu(menubar, tearoff=0)
        for prim in ("Block", "Sphere", "Cylinder", "Cone", "Torus", "Wedge"):
            m_obj.add_command(label=f"Add {prim}", command=lambda p=prim: self._cmd_add_primitive(p))
        m_obj.add_separator()
        for gp in ("TRIANGLES", "TRIANGLE_STRIP", "TRIANGLE_FAN", "QUADS", "QUADS_STRIP"):
            m_obj.add_command(label=f"Add {gp}", command=lambda g=gp: self._cmd_add_graphics_primitive(g))
        m_obj.add_separator()
        m_obj.add_command(label="Add POINTS", command=lambda: self._cmd_add_primitive("POINTS"))
        m_obj.add_command(label="Add LINES", command=lambda: self._cmd_add_primitive("LINES"))
        menubar.add_cascade(label="Object", menu=m_obj)

        m_trans = tk.Menu(menubar, tearoff=0)
        m_trans.add_command(label="Reset Selected Transform", command=self._cmd_reset_transform)
        m_trans.add_command(label="Inspect 5-Stage Pipeline", command=self._cmd_show_pipeline_trace)
        menubar.add_cascade(label="Transform", menu=m_trans)

        m_cam = tk.Menu(menubar, tearoff=0)
        for preset in ("Perspective", "Front", "Back", "Left", "Right", "Top", "Bottom"):
            m_cam.add_command(label=f"{preset} View", command=lambda p=preset: self._cmd_camera_preset(p))
        m_cam.add_separator()
        m_cam.add_command(label="Perspective Projection", command=lambda: self._cmd_set_projection("Perspective"))
        m_cam.add_command(label="Orthographic Projection", command=lambda: self._cmd_set_projection("Orthographic"))
        menubar.add_cascade(label="Camera", menu=m_cam)

        m_render = tk.Menu(menubar, tearoff=0)
        for mode in ("Wireframe", "Hidden-Line", "Flat Shading", "Smooth Shading"):
            m_render.add_radiobutton(label=mode, variable=self.render_mode, value=mode, command=self.render_scene)
        menubar.add_cascade(label="Render", menu=m_render)

        m_bld = tk.Menu(menubar, tearoff=0)
        m_bld.add_command(label="NIM Building Gallery (All 5)", command=self._cmd_load_nim_gallery)
        m_bld.add_separator()
        for code in ("015", "002", "025", "035", "008"):
            m_bld.add_command(label=f"Open Building NIM {code}", command=lambda c=code: self._cmd_load_single_building(c))
        menubar.add_cascade(label="NIM Buildings", menu=m_bld)

        m_help = tk.Menu(menubar, tearoff=0)
        m_help.add_command(label="Controls & Spec Checklist", command=self._cmd_show_help)
        menubar.add_cascade(label="Help", menu=m_help)

        m_test = tk.Menu(menubar, tearoff=0)
        m_test.add_checkbutton(
            label="Z-Buffer Aktif (Uncheck = Nonaktif)",
            variable=self.zbuffer_enabled_var,
            command=self._cmd_toggle_test_flags,
        )
        m_test.add_checkbutton(
            label="Edge Test Ketat: w > 0.0 (Uncheck = w >= -1e-4)",
            variable=self.strict_edge_var,
            command=self._cmd_toggle_test_flags,
        )
        m_test.add_separator()
        m_test.add_command(label="Baris 1 & 2: Demo #10 ([b1, b2] Dibalik)", command=self._test_demo10_reversed)
        m_test.add_command(label="Baris 3: Dua Objek Bertumpuk", command=self._test_overlapping_objects)
        m_test.add_command(label="Baris 4: Dua Objek Berpotongan (Gambar 6)", command=self._test_intersecting_blocks)
        m_test.add_command(label="Baris 5: Sphere Zoom (Uji Pixel Cracks)", command=self._test_sphere_cracks)
        menubar.add_cascade(label="Pengujian Artikel", menu=m_test)

        self.root.config(menu=menubar)

    # ========================================================================
    # 8.1 MAIN LAYOUT
    # ========================================================================
    def _build_layout(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # LEFT TOOLBAR (8.3)
        left = ttk.Frame(main_frame, width=128)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=4, pady=4)

        ttk.Label(left, text="TOOLS", style="Header.TLabel").pack(pady=(4, 6))
        for tool in ("Select", "Move", "Rotate", "Scale", "Shear", "Reflection"):
            ttk.Radiobutton(left, text=tool, variable=self.active_tool, value=tool).pack(fill=tk.X, padx=4, pady=1)

        ttk.Separator(left, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=6)
        ttk.Label(left, text="PRIMITIVES", style="Header.TLabel").pack(pady=(2, 4))
        for prim in ("Block", "Sphere", "Cylinder", "Cone", "Torus", "Wedge", "POINTS", "LINES"):
            ttk.Button(left, text=f"+ {prim}", command=lambda p=prim: self._cmd_add_primitive(p)).pack(fill=tk.X, padx=4, pady=1)

        ttk.Separator(left, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=6)
        ttk.Label(left, text="SHADING", style="Header.TLabel").pack(pady=(2, 4))
        for mode in ("Wireframe", "Hidden-Line", "Flat Shading", "Smooth Shading"):
            ttk.Radiobutton(left, text=mode, variable=self.render_mode, value=mode, command=self.render_scene).pack(anchor=tk.W, padx=4)

        ttk.Separator(left, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=6)
        ttk.Button(left, text="4-View Toggle", command=self._cmd_toggle_multiview_btn).pack(fill=tk.X, padx=4, pady=2)
        ttk.Button(left, text="NIM Gallery", command=self._cmd_load_nim_gallery).pack(fill=tk.X, padx=4, pady=2)

        # CENTER 3D VIEWPORT (8.4)
        center = ttk.Frame(main_frame)
        center.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2, pady=4)

        # Quick Viewport Bar
        vp_bar = ttk.Frame(center)
        vp_bar.pack(fill=tk.X, pady=(0, 4))
        for p in ("Perspective", "Front", "Side", "Top"):
            preset_name = "Right" if p == "Side" else p
            ttk.Button(vp_bar, text=p, width=10, command=lambda pn=preset_name: self._cmd_camera_preset(pn)).pack(side=tk.LEFT, padx=2)
        ttk.Button(vp_bar, text="Persp", width=6, command=lambda: self._cmd_set_projection("Perspective")).pack(side=tk.LEFT, padx=2)
        ttk.Button(vp_bar, text="Ortho", width=6, command=lambda: self._cmd_set_projection("Orthographic")).pack(side=tk.LEFT, padx=2)
        ttk.Button(vp_bar, text="Zoom +", width=7, command=lambda: self._cmd_zoom(0.85)).pack(side=tk.RIGHT, padx=2)
        ttk.Button(vp_bar, text="Zoom -", width=7, command=lambda: self._cmd_zoom(1.18)).pack(side=tk.RIGHT, padx=2)

        self.canvas_label = tk.Label(center, bg="#0b1120", cursor="crosshair")
        self.canvas_label.pack(fill=tk.BOTH, expand=True)
        self.canvas_label.bind("<Button-1>", self._on_mouse_down)
        self.canvas_label.bind("<B1-Motion>", self._on_mouse_drag)
        self.canvas_label.bind("<Button-3>", self._on_right_down)
        self.canvas_label.bind("<B3-Motion>", self._on_right_drag)
        self.canvas_label.bind("<MouseWheel>", self._on_mouse_wheel)

        # RIGHT PROPERTIES PANEL (8.5)
        right = ttk.Frame(main_frame, width=320)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=4, pady=4)

        self.notebook = ttk.Notebook(right)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self._build_tab_transform()
        self._build_tab_geometry()
        self._build_tab_material()
        self._build_tab_camera()
        self._build_tab_lab()
        self._build_tab_buildings()

        # BOTTOM INFO PANEL (8.1)
        self.status_var = tk.StringVar(value="Ready — Manual Software 3D Renderer (Strict 2D Pixel-Only)")
        bottom = tk.Label(self.root, textvariable=self.status_var, bg="#020617", fg="#94a3b8", anchor=tk.W, padx=10, pady=4, font=("Consolas", 9))
        bottom.pack(side=tk.BOTTOM, fill=tk.X)

    # ------------------------------------------------------------------------
    # RIGHT PANEL TABS
    # ------------------------------------------------------------------------
    def _make_xyz_entries(self, parent, label_text, default_vals):
        row = ttk.Frame(parent)
        row.pack(fill=tk.X, pady=2)
        ttk.Label(row, text=label_text, width=9).pack(side=tk.LEFT)
        vars_xyz = []
        for axis, val in zip(("X", "Y", "Z"), default_vals):
            ttk.Label(row, text=axis).pack(side=tk.LEFT, padx=(3, 1))
            v = tk.StringVar(value=f"{val:.2f}")
            e = ttk.Entry(row, textvariable=v, width=6)
            e.pack(side=tk.LEFT, padx=1)
            vars_xyz.append(v)
        return vars_xyz

    def _build_tab_transform(self):
        tab = ttk.Frame(self.notebook, padding=6)
        self.notebook.add(tab, text="Transform")

        ttk.Label(tab, text="Affine Transformations (4x4 Matrix)", style="Header.TLabel").pack(anchor=tk.W, pady=(0, 6))
        self.pos_vars = self._make_xyz_entries(tab, "Translate:", (0.0, 0.0, 0.0))
        self.rot_vars = self._make_xyz_entries(tab, "Rotate°:", (0.0, 0.0, 0.0))
        self.scl_vars = self._make_xyz_entries(tab, "Scale:", (1.0, 1.0, 1.0))
        self.shr_vars = self._make_xyz_entries(tab, "Shear:", (0.0, 0.0, 0.0))

        ref_row = ttk.Frame(tab)
        ref_row.pack(fill=tk.X, pady=4)
        ttk.Label(ref_row, text="Reflection:", width=10).pack(side=tk.LEFT)
        self.ref_var = tk.StringVar(value="none")
        ttk.Combobox(ref_row, textvariable=self.ref_var, values=["none", "XY", "XZ", "YZ"], state="readonly", width=10).pack(side=tk.LEFT)

        btn_row1 = ttk.Frame(tab)
        btn_row1.pack(fill=tk.X, pady=6)
        ttk.Button(btn_row1, text="Apply Transform", command=self._cmd_apply_transform).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(btn_row1, text="Reset", command=self._cmd_reset_transform).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        btn_row2 = ttk.Frame(tab)
        btn_row2.pack(fill=tk.X, pady=2)
        ttk.Button(btn_row2, text="Undo", command=self._cmd_undo).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(btn_row2, text="Redo", command=self._cmd_redo).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        ttk.Label(tab, text="Composite Matrix (CTM):", style="Header.TLabel").pack(anchor=tk.W, pady=(10, 2))
        self.matrix_text = tk.Text(tab, height=6, width=34, bg="#0f172a", fg="#38bdf8", font=("Consolas", 8), relief=tk.FLAT)
        self.matrix_text.pack(fill=tk.X, pady=2)

        ttk.Button(tab, text="Trace 5-Stage Coordinate Pipeline", command=self._cmd_show_pipeline_trace).pack(fill=tk.X, pady=6)

    def _build_tab_geometry(self):
        tab = ttk.Frame(self.notebook, padding=6)
        self.notebook.add(tab, text="Geometry")

        ttk.Label(tab, text="Scene Objects", style="Header.TLabel").pack(anchor=tk.W)
        self.obj_listbox = tk.Listbox(tab, height=7, bg="#0f172a", fg="#f8fafc", selectbackground="#0284c7", relief=tk.FLAT)
        self.obj_listbox.pack(fill=tk.X, pady=4)
        self.obj_listbox.bind("<<ListboxSelect>>", self._on_listbox_select)

        self.geo_info_var = tk.StringVar(value="-")
        ttk.Label(tab, textvariable=self.geo_info_var, justify=tk.LEFT, wraplength=280).pack(anchor=tk.W, pady=4)

        ttk.Separator(tab, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=6)
        ttk.Label(tab, text="Graphics Primitives (2D Raster)", style="Header.TLabel").pack(anchor=tk.W, pady=(0, 4))
        for gp in ("TRIANGLES", "TRIANGLE_STRIP", "TRIANGLE_FAN", "QUADS", "QUADS_STRIP"):
            ttk.Button(tab, text=f"Spawn {gp}", command=lambda g=gp: self._cmd_add_graphics_primitive(g)).pack(fill=tk.X, pady=1)

        ttk.Button(tab, text="Delete Selected", command=self._cmd_delete_selected).pack(fill=tk.X, pady=(8, 2))

    def _build_tab_material(self):
        tab = ttk.Frame(self.notebook, padding=6)
        self.notebook.add(tab, text="Material")

        ttk.Label(tab, text="Surface Shading & Phong Shader", style="Header.TLabel").pack(anchor=tk.W, pady=(0, 6))
        ttk.Button(tab, text="Pick Base Color", command=self._cmd_pick_base_color).pack(fill=tk.X, pady=2)
        ttk.Button(tab, text="Pick Specular Color", command=self._cmd_pick_spec_color).pack(fill=tk.X, pady=2)

        row_sp = ttk.Frame(tab)
        row_sp.pack(fill=tk.X, pady=4)
        ttk.Label(row_sp, text="Specular Power:").pack(side=tk.LEFT)
        self.spec_power_var = tk.StringVar(value="32.0")
        ttk.Entry(row_sp, textvariable=self.spec_power_var, width=8).pack(side=tk.RIGHT)

        row_tx = ttk.Frame(tab)
        row_tx.pack(fill=tk.X, pady=4)
        ttk.Label(row_tx, text="Manual UV Texture:").pack(side=tk.LEFT)
        self.tex_var = tk.StringVar(value="none")
        ttk.Combobox(row_tx, textvariable=self.tex_var, values=["none", "checker", "brick", "glass"], state="readonly", width=10).pack(side=tk.RIGHT)

        ttk.Separator(tab, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=6)
        ttk.Label(tab, text="Light Source", style="Header.TLabel").pack(anchor=tk.W)
        self.light_vars = self._make_xyz_entries(tab, "Light Pos:", (6.0, 9.0, 8.0))
        row_li = ttk.Frame(tab)
        row_li.pack(fill=tk.X, pady=4)
        ttk.Label(row_li, text="Light Intensity:").pack(side=tk.LEFT)
        self.light_int_var = tk.StringVar(value="1.1")
        ttk.Entry(row_li, textvariable=self.light_int_var, width=8).pack(side=tk.RIGHT)

        ttk.Button(tab, text="Apply Material & Light", command=self._cmd_apply_material).pack(fill=tk.X, pady=8)

    def _build_tab_camera(self):
        tab = ttk.Frame(self.notebook, padding=6)
        self.notebook.add(tab, text="Camera")

        ttk.Label(tab, text="Viewing & Projection", style="Header.TLabel").pack(anchor=tk.W, pady=(0, 4))
        self.cam_pos_vars = self._make_xyz_entries(tab, "Vp (Pos):", (5.5, 4.0, 7.5))
        self.cam_tgt_vars = self._make_xyz_entries(tab, "Cp (Tgt):", (0.0, 0.5, 0.0))

        for lbl, attr, dval in (("FOV (°):", "fov_var", "50.0"), ("Near Plane:", "near_var", "0.2"), ("Far Plane:", "far_var", "100.0")):
            r = ttk.Frame(tab)
            r.pack(fill=tk.X, pady=2)
            ttk.Label(r, text=lbl).pack(side=tk.LEFT)
            v = tk.StringVar(value=dval)
            setattr(self, attr, v)
            ttk.Entry(r, textvariable=v, width=9).pack(side=tk.RIGHT)

        r_proj = ttk.Frame(tab)
        r_proj.pack(fill=tk.X, pady=4)
        ttk.Label(r_proj, text="Projection:").pack(side=tk.LEFT)
        self.proj_var = tk.StringVar(value="Perspective")
        ttk.Combobox(r_proj, textvariable=self.proj_var, values=["Perspective", "Orthographic"], state="readonly", width=12).pack(side=tk.RIGHT)

        ttk.Button(tab, text="Apply Camera Settings", command=self._cmd_apply_camera).pack(fill=tk.X, pady=6)

        ttk.Separator(tab, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=6)
        ttk.Label(tab, text="Viewport Boundaries (x, y, w, h)", style="Header.TLabel").pack(anchor=tk.W)
        r_vb = ttk.Frame(tab)
        r_vb.pack(fill=tk.X, pady=2)
        self.vp_x_var = tk.StringVar(value="0")
        self.vp_y_var = tk.StringVar(value="0")
        self.vp_w_var = tk.StringVar(value=str(self.vp_w))
        self.vp_h_var = tk.StringVar(value=str(self.vp_h))
        for txt, v in (("x", self.vp_x_var), ("y", self.vp_y_var), ("w", self.vp_w_var), ("h", self.vp_h_var)):
            ttk.Label(r_vb, text=txt).pack(side=tk.LEFT, padx=1)
            ttk.Entry(r_vb, textvariable=v, width=4).pack(side=tk.LEFT, padx=1)
        ttk.Button(tab, text="Apply Viewport Bounds", command=self._cmd_apply_vp_bounds).pack(fill=tk.X, pady=4)

    def _build_tab_lab(self):
        tab = ttk.Frame(self.notebook, padding=6)
        self.notebook.add(tab, text="Graphics Lab")

        ttk.Label(tab, text="Interactive Spec Demos", style="Header.TLabel").pack(anchor=tk.W, pady=(0, 4))
        demos = [
            ("1. Cube + Translation", self._lab_cube_translate),
            ("2. Sphere + Rotation", self._lab_sphere_rotate),
            ("3. Cylinder + Non-Uniform Scale", self._lab_cyl_scale),
            ("4. Cone + 3D Shear", self._lab_cone_shear),
            ("5. Torus + Reflection (YZ)", self._lab_torus_reflect),
            ("6. Perspective vs Orthographic", self._lab_toggle_proj),
            ("7. Wireframe vs Hidden-Line", self._lab_wire_vs_hidden),
            ("8. Flat vs Smooth Shading", self._lab_flat_vs_smooth),
            ("9. Test 3D Clipping (Near Plane)", self._lab_clipping_test),
            ("10. Test Depth Buffer (HSR)", self._lab_depth_test),
            ("11. Multiple Viewport (4-View)", self._lab_multi_view),
            ("12. Composite Matrix Demo", self._lab_composite_matrix),
        ]
        for label, fn in demos:
            ttk.Button(tab, text=label, command=fn).pack(fill=tk.X, pady=1)

    def _build_tab_buildings(self):
        tab = ttk.Frame(self.notebook, padding=6)
        self.notebook.add(tab, text="NIM Buildings")

        ttk.Label(tab, text="Model Bangunan 3D NIM", style="Header.TLabel").pack(anchor=tk.W, pady=(0, 6))
        ttk.Button(tab, text="★ NIM Building Gallery (All 5)", command=self._cmd_load_nim_gallery).pack(fill=tk.X, pady=4)
        ttk.Separator(tab, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=6)

        specs = [
            ("015", "NIM 015 — Modern Bertingkat"),
            ("002", "NIM 002 — Minimalis Geometris"),
            ("025", "NIM 025 — Futuristik"),
            ("035", "NIM 035 — Gedung Perkantoran"),
            ("008", "NIM 008 — Arsitektur Kreatif"),
        ]
        for code, title in specs:
            ttk.Button(tab, text=title, command=lambda c=code: self._cmd_load_single_building(c)).pack(fill=tk.X, pady=3)

        ttk.Label(
            tab,
            text="Setiap bangunan dibangun dari primitive 3D manual lengkap dengan angka NIM 3D ekstrusi di fasad depan.",
            wraplength=280,
            justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=8)

    # ========================================================================
    # RENDERING LOOP (100% MANUAL SOFTWARE ENGINE)
    # ========================================================================
    def render_scene(self):
        t0 = time.perf_counter()
        self.raster.clear()
        mode = self.render_mode.get()
        selected = self.scene.get_selected()

        for idx, vp in enumerate(self.vp_manager.viewports):
            view_mat = vp.camera.get_view_matrix()
            proj_mat = ProjectionEngine.get_matrix(vp.camera, vp.aspect)

            top_y = self.vp_h - (vp.y + vp.height)
            clip_rect = (vp.x, top_y, vp.x + vp.width, top_y + vp.height)

            # Grid & Sumbu 3D
            if self.show_grid.get():
                self._draw_3d_grid(view_mat, proj_mat, vp, clip_rect)
            if self.show_axes.get():
                self._draw_3d_axes(view_mat, proj_mat, vp, clip_rect)

            # Render semua objek sesuai mode
            if mode == "Wireframe":
                for obj in self.scene.objects:
                    if obj.visible:
                        WireframeRenderer.render_object(
                            obj, obj.get_model_matrix(), view_mat, proj_mat, vp,
                            self.raster, clip_rect, is_selected=(obj is selected),
                        )
            elif mode == "Hidden-Line":
                HiddenLineRenderer.render_objects(
                    self.scene.objects, selected, view_mat, proj_mat, vp, self.raster, clip_rect
                )
            else:
                for obj in self.scene.objects:
                    if obj.visible:
                        HSRRenderer.render_object(
                            obj, obj.get_model_matrix(), view_mat, proj_mat, vp, self.raster,
                            mode, self.scene.light_pos, self.scene.light_intensity,
                            clip_rect, is_selected=(obj is selected),
                        )

            # Border viewport
            border_rgb = (56, 189, 248) if idx == self.vp_manager.active_index else (71, 85, 105)
            self.raster.draw_viewport_border(vp.x, vp.y, vp.width, vp.height, border_rgb)

        # Kirim piksel mentah ke Library 2D (Pillow -> Tkinter)
        self._photo = WindowManager.framebuffer_to_photoimage(self.vp_w, self.vp_h, self.raster.framebuffer)
        self.canvas_label.configure(image=self._photo)

        dt_ms = (time.perf_counter() - t0) * 1000.0
        vp = self.vp_manager.get_active_viewport()
        sel_name = selected.name if selected else "None"
        zb_txt = "ON" if self.raster.zbuffer.enabled else "OFF"
        edge_txt = "w>0" if self.raster.strict_edge_test else "w>=-1e-4"
        self.status_var.set(
            f"Mode: {mode} | ZBuf: {zb_txt} | Edge: {edge_txt} | Proj: {vp.camera.projection} "
            f"| Active VP: {vp.name} ({vp.x},{vp.y},{vp.width}x{vp.height}) "
            f"| Selected: {sel_name} | Cam: {vp.camera.position} | Render: {dt_ms:.1f} ms"
        )
        print(f"[BENCHMARK] Mode={mode} | ZBuf={zb_txt} | Edge={edge_txt} | Render={dt_ms:.2f} ms")

    def _draw_3d_line(self, p0, p1, rgb, view_mat, proj_mat, vp, clip_rect):
        c0 = CoordinatePipeline.camera_to_clip(CoordinatePipeline.world_to_camera(p0, view_mat), proj_mat)
        c1 = CoordinatePipeline.camera_to_clip(CoordinatePipeline.world_to_camera(p1, view_mat), proj_mat)
        clipped = ClippingEngine.clip_line(c0, c1)
        if not clipped:
            return
        sx0, sy0, z0 = CoordinatePipeline.ndc_to_viewport(
            CoordinatePipeline.clip_to_ndc(clipped[0]),
            vp.x, vp.y, vp.width, vp.height, self.vp_h, vp.zoom_2d, vp.pan_x, vp.pan_y,
        )
        sx1, sy1, z1 = CoordinatePipeline.ndc_to_viewport(
            CoordinatePipeline.clip_to_ndc(clipped[1]),
            vp.x, vp.y, vp.width, vp.height, self.vp_h, vp.zoom_2d, vp.pan_x, vp.pan_y,
        )
        self.raster.draw_line_bresenham(sx0, sy0, z0, sx1, sy1, z1, rgb, use_depth=False, clip_rect=clip_rect)

    def _draw_3d_grid(self, view_mat, proj_mat, vp, clip_rect, size=8):
        col = (36, 46, 66)
        for i in range(-size, size + 1):
            self._draw_3d_line(Vec3(i, 0, -size), Vec3(i, 0, size), col, view_mat, proj_mat, vp, clip_rect)
            self._draw_3d_line(Vec3(-size, 0, i), Vec3(size, 0, i), col, view_mat, proj_mat, vp, clip_rect)

    def _draw_3d_axes(self, view_mat, proj_mat, vp, clip_rect, length=3.0):
        o = Vec3(0, 0, 0)
        self._draw_3d_line(o, Vec3(length, 0, 0), (239, 68, 68), view_mat, proj_mat, vp, clip_rect)  # X Merah
        self._draw_3d_line(o, Vec3(0, length, 0), (34, 197, 94), view_mat, proj_mat, vp, clip_rect)  # Y Hijau
        self._draw_3d_line(o, Vec3(0, 0, length), (59, 130, 246), view_mat, proj_mat, vp, clip_rect)  # Z Biru

    # ========================================================================
    # MOUSE INTERACTION (ORBIT, PAN, ZOOM, SELECT)
    # ========================================================================
    def _on_mouse_down(self, event):
        vp = self.vp_manager.pick_viewport_at(event.x, event.y)
        self._drag_last = (event.x, event.y)
        self._drag_button = 1
        if self.active_tool.get() == "Select":
            view_mat = vp.camera.get_view_matrix()
            proj_mat = ProjectionEngine.get_matrix(vp.camera, vp.aspect)
            picked = ObjectSelector.pick_object(self.scene.objects, event.x, event.y, view_mat, proj_mat, vp, self.vp_h)
            if picked is not None:
                self.scene.selected_index = picked
                self._sync_ui_from_selection()
                self.render_scene()

    def _on_mouse_drag(self, event):
        if not self._drag_last:
            return
        dx = event.x - self._drag_last[0]
        dy = event.y - self._drag_last[1]
        self._drag_last = (event.x, event.y)
        vp = self.vp_manager.get_active_viewport()
        vp.camera.orbit(-dx * 0.55, dy * 0.55)
        self._sync_camera_ui()
        self.render_scene()

    def _on_right_down(self, event):
        self.vp_manager.pick_viewport_at(event.x, event.y)
        self._drag_last = (event.x, event.y)
        self._drag_button = 3

    def _on_right_drag(self, event):
        if not self._drag_last:
            return
        dx = event.x - self._drag_last[0]
        dy = event.y - self._drag_last[1]
        self._drag_last = (event.x, event.y)
        vp = self.vp_manager.get_active_viewport()
        vp.camera.pan(dx * 0.025, dy * 0.025)
        self._sync_camera_ui()
        self.render_scene()

    def _on_mouse_wheel(self, event):
        factor = 0.88 if event.delta > 0 else 1.14
        self._cmd_zoom(factor)

    # ========================================================================
    # SYNC UI & COMMANDS
    # ========================================================================
    def _sync_ui_from_selection(self):
        self.obj_listbox.delete(0, tk.END)
        for obj in self.scene.objects:
            self.obj_listbox.insert(tk.END, f"{obj.name} [{obj.primitive_type}]")
        if 0 <= self.scene.selected_index < len(self.scene.objects):
            self.obj_listbox.selection_set(self.scene.selected_index)

        obj = self.scene.get_selected()
        if obj:
            for v, val in zip(self.pos_vars, obj.position):
                v.set(f"{val:.2f}")
            for v, val in zip(self.rot_vars, obj.rotation):
                v.set(f"{val:.2f}")
            for v, val in zip(self.scl_vars, obj.scale):
                v.set(f"{val:.2f}")
            for v, val in zip(self.shr_vars, obj.shear):
                v.set(f"{val:.2f}")
            self.ref_var.set(obj.reflect_plane)
            self.spec_power_var.set(f"{obj.material.specular_power:.1f}")
            self.tex_var.set(obj.material.texture_type)

            self.matrix_text.delete("1.0", tk.END)
            self.matrix_text.insert("1.0", obj.get_model_matrix().format_str())

            brep_txt = obj.brep.summary() if obj.brep else "B-rep: N/A (Point/Line)"
            self.geo_info_var.set(
                f"Name: {obj.name}\nType: {obj.primitive_type}\n"
                f"Vertices: {len(obj.vertices)} | Edges: {len(obj.get_edges())} | Faces: {len(obj.triangles)}\n{brep_txt}"
            )
        self._sync_camera_ui()

    def _sync_camera_ui(self):
        cam = self.vp_manager.get_active_viewport().camera
        for v, val in zip(self.cam_pos_vars, cam.position.to_tuple()):
            v.set(f"{val:.2f}")
        for v, val in zip(self.cam_tgt_vars, cam.target.to_tuple()):
            v.set(f"{val:.2f}")
        self.fov_var.set(f"{cam.fov:.1f}")
        self.near_var.set(f"{cam.near:.2f}")
        self.far_var.set(f"{cam.far:.1f}")
        self.proj_var.set(cam.projection)

    def _on_listbox_select(self, _event):
        sel = self.obj_listbox.curselection()
        if sel:
            self.scene.selected_index = sel[0]
            self._sync_ui_from_selection()
            self.render_scene()

    def _cmd_add_primitive(self, prim):
        n = len(self.scene.objects) + 1
        creators = {
            "Block": lambda: PrimitiveGenerator.create_block(name=f"Block_{n}"),
            "Sphere": lambda: PrimitiveGenerator.create_sphere(name=f"Sphere_{n}"),
            "Cylinder": lambda: PrimitiveGenerator.create_cylinder(name=f"Cylinder_{n}"),
            "Cone": lambda: PrimitiveGenerator.create_cone(name=f"Cone_{n}"),
            "Torus": lambda: PrimitiveGenerator.create_torus(name=f"Torus_{n}"),
            "Wedge": lambda: PrimitiveGenerator.create_wedge(name=f"Wedge_{n}"),
            "POINTS": lambda: PrimitiveGenerator.create_points_cloud(name=f"Points_{n}"),
            "LINES": lambda: PrimitiveGenerator.create_lines_object(name=f"Lines_{n}"),
        }
        obj = creators[prim]()
        obj.position = [0.0, 1.0, 0.0]
        self.scene.add_object(obj)
        self._sync_ui_from_selection()
        self.render_scene()

    def _cmd_add_graphics_primitive(self, mode):
        obj = PrimitiveGenerator.create_demo_graphics_primitive(mode)
        obj.position = [0.0, 1.0, 0.0]
        self.scene.add_object(obj)
        self._sync_ui_from_selection()
        self.render_scene()

    def _cmd_apply_transform(self):
        obj = self.scene.get_selected()
        if not obj:
            return
        try:
            self.history.push(obj.get_transform_state())
            obj.position = [float(v.get()) for v in self.pos_vars]
            obj.rotation = [float(v.get()) for v in self.rot_vars]
            obj.scale = [float(v.get()) for v in self.scl_vars]
            obj.shear = [float(v.get()) for v in self.shr_vars]
            obj.reflect_plane = self.ref_var.get()
            self._sync_ui_from_selection()
            self.render_scene()
        except ValueError:
            messagebox.showerror("Input Error", "Pastikan semua nilai transformasi berupa angka valid.")

    def _cmd_reset_transform(self):
        obj = self.scene.get_selected()
        if obj:
            self.history.push(obj.get_transform_state())
            obj.reset_transform()
            self._sync_ui_from_selection()
            self.render_scene()

    def _cmd_undo(self):
        obj = self.scene.get_selected()
        if obj:
            prev = self.history.undo(obj.get_transform_state())
            if prev:
                obj.set_transform_state(prev)
                self._sync_ui_from_selection()
                self.render_scene()

    def _cmd_redo(self):
        obj = self.scene.get_selected()
        if obj:
            nxt = self.history.redo(obj.get_transform_state())
            if nxt:
                obj.set_transform_state(nxt)
                self._sync_ui_from_selection()
                self.render_scene()

    def _cmd_delete_selected(self):
        self.scene.remove_selected()
        self._sync_ui_from_selection()
        self.render_scene()

    def _cmd_clear_scene(self):
        self.scene.clear()
        self._sync_ui_from_selection()
        self.render_scene()

    def _cmd_default_scene(self):
        self.scene.load_default_scene()
        self.vp_manager.persp_cam.position = Vec3(5.5, 4.0, 7.5)
        self.vp_manager.persp_cam.target = Vec3(0, 0.5, 0)
        self._sync_ui_from_selection()
        self.render_scene()

    def _cmd_pick_base_color(self):
        obj = self.scene.get_selected()
        if obj:
            rgb, _ = colorchooser.askcolor(title="Base Color")
            if rgb:
                c = tuple(int(v) for v in rgb)
                obj.material.base_color = c
                obj.material.diffuse_color = c
                self.render_scene()

    def _cmd_pick_spec_color(self):
        obj = self.scene.get_selected()
        if obj:
            rgb, _ = colorchooser.askcolor(title="Specular Color")
            if rgb:
                obj.material.specular_color = tuple(int(v) for v in rgb)
                self.render_scene()

    def _cmd_apply_material(self):
        obj = self.scene.get_selected()
        try:
            if obj:
                obj.material.specular_power = max(1.0, float(self.spec_power_var.get()))
                obj.material.texture_type = self.tex_var.get()
            self.scene.light_pos = Vec3(*(float(v.get()) for v in self.light_vars))
            self.scene.light_intensity = max(0.1, float(self.light_int_var.get()))
            self.render_scene()
        except ValueError:
            messagebox.showerror("Input Error", "Nilai material/cahaya harus berupa angka.")

    def _cmd_apply_camera(self):
        cam = self.vp_manager.get_active_viewport().camera
        try:
            cam.position = Vec3(*(float(v.get()) for v in self.cam_pos_vars))
            cam.target = Vec3(*(float(v.get()) for v in self.cam_tgt_vars))
            cam.fov = max(10.0, min(140.0, float(self.fov_var.get())))
            cam.near = max(0.05, float(self.near_var.get()))
            cam.far = max(cam.near + 1.0, float(self.far_var.get()))
            cam.projection = self.proj_var.get()
            self.render_scene()
        except ValueError:
            messagebox.showerror("Input Error", "Parameter kamera harus berupa angka.")

    def _cmd_apply_vp_bounds(self):
        try:
            bx = max(0, min(self.vp_w - 50, int(self.vp_x_var.get())))
            by = max(0, min(self.vp_h - 50, int(self.vp_y_var.get())))
            bw = max(50, min(self.vp_w - bx, int(self.vp_w_var.get())))
            bh = max(50, min(self.vp_h - by, int(self.vp_h_var.get())))
            self.multi_view_var.set(False)
            self.vp_manager.multi_mode = False
            self.vp_manager.rebuild_layout(custom_bounds=(bx, by, bw, bh))
            self.render_scene()
        except ValueError:
            messagebox.showerror("Input Error", "Koordinat viewport harus bilangan bulat.")

    def _cmd_camera_preset(self, preset):
        vp = self.vp_manager.get_active_viewport()
        vp.camera.set_preset(preset)
        self._sync_camera_ui()
        self.render_scene()

    def _cmd_set_projection(self, proj):
        vp = self.vp_manager.get_active_viewport()
        vp.camera.projection = proj
        self._sync_camera_ui()
        self.render_scene()

    def _cmd_zoom(self, factor):
        self.vp_manager.get_active_viewport().camera.zoom(factor)
        self._sync_camera_ui()
        self.render_scene()

    def _cmd_toggle_multiview(self):
        self.vp_manager.set_multi_window(self.multi_view_var.get())
        self.render_scene()

    def _cmd_toggle_multiview_btn(self):
        self.multi_view_var.set(not self.multi_view_var.get())
        self._cmd_toggle_multiview()

    def _cmd_show_pipeline_trace(self):
        obj = self.scene.get_selected()
        if not obj or not obj.vertices:
            return
        vp = self.vp_manager.get_active_viewport()
        trace = CoordinatePipeline.trace_vertex(
            obj.vertices[0],
            obj.get_model_matrix(),
            vp.camera.get_view_matrix(),
            ProjectionEngine.get_matrix(vp.camera, vp.aspect),
            vp,
            self.vp_h,
        )
        msg = f"Pelacakan Vertex[0] pada objek '{obj.name}':\n\n"
        for stage, val in trace.items():
            msg += f"• {stage}:\n  {val}\n"
        messagebox.showinfo("5-Stage Coordinate Transformation Pipeline", msg)

    # ========================================================================
    # NIM BUILDING GALLERY & INDIVIDUAL BUILDINGS
    # ========================================================================
    def _cmd_load_nim_gallery(self):
        self.scene.objects = NIMBuildingGenerator.create_gallery()
        self.scene.selected_index = 2
        self.vp_manager.persp_cam.position = Vec3(0.0, 5.2, 14.5)
        self.vp_manager.persp_cam.target = Vec3(0.0, 1.5, 0.0)
        self.vp_manager.persp_cam.projection = "Perspective"
        self.render_mode.set("Flat Shading")
        self._sync_ui_from_selection()
        self.render_scene()

    def _cmd_load_single_building(self, code):
        builders = {
            "015": NIMBuildingGenerator.build_015,
            "002": NIMBuildingGenerator.build_002,
            "025": NIMBuildingGenerator.build_025,
            "035": NIMBuildingGenerator.build_035,
            "008": NIMBuildingGenerator.build_008,
        }
        self.scene.objects = [builders[code]()]
        self.scene.selected_index = 0
        self.vp_manager.persp_cam.position = Vec3(3.2, 2.8, 5.8)
        self.vp_manager.persp_cam.target = Vec3(0.0, 1.4, 0.0)
        self.vp_manager.persp_cam.projection = "Perspective"
        self._sync_ui_from_selection()
        self.render_scene()

    # ========================================================================
    # 9. GRAPHICS LAB INTERACTIVE DEMOS
    # ========================================================================
    def _lab_cube_translate(self):
        self.scene.objects = [PrimitiveGenerator.create_block(name="Lab_Cube")]
        self.scene.objects[0].position = [1.8, 1.0, -0.5]
        self.scene.selected_index = 0
        self._sync_ui_from_selection()
        self.render_scene()

    def _lab_sphere_rotate(self):
        s = PrimitiveGenerator.create_sphere(name="Lab_Sphere")
        s.rotation = [25.0, 45.0, 15.0]
        s.material.texture_type = "checker"
        self.scene.objects = [s]
        self.scene.selected_index = 0
        self.render_mode.set("Smooth Shading")
        self._sync_ui_from_selection()
        self.render_scene()

    def _lab_cyl_scale(self):
        c = PrimitiveGenerator.create_cylinder(name="Lab_Cylinder")
        c.scale = [1.6, 0.7, 0.9]
        c.position = [0.0, 0.9, 0.0]
        self.scene.objects = [c]
        self.scene.selected_index = 0
        self._sync_ui_from_selection()
        self.render_scene()

    def _lab_cone_shear(self):
        c = PrimitiveGenerator.create_cone(name="Lab_Cone")
        c.shear = [0.65, 0.0, 0.25]
        c.position = [0.0, 1.0, 0.0]
        self.scene.objects = [c]
        self.scene.selected_index = 0
        self._sync_ui_from_selection()
        self.render_scene()

    def _lab_torus_reflect(self):
        t1 = PrimitiveGenerator.create_torus(name="Torus_Original", color=(96, 165, 250))
        t1.position = [-1.5, 1.0, 0.0]
        t1.rotation = [40.0, 20.0, 0.0]
        t2 = PrimitiveGenerator.create_torus(name="Torus_Reflected_YZ", color=(248, 113, 113))
        t2.position = [1.5, 1.0, 0.0]
        t2.rotation = [40.0, 20.0, 0.0]
        t2.reflect_plane = "YZ"
        self.scene.objects = [t1, t2]
        self.scene.selected_index = 1
        self._sync_ui_from_selection()
        self.render_scene()

    def _lab_toggle_proj(self):
        vp = self.vp_manager.get_active_viewport()
        vp.camera.projection = "Orthographic" if vp.camera.projection == "Perspective" else "Perspective"
        self._sync_camera_ui()
        self.render_scene()

    def _lab_wire_vs_hidden(self):
        self.render_mode.set("Hidden-Line" if self.render_mode.get() == "Wireframe" else "Wireframe")
        self.render_scene()

    def _lab_flat_vs_smooth(self):
        if not self.scene.objects:
            self.scene.objects = [PrimitiveGenerator.create_sphere(name="Shading_Sphere")]
            self.scene.selected_index = 0
        self.render_mode.set("Smooth Shading" if self.render_mode.get() != "Smooth Shading" else "Flat Shading")
        self._sync_ui_from_selection()
        self.render_scene()

    def _lab_clipping_test(self):
        b = PrimitiveGenerator.create_block(2.2, 2.2, 2.2, name="Clipped_Block")
        b.position = [0.0, 0.5, 0.0]
        self.scene.objects = [b]
        self.scene.selected_index = 0
        cam = self.vp_manager.get_active_viewport().camera
        cam.position = Vec3(0.0, 0.5, 2.1)
        cam.target = Vec3(0.0, 0.5, 0.0)
        cam.near = 1.6  # Memotong bagian depan blok secara nyata di Near Plane!
        self._sync_ui_from_selection()
        self.render_scene()

    def _lab_depth_test(self):
        b1 = PrimitiveGenerator.create_block(2.0, 2.0, 0.4, name="Front_Blue", color=(59, 130, 246))
        b1.position = [-0.4, 1.0, 0.8]
        b2 = PrimitiveGenerator.create_block(2.0, 2.0, 0.4, name="Back_Red", color=(239, 68, 68))
        b2.position = [0.4, 1.0, -0.8]
        self.scene.objects = [b2, b1]  # Sengaja urutkan belakang dulu lalu depan untuk bukti Z-Buffer
        self.scene.selected_index = 0
        self.render_mode.set("Flat Shading")
        self._sync_ui_from_selection()
        self.render_scene()

    def _lab_multi_view(self):
        self.multi_view_var.set(True)
        self._cmd_toggle_multiview()

    def _lab_composite_matrix(self):
        w = PrimitiveGenerator.create_wedge(name="Composite_Wedge")
        w.position = [0.6, 1.2, 0.3]
        w.rotation = [20.0, 35.0, 10.0]
        w.scale = [1.3, 1.1, 0.9]
        w.shear = [0.3, 0.0, 0.0]
        self.scene.objects = [w]
        self.scene.selected_index = 0
        self._sync_ui_from_selection()
        self.render_scene()

    def _cmd_toggle_test_flags(self):
        self.raster.zbuffer.enabled = self.zbuffer_enabled_var.get()
        self.raster.strict_edge_test = self.strict_edge_var.get()
        self.render_scene()

    def _reset_test_camera(self, pos, target):
        cam = self.vp_manager.get_active_viewport().camera
        cam.position = Vec3(*pos)
        cam.target = Vec3(*target)
        cam.near = 0.2
        cam.projection = "Perspective"

    def _test_demo10_reversed(self):
        b1 = PrimitiveGenerator.create_block(2.0, 2.0, 0.4, name="Front_Blue", color=(59, 130, 246))
        b1.position = [-0.4, 1.0, 0.8]
        b2 = PrimitiveGenerator.create_block(2.0, 2.0, 0.4, name="Back_Red", color=(239, 68, 68))
        b2.position = [0.4, 1.0, -0.8]
        self.scene.objects = [b1, b2]  # Urutan dibalik: depan digambar dulu
        self.scene.selected_index = 0
        self.render_mode.set("Flat Shading")
        self._reset_test_camera((4.5, 3.5, 6.5), (0.0, 1.0, 0.0))
        self._sync_ui_from_selection()
        self.render_scene()

    def _test_overlapping_objects(self):
        b1 = PrimitiveGenerator.create_block(1.8, 1.8, 0.5, name="Front_Block", color=(59, 130, 246))
        b1.position = [-0.3, 1.0, 1.2]
        s2 = PrimitiveGenerator.create_sphere(name="Back_Sphere", color=(239, 68, 68))
        s2.position = [0.3, 1.0, -0.8]
        self.scene.objects = [b1, s2]
        self.scene.selected_index = 0
        self.render_mode.set("Flat Shading")
        self._reset_test_camera((4.0, 3.0, 6.2), (0.0, 1.0, 0.0))
        self._sync_ui_from_selection()
        self.render_scene()

    def _test_intersecting_blocks(self):
        b1 = PrimitiveGenerator.create_block(2.6, 1.8, 0.45, name="Block_Blue", color=(59, 130, 246))
        b1.position = [0.0, 1.0, 0.0]
        b1.rotation = [0.0, 0.0, 0.0]
        b2 = PrimitiveGenerator.create_block(2.6, 1.8, 0.45, name="Block_Red", color=(239, 68, 68))
        b2.position = [0.0, 1.0, 0.0]
        b2.rotation = [0.0, 55.0, 25.0]
        self.scene.objects = [b1, b2]
        self.scene.selected_index = 0
        self.render_mode.set("Flat Shading")
        self._reset_test_camera((4.2, 3.2, 5.8), (0.0, 1.0, 0.0))
        self._sync_ui_from_selection()
        self.render_scene()

    def _test_sphere_cracks(self):
        s = PrimitiveGenerator.create_sphere(name="Test_Sphere", color=(59, 130, 246))
        s.position = [0.0, 0.0, 0.0]
        self.scene.objects = [s]
        self.scene.selected_index = 0
        self.render_mode.set("Flat Shading")
        self._reset_test_camera((0.0, 0.6, 2.5), (0.0, 0.0, 0.0))
        self._sync_ui_from_selection()
        self.render_scene()

    def _cmd_show_help(self):
        messagebox.showinfo(
            "Controls & Audit",
            "Mouse Controls:\n"
            "• Left Drag: Orbit Camera\n"
            "• Left Click (Select tool): Pick Object\n"
            "• Right Drag: Pan Camera\n"
            "• Scroll Wheel: Zoom In/Out\n\n"
            "Audit Library:\n"
            "• 100% Manual Software 3D Pipeline (Mat4, B-rep, Clipping, Z-Buffer, Phong Shading).\n"
            "• Hanya menggunakan Tkinter + PIL.Image.frombytes untuk menampilkan piksel RGB.",
        )
