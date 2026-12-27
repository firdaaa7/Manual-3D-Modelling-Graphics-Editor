from core.coordinate_system import CoordinatePipeline
from pipeline.clipping_engine import ClippingEngine, ClipVertex
from rendering.normal_calculator import NormalCalculator
from rendering.shading_engine import ShadingEngine
from rendering.wireframe_renderer import WireframeRenderer


class HSRRenderer:
    """
    Hidden-Surface Removal (HSR) menggunakan manual Z-Buffer,
    mendukung Flat Shading, Smooth Shading, dan Texture Mapping.
    """

    @staticmethod
    def render_object(
        obj, model_mat, view_mat, proj_mat, vp, raster,
        shading_mode, light_pos, light_intensity, clip_rect, is_selected=False
    ):
        if obj.is_point_cloud or (not obj.triangles and obj.lines):
            WireframeRenderer.render_object(obj, model_mat, view_mat, proj_mat, vp, raster, clip_rect, is_selected)
            return

        world_verts = [CoordinatePipeline.object_to_world(v, model_mat) for v in obj.vertices]
        cam_verts = [CoordinatePipeline.world_to_camera(v, view_mat) for v in world_verts]
        clip_verts = [CoordinatePipeline.camera_to_clip(v, proj_mat) for v in cam_verts]

        v_normals = None
        if shading_mode == "Smooth Shading":
            v_normals = NormalCalculator.compute_vertex_normals(world_verts, obj.triangles)

        for a, b, c in obj.triangles:
            va, vb, vc = world_verts[a], world_verts[b], world_verts[c]
            fn = NormalCalculator.face_normal(va, vb, vc)

            # Back-face culling sederhana pada World Space (opsional jika solid tertutup)
            center = (va + vb + vc) * (1.0 / 3.0)
            view_dir = (vp.camera.position - center).normalized()
            if fn.dot(view_dir) < -0.05 and obj.primitive_type in ("Block", "Sphere", "Cylinder", "Cone", "Torus", "Wedge"):
                continue

            if shading_mode == "Flat Shading":
                flat_rgb = ShadingEngine.compute_phong(
                    center, fn, vp.camera.position, light_pos, light_intensity, obj.material, obj.uvs[a]
                )
                n0 = n1 = n2 = fn
            else:
                flat_rgb = None
                n0, n1, n2 = v_normals[a], v_normals[b], v_normals[c]

            cv0 = ClipVertex(clip_verts[a], va, n0, obj.uvs[a])
            cv1 = ClipVertex(clip_verts[b], vb, n1, obj.uvs[b])
            cv2 = ClipVertex(clip_verts[c], vc, n2, obj.uvs[c])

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
                    p0, p1, p2, ta, tb, tc, obj.material, shading_mode,
                    vp.camera.position, light_pos, light_intensity,
                    flat_rgb=flat_rgb, clip_rect=clip_rect,
                )

        # Highlight outline tipis pada objek terpilih
        if is_selected:
            for u, v in obj.get_edges():
                clipped = ClippingEngine.clip_line(clip_verts[u], clip_verts[v])
                if not clipped:
                    continue
                sx0, sy0, z0 = CoordinatePipeline.ndc_to_viewport(
                    CoordinatePipeline.clip_to_ndc(clipped[0]),
                    vp.x, vp.y, vp.width, vp.height, raster.height, vp.zoom_2d, vp.pan_x, vp.pan_y,
                )
                sx1, sy1, z1 = CoordinatePipeline.ndc_to_viewport(
                    CoordinatePipeline.clip_to_ndc(clipped[1]),
                    vp.x, vp.y, vp.width, vp.height, raster.height, vp.zoom_2d, vp.pan_x, vp.pan_y,
                )
                raster.draw_line_bresenham(
                    sx0, sy0, z0, sx1, sy1, z1, (250, 204, 21), use_depth=True, depth_bias=0.01, clip_rect=clip_rect
                )
