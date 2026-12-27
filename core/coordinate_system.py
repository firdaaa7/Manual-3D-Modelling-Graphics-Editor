from math3d.vector_matrix import Vec3, Vec4


class CoordinatePipeline:
    """
    Implementasi eksplisit 5 tahapan ruang koordinat:
    1. Object Space
    2. World Space
    3. Camera / Eye Space
    4. Canonical View Volume (Clip -> NDC [-1, 1])
    5. Screen / Image Space (Viewport pixel x, y & Depth z in [0, 1])
    """

    @staticmethod
    def object_to_world(v_obj, model_mat):
        return model_mat.mul_vec3_point(v_obj)

    @staticmethod
    def world_to_camera(v_world, view_mat):
        return view_mat.mul_vec3_point(v_world)

    @staticmethod
    def camera_to_clip(v_cam, proj_mat):
        return proj_mat.mul_vec4(Vec4(v_cam.x, v_cam.y, v_cam.z, 1.0))

    @staticmethod
    def clip_to_ndc(v_clip):
        return v_clip.perspective_divide()

    @staticmethod
    def ndc_to_viewport(v_ndc, vp_x, vp_y, vp_w, vp_h, win_h, zoom_2d=1.0, pan_x=0.0, pan_y=0.0):
        """
        Window-to-Viewport Mapping manual:
        Scaling & Shifting dari NDC [-1, 1] ke koordinat piksel viewport (x, y)
        dengan origin viewport (vp_x, vp_y) di sudut kiri bawah layar, serta Z -> [0, 1].
        """
        nx = v_ndc.x * zoom_2d + pan_x
        ny = v_ndc.y * zoom_2d + pan_y
        sx = vp_x + (nx + 1.0) * 0.5 * (vp_w - 1)
        # Konversi dari sudut kiri-bawah (vp_y) ke buffer layar (y=0 di atas)
        sy_bottom_up = vp_y + (ny + 1.0) * 0.5 * (vp_h - 1)
        sy = (win_h - 1) - sy_bottom_up
        depth_z = (v_ndc.z + 1.0) * 0.5  # Pemetaan Z ke rentang [0.0, 1.0]
        return sx, sy, depth_z

    @staticmethod
    def trace_vertex(v_obj, model_mat, view_mat, proj_mat, vp, win_h):
        """Melacak satu vertex melalui seluruh 5 ruang koordinat untuk edukasi/presentasi."""
        v_world = CoordinatePipeline.object_to_world(v_obj, model_mat)
        v_cam = CoordinatePipeline.world_to_camera(v_world, view_mat)
        v_clip = CoordinatePipeline.camera_to_clip(v_cam, proj_mat)
        v_ndc = CoordinatePipeline.clip_to_ndc(v_clip)
        sx, sy, dz = CoordinatePipeline.ndc_to_viewport(
            v_ndc, vp.x, vp.y, vp.width, vp.height, win_h, vp.zoom_2d, vp.pan_x, vp.pan_y
        )
        return {
            "Object Space": v_obj,
            "World Space": v_world,
            "Camera/Eye Space": v_cam,
            "Clip Space (Vec4)": v_clip,
            "Canonical (NDC)": v_ndc,
            "Screen/Viewport": f"({sx:.1f}, {sy:.1f}) | Depth Z={dz:.4f}",
        }
