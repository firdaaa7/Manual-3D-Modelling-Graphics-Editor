class DepthBuffer:
    """
    Manual Z-Buffer buatan sendiri.
    Nilai kedalaman dipetakan pada rentang [0.0 (near) .. 1.0 (far)].
    """

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.enabled = True  # Toggle pengujian: True = Z-Buffer Aktif, False = Nonaktif
        self.data = [1.0] * (width * height)

    def clear(self, far_value=1.0):
        self.data = [far_value] * (self.width * self.height)

    def test(self, x, y, z, bias=0.0):
        if 0 <= x < self.width and 0 <= y < self.height:
            if not self.enabled:
                return True
            return z <= self.data[y * self.width + x] + bias
        return False

    def test_and_set(self, x, y, z):
        if 0 <= x < self.width and 0 <= y < self.height:
            if not self.enabled:
                return True
            idx = y * self.width + x
            if z < self.data[idx]:
                self.data[idx] = z
                return True
        return False