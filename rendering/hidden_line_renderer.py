from core.coordinate_system import CoordinatePipeline
from pipeline.clipping_engine import ClippingEngine, ClipVertex
from rendering.normal_calculator import NormalCalculator


class HiddenLineRenderer:
    """
    Hidden-Line Drawing manual:
    1. Pass 1: Isi Depth Buffer menggunakan segitiga solid (depth_only=True).
    2. Pass 2: Gambar edge menggunakan Bresenham dengan depth-test terhadap Z-Buffer.
    Edge yang terhalang permukaan di depannya tidak ditampilkan.
    """

    @staticmethod
    def render_objects(objects, selected_obj, view_mat, proj_mat, vp, raster, clip_rect):
        # Pass 1: Depth Pre-Pass untuk semua permukaan solid
        cached = []
        for obj in objects:
            if not obj.visible:
                continue
            model_mat = obj.get_model_matrix()
            world_verts = [CoordinatePipeline.object_to_world(v, model_mat) for v in obj.vertices]
            cam_verts = [CoordinatePipeline.world_to_camera(v, view_mat) for v in world_verts]
            clip_verts = [CoordinatePipeline.camera_to_clip(v, proj_mat) for v in cam_verts]
            cached.append((obj, world_verts, clip_verts))

            for a, b, c in obj.triangles:
                fn = NormalCalculator.face_normal(world_verts[a], world_verts[b], world_verts[c])
                cv0 = ClipVertex(clip_verts[a], world_verts[a], fn, obj.uvs[a])
                cv1 = ClipVertex(clip_verts[b], world_verts[b], fn, obj.uvs[b])
                cv2 = ClipVertex(clip_verts[c], world_verts[c], fn, obj.uvs[c])
                for ta, tb, tc in ClippingEngine.clip_triangle(cv0, cv1, cv2):
                    p0 = CoordinatePipeline.ndc_to_viewport(
                        CoordinatePipeline.clip_to_ndc(ta.clip),
                        vp.x, vp.y, vp.width, vp.height, raster.height, vp.zoom_2d, vp.pan_x, vp.pan_y,
                    )
                    p1 = CoordinatePipeline.ndc_to_viewport(
                        CoordinatePipeline.clip_to_ndc(tb.clip),
                        vp.x, vp.y, vp.width, vp.height, raster.height, vp.zoom_2d, vp.pan_x, vp.pan_y,
                    )
                    p2 = CoordinatePipeline.ndc_to_viewport(
                        CoordinatePipeline.clip_to_ndc(tc.clip),
                        vp.x, vp.y, vp.width, vp.height, raster.height, vp.zoom_2d, vp.pan_x, vp.pan_y,
                    )
                    raster.rasterize_triangle(
                        p0, p1, p2, ta, tb, tc, obj.material, "Flat Shading",
                        vp.camera.position, vp.camera.position, 1.0,
                        clip_rect=clip_rect, depth_only=True,
                    )

        # Pass 2: Gambar edge dengan Depth Test (bias kecil agar garis depan tidak z-fighting)
        for obj, _, clip_verts in cached:
            line_rgb = (250, 204, 21) if obj is selected_obj else (226, 232, 240)
            if obj.is_point_cloud:
                for c in clip_verts:
                    if -c.w <= c.x <= c.w and -c.w <= c.y <= c.w and -c.w <= c.z <= c.w and c.w > 1e-6:
                        sx, sy, z = CoordinatePipeline.ndc_to_viewport(
                            CoordinatePipeline.clip_to_ndc(c),
                            vp.x, vp.y, vp.width, vp.height, raster.height, vp.zoom_2d, vp.pan_x, vp.pan_y,
                        )
                        if raster.zbuffer.test(int(round(sx)), int(round(sy)), z, bias=0.006):
                            raster.draw_point(sx, sy, line_rgb, size=2, clip_rect=clip_rect)
                continue

            for u, v in obj.get_edges():
                clipped = ClippingEngine.clip_line(clip_verts[u], clip_verts[v])
                if not clipped:
                    continue
                c0, c1 = clipped
                sx0, sy0, z0 = CoordinatePipeline.ndc_to_viewport(
                    CoordinatePipeline.clip_to_ndc(c0),
                    vp.x, vp.y, vp.width, vp.height, raster.height, vp.zoom_2d, vp.pan_x, vp.pan_y,
                )
                sx1, sy1, z1 = CoordinatePipeline.ndc_to_viewport(
                    CoordinatePipeline.clip_to_ndc(c1),
                    vp.x, vp.y, vp.width, vp.height, raster.height, vp.zoom_2d, vp.pan_x, vp.pan_y,
                )
                raster.draw_line_bresenham(
                    sx0, sy0, z0, sx1, sy1, z1, line_rgb, use_depth=True, depth_bias=0.008, clip_rect=clip_rect
                )
