import vsketch
from shapely.geometry import Point, LineString
from shapely import affinity
import math
from itertools import pairwise


def pt_distance(p1, p2):
    return math.sqrt((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2)


def polar(r, theta):
    return Point(r * math.cos(theta), r * math.sin(theta))


def lerp_pts(pt1, pt2, amt):
    return Point((1 - amt) * pt1.x + amt * pt2.x, (1 - amt) * pt1.y + amt * pt2.y)


def diff(pt1, pt2):
    return Point(pt2.x - pt1.x, pt2.y - pt1.y)


def add(pts):
    x = sum(map(lambda p: p.x, pts))
    y = sum(map(lambda p: p.y, pts))

    return Point(x, y)


def scale(pt1, s):
    return Point(pt1.x * s, pt1.y * s)


def ccw(pt):
    return Point(-pt.y, pt.x)


class HilbertSketch(vsketch.SketchClass):
    # Sketch parameters:
    debug = vsketch.Param(True)
    width = vsketch.Param(6.0, decimals=2, unit="in")
    height = vsketch.Param(4.0, decimals=2, unit="in")
    margin = vsketch.Param(0.1, decimals=3, unit="in")
    pen_width = vsketch.Param(0.7, decimals=3, min_value=1e-10, unit="mm")
    num_layers = vsketch.Param(1)
    depth = vsketch.Param(5)
    # radius = vsketch.Param(1.0, decimals=3, unit="in")

    def random_point(self, vsk: vsketch.Vsketch):
        return Point(vsk.random(0, self.width), vsk.random(0, self.height))

    def rec(self, vsk, p1, p2, iter):
        v = scale(diff(p1, p2), 1 / 3)
        a = add([p1, v])
        series1 = [a] if iter <= 0 else self.rec(vsk, p1, a, iter - 1)
        b = add([a, scale(v, 0.5), scale(ccw(v), 0.5 * math.sqrt(3))])
        series2 = [b] if iter <= 0 else self.rec(vsk, a, b, iter - 1)
        c = add([a, v])
        series3 = [c] if iter <= 0 else self.rec(vsk, b, c, iter - 1)
        series4 = [c] if iter <= 0 else self.rec(vsk, c, p2, iter - 1)
        return [p1] + series1 + series2 + series3 + series4

    # def base(self, vsk, p1, p2):
    #     v = scale(diff(p1, p2), 1 / 3)
    #     a = add([p1, v])
    #     b = add([a, scale(v, 0.5), scale(ccw(v), 0.5 * math.sqrt(3))])
    #     c = add([a, v])
    #     return [p1, a, b, c, p2]

    # def iter(self, l):
    #    fo

    # def base(self, vsk, pt1, pt2):
    #     l = LineString([pt1, pt2])
    #     a = l.interpolate(1 / 3, True)
    #     m = l.interpolate(0.5, True)
    #     c = l.interpolate(2 / 3, True)

    #     if self.debug:
    #         vsk.geometry(pt1.buffer(3))
    #         vsk.geometry(a.buffer(3))
    #         vsk.geometry(m.buffer(3))
    #         vsk.geometry(c.buffer(3))
    #         vsk.geometry(pt2.buffer(3))
    #     return [pt1, a, m, c, pt2]

    def draw(self, vsk: vsketch.Vsketch) -> None:
        vsk.size(f"{self.height}x{self.width}", landscape=True, center=False)
        self.width = self.width - 2 * self.margin
        self.height = self.height - 2 * self.margin
        vsk.translate(self.margin, self.margin)
        vsk.penWidth(f"{self.pen_width}")

        layers = [1 + i for i in range(self.num_layers)]
        shapes = []

        p1 = Point(self.width * 0.2, self.height * 0.5)
        p2 = Point(self.width * 0.8, self.height * 0.5)
        init = self.rec(vsk, p1, p2, self.depth) + [p2]

        shapes.append(LineString(init))

        for shape in shapes:
            layer = layers[int(vsk.random(0, 1) * len(layers))]
            vsk.stroke(layer)
            vsk.geometry(shape)
        # implement your sketch here
        # layer = layers[int(vsk.random(0, len(layers)))]
        # vsk.stroke(layer)
        # vsk.fill(layer)
        # vsk.circle(0, 0, self.radius, mode="radius")

    def finalize(self, vsk: vsketch.Vsketch) -> None:
        vsk.vpype("linemerge linesimplify reloop linesort")


if __name__ == "__main__":
    HilbertSketch.display()
