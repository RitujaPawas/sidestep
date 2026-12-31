"""Simple baseline tracker: matches people by box overlap (IoU) only."""

import rclpy
from rclpy.node import Node
from vision_msgs.msg import Detection2DArray

MIN_IOU = 0.3      # how much two boxes must overlap to be the same person
MIN_HITS = 3       # matches needed before we trust a new person
MAX_MISSED = 10    # frames to remember someone we can't see (1 second)


def to_box(det):
    c, w, h = det.bbox.center.position, det.bbox.size_x, det.bbox.size_y
    return c.x - w / 2, c.y - h / 2, c.x + w / 2, c.y + h / 2


def iou(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    return w * h / (area_a + area_b - w * h)


class TrackerNode(Node):
    def __init__(self):
        super().__init__('tracker')
        self.tracks = {}       # id -> {'box', 'hits', 'missed'}
        self.next_id = 1
        self.confirmed = set()
        self.count = 0
        self.pub = self.create_publisher(Detection2DArray, 'tracks', 10)
        self.create_subscription(
            Detection2DArray, 'detections', self.on_detections, 10)
        self.get_logger().info('Tracker ready')

    def on_detections(self, msg):
        boxes = [to_box(d) for d in msg.detections]

        # Score every (known person, new box) pair, best overlap first
        pairs = sorted(((iou(t['box'], box), tid, i)
                        for tid, t in self.tracks.items()
                        for i, box in enumerate(boxes)), reverse=True)
        matched = {}           # box index -> id
        used = set()
        for score, tid, i in pairs:
            if score < MIN_IOU:
                break
            if tid not in used and i not in matched:
                matched[i] = tid
                used.add(tid)

        # Anyone not matched has been missed for one more frame
        for tid in list(self.tracks):
            if tid not in used:
                self.tracks[tid]['missed'] += 1
                if self.tracks[tid]['missed'] > MAX_MISSED:
                    del self.tracks[tid]

        out = Detection2DArray()
        out.header = msg.header
        for i, box in enumerate(boxes):
            if i not in matched:                 # nobody we know: new person
                matched[i] = self.next_id
                self.tracks[self.next_id] = {'hits': 0}
                self.next_id += 1
            tid = matched[i]
            track = self.tracks[tid]
            track.update(box=box, hits=track['hits'] + 1, missed=0)
            if track['hits'] >= MIN_HITS:
                self.confirmed.add(tid)
                msg.detections[i].id = str(tid)
                out.detections.append(msg.detections[i])
        self.pub.publish(out)

        self.count += 1
        if self.count % 10 == 0:
            ids = sorted(int(d.id) for d in out.detections)
            self.get_logger().info(
                f'Frame {self.count}: IDs {ids}, '
                f'{len(self.confirmed)} people so far')


def main(args=None):
    rclpy.init(args=args)
    node = TrackerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()