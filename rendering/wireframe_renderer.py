from core.coordinate_system import CoordinatePipeline
from pipeline.clipping_engine import ClippingEngine


class WireframeRenderer:
    """Menampilkan seluruh edge geometri (depan & belakang) menggunakan Bresenham manual."""

    @staticmethod
    def render_object(obj, model_mat, view_mat, proj_mat, vp, raster, clip_rect, is_selected=False):
        line_rgb = (250, 204, 21) if is_selected else obj.material.base_color
        world_verts = [CoordinatePipeline.object_to_world(v, model_mat) for v in obj.vertices]
        cam_verts = [CoordinatePipeline.world_to_camera(v, view_mat) for v in world_verts]
        clip_verts = [CoordinatePipeline.camera_to_clip(v, proj_mat) for v in cam_verts]

        if obj.is_point_cloud:
            for c in clip_verts:
                if -c.w <= c.x <= c.w and -c.w <= c.y <= c.w and -c.w <= c.z <= c.w and c.w > 1e-6:
                    ndc = CoordinatePipeline.clip_to_ndc(c)
                    sx, sy, _ = CoordinatePipeline.ndc_to_viewport(
                        ndc, vp.x, vp.y, vp.width, vp.height, raster.height, vp.zoom_2d, vp.pan_x, vp.pan_y
                    )
                    raster.draw_point(sx, sy, line_rgb, size=2, clip_rect=clip_rect)
            return

        for u, v in obj.get_edges():
            clipped = ClippingEngine.clip_line(clip_verts[u], clip_verts[v])
            if not clipped:
                continue
            c0, c1 = clipped
            ndc0 = CoordinatePipeline.clip_to_ndc(c0)
            ndc1 = CoordinatePipeline.clip_to_ndc(c1)
            sx0, sy0, z0 = CoordinatePipeline.ndc_to_viewport(
                ndc0, vp.x, vp.y, vp.width, vp.height, raster.height, vp.zoom_2d, vp.pan_x, vp.pan_y
            )
            sx1, sy1, z1 = CoordinatePipeline.ndc_to_viewport(
                ndc1, vp.x, vp.y, vp.width, vp.height, raster.height, vp.zoom_2d, vp.pan_x, vp.pan_y
            )
            raster.draw_line_bresenham(sx0, sy0, z0, sx1, sy1, z1, line_rgb, use_depth=False, clip_rect=clip_rect)
