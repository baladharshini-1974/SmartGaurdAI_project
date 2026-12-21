import cv2
from config import LINE_COLOR, LINE_THICKNESS


class VirtualLine:
    def __init__(self):
        self.start_point = None
        self.end_point = None
        self.drawing = False
        self.ready = False

        # 1 = one side of the line, -1 = opposite side
        self.restricted_side = 1

    def mouse_callback(self, event, x, y, flags, param):

        if event == cv2.EVENT_LBUTTONDOWN:
            self.start_point = (x, y)
            self.end_point = (x, y)
            self.drawing = True
            self.ready = False

        elif event == cv2.EVENT_MOUSEMOVE and self.drawing:
            self.end_point = (x, y)

        elif event == cv2.EVENT_LBUTTONUP:
            self.end_point = (x, y)
            self.drawing = False

            # Make sure the line has some length
            if self.start_point != self.end_point:
                self.ready = True

    def setup(self, window_name):
        cv2.setMouseCallback(window_name, self.mouse_callback)

    def draw(self, frame):

        if self.start_point is not None and self.end_point is not None:

            # Draw the virtual fence
            cv2.line(
                frame,
                self.start_point,
                self.end_point,
                LINE_COLOR,
                LINE_THICKNESS
            )

            # Draw small direction arrows
            self._draw_arrows(frame)

        return frame

    def _draw_arrows(self, frame):

        if not self.ready:
            return

        x1, y1 = self.start_point
        x2, y2 = self.end_point

        # Find points along the line
        for ratio in (0.25, 0.50, 0.75):

            px = int(x1 + (x2 - x1) * ratio)
            py = int(y1 + (y2 - y1) * ratio)

            dx = x2 - x1
            dy = y2 - y1

            length = max((dx * dx + dy * dy) ** 0.5, 1)

            # Perpendicular direction
            nx = -dy / length
            ny = dx / length

            arrow_length = 12

            start = (
                int(px - nx * arrow_length),
                int(py - ny * arrow_length)
            )

            end = (
                int(px + nx * arrow_length),
                int(py + ny * arrow_length)
            )

            cv2.arrowedLine(
                frame,
                start,
                end,
                LINE_COLOR,
                2,
                tipLength=0.35
            )

    def reset(self):

        self.start_point = None
        self.end_point = None
        self.drawing = False
        self.ready = False

    def switch_restricted_side(self):

        self.restricted_side *= -1

        if self.restricted_side == 1:
            print("Restricted side: SIDE 1")
        else:
            print("Restricted side: SIDE 2")

    def _orientation(self, point):

        if not self.ready:
            return 0

        x1, y1 = self.start_point
        x2, y2 = self.end_point
        px, py = point

        value = (
            (x2 - x1) * (py - y1)
            - (y2 - y1) * (px - x1)
        )

        if value > 0:
            return 1

        if value < 0:
            return -1

        return 0

    def point_is_restricted(self, point):

        if not self.ready:
            return False

        side = self._orientation(point)

        return side == self.restricted_side

    def bbox_is_restricted(self, bbox):

        if not self.ready:
            return False

        x1, y1, x2, y2 = bbox

        # Use the center of the person's bounding box
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2

        return self.point_is_restricted(
            (center_x, center_y)
        )

    def _on_segment(self, p, q, r):

        return (
            min(p[0], r[0]) <= q[0] <= max(p[0], r[0])
            and
            min(p[1], r[1]) <= q[1] <= max(p[1], r[1])
        )

    def _segments_intersect(self, p1, p2, q1, q2):

        def orientation(a, b, c):

            value = (
                (b[0] - a[0]) * (c[1] - a[1])
                -
                (b[1] - a[1]) * (c[0] - a[0])
            )

            if value > 0:
                return 1

            if value < 0:
                return -1

            return 0

        o1 = orientation(p1, p2, q1)
        o2 = orientation(p1, p2, q2)
        o3 = orientation(q1, q2, p1)
        o4 = orientation(q1, q2, p2)

        if o1 != o2 and o3 != o4:
            return True

        if o1 == 0 and self._on_segment(p1, q1, p2):
            return True

        if o2 == 0 and self._on_segment(p1, q2, p2):
            return True

        if o3 == 0 and self._on_segment(q1, p1, q2):
            return True

        if o4 == 0 and self._on_segment(q1, p2, q2):
            return True

        return False

    def bbox_crosses_line(self, bbox):

        if not self.ready:
            return False

        x1, y1, x2, y2 = bbox

        # Four corners of bounding box
        top_left = (x1, y1)
        top_right = (x2, y1)
        bottom_right = (x2, y2)
        bottom_left = (x1, y2)

        # Four edges of bounding box
        edges = [
            (top_left, top_right),
            (top_right, bottom_right),
            (bottom_right, bottom_left),
            (bottom_left, top_left)
        ]

        # Actual virtual fence segment
        line_start = self.start_point
        line_end = self.end_point

        # Check whether any bounding-box edge
        # intersects the actual virtual line
        for edge_start, edge_end in edges:

            if self._segments_intersect(
                edge_start,
                edge_end,
                line_start,
                line_end
            ):
                return True

        return False