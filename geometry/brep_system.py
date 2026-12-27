class BRepVertex:
    def __init__(self, vid, pos):
        self.id = vid
        self.pos = pos  # Vec3
        self.edges = []


class BRepEdge:
    def __init__(self, eid, v_start, v_end):
        self.id = eid
        self.v_start = v_start
        self.v_end = v_end
        self.faces = []


class BRepLoop:
    """Batas tertutup dari urutan vertex dan edge pada sebuah face."""
    def __init__(self, lid, vertex_ids, edge_ids):
        self.id = lid
        self.vertex_ids = list(vertex_ids)
        self.edge_ids = list(edge_ids)


class BRepFace:
    def __init__(self, fid, outer_loop):
        self.id = fid
        self.outer_loop = outer_loop


class BRepModel:
    """
    Boundary Representation (B-rep) penuh dengan relasi topologi:
    Vertex <-> Edge <-> Loop <-> Face.
    """

    def __init__(self):
        self.vertices = []
        self.edges = []
        self.loops = []
        self.faces = []
        self._edge_lookup = {}

    @classmethod
    def from_mesh(cls, vertices, triangles):
        model = cls()
        for i, pos in enumerate(vertices):
            model.vertices.append(BRepVertex(i, pos))

        for fi, (a, b, c) in enumerate(triangles):
            loop_edges = []
            for u, v in ((a, b), (b, c), (c, a)):
                key = (min(u, v), max(u, v))
                if key not in model._edge_lookup:
                    eid = len(model.edges)
                    edge = BRepEdge(eid, key[0], key[1])
                    model.edges.append(edge)
                    model._edge_lookup[key] = eid
                    model.vertices[key[0]].edges.append(eid)
                    model.vertices[key[1]].edges.append(eid)
                eid = model._edge_lookup[key]
                loop_edges.append(eid)
                if fi not in model.edges[eid].faces:
                    model.edges[eid].faces.append(fi)

            loop = BRepLoop(fi, [a, b, c], loop_edges)
            model.loops.append(loop)
            model.faces.append(BRepFace(fi, loop))
        return model

    def summary(self):
        return (
            f"B-rep Topology -> Vertices: {len(self.vertices)}, "
            f"Edges: {len(self.edges)}, Loops: {len(self.loops)}, Faces: {len(self.faces)}"
        )
