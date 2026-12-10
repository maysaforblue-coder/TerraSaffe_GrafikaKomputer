"""Utilitas Hierarchical Modeling untuk objek grafis Pycairo.

Setiap SceneNode menjadi objek induk yang dapat memiliki node anak.
Posisi, skala, dan rotasi anak dihitung relatif terhadap induknya.
"""


class SceneNode:
    def __init__(self, x=0.0, y=0.0, scale=1.0, rotation=0.0, draw=None, children=None):
        self.x = float(x)
        self.y = float(y)
        self.scale = float(scale)
        self.rotation = float(rotation)
        self.draw_callback = draw
        self.children = list(children or [])

    def add_child(self, child):
        self.children.append(child)
        return child

    def render(self, ctx):
        """Menggambar node beserta seluruh anak dalam transformasi induknya."""
        ctx.save()
        ctx.translate(self.x, self.y)
        if self.rotation:
            ctx.rotate(self.rotation)
        if self.scale != 1.0:
            ctx.scale(self.scale, self.scale)

        if self.draw_callback is not None:
            self.draw_callback(ctx)

        for child in self.children:
            child.render(ctx)

        ctx.restore()
