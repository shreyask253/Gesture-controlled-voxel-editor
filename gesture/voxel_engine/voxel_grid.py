class VoxelGrid:
    def __init__(self):
        self.voxels = []
        self.selected = None

    # ---------- CHECK ----------
    def exists(self, x, y, z):
        return any(v[0] == x and v[1] == y and v[2] == z for v in self.voxels)

    # ---------- ADD ----------
    def add_voxel(self, x, y, z):
        if not self.exists(x, y, z):
            self.voxels.append([x, y, z])

    # ---------- SELECT ----------
    def select_voxel(self, x, y, z, radius=1.5):
        self.selected = None
        for i, v in enumerate(self.voxels):
            dx = v[0] - x
            dy = v[1] - y
            dz = v[2] - z
            if dx*dx + dy*dy + dz*dz < radius * radius:
                self.selected = i
                return

    def move_selected(self, x, y, z):
        if self.selected is not None:
            self.voxels[self.selected] = [x, y, z]

    def release(self):
        self.selected = None

    # ---------- DELETE ----------
    def delete_selected(self):
        if self.selected is not None:
            self.voxels.pop(self.selected)
            self.selected = None
