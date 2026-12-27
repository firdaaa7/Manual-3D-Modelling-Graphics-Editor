from core.coordinate_system import CoordinatePipeline


class ObjectSelector:
    """Seleksi objek 3D interaktif melalui klik layar (Screen-space Bounding Box Picking)."""

    @staticmethod
    def pick_object(objects, sx, sy, view_mat, proj_mat, vp, win_h):
        best_idx = None
        best_depth = 1e9

        for idx, obj in enumerate(objects):
            if not obj.visible or not obj.vertices:
                continue
            model_mat = obj.get_model_matrix()
            xs, ys, zs = [], [], []
            for v in obj.vertices:
                w = CoordinatePipeline.object_to_world(v, model_mat)
                c = CoordinatePipeline.world_to_camera(w, view_mat)
                cl = CoordinatePipeline.camera_to_clip(c, proj_mat)
                if cl.w <= 1e-5:
                    continue
                ndc = CoordinatePipeline.clip_to_ndc(cl)
                px, py, pz = CoordinatePipeline.ndc_to_viewport(
                    ndc, vp.x, vp.y, vp.width, vp.height, win_h, vp.zoom_2d, vp.pan_x, vp.pan_y
                )
                xs.append(px)
                ys.append(py)
                zs.append(pz)

            if not xs:
                continue
            if (min(xs) - 8 <= sx <= max(xs) + 8) and (min(ys) - 8 <= sy <= max(ys) + 8):
                avg_z = sum(zs) / len(zs)
                if avg_z < best_depth:
                    best_depth = avg_z
                    best_idx = idx

        return best_idx
