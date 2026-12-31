"""Detectors to compare. Each returns person boxes and their scores."""
import cv2
from rfdetr import RFDETRMedium, RFDETRNano
from ultralytics import RTDETR, YOLO


def load_ultralytics(cls, weights, conf):
    model = cls(weights)

    def detect(frame):
        boxes = model(frame, device=0, imgsz=640, conf=conf,
                      classes=[0], verbose=False)[0].boxes     # person = 0
        return boxes.xyxy.cpu().numpy(), boxes.conf.cpu().numpy()
    return detect


def load_rfdetr(cls, conf):
    model = cls()

    def detect(frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        det = model.predict(rgb, threshold=conf)
        person = det.class_id == 1                             # person = 1
        return det.xyxy[person], det.confidence[person]
    return detect


MODELS = {
    'yolo11n': lambda conf: load_ultralytics(YOLO, 'yolo11n.pt', conf),
    'yolo11l': lambda conf: load_ultralytics(YOLO, 'yolo11l.pt', conf),
    'rtdetr-l': lambda conf: load_ultralytics(RTDETR, 'rtdetr-l.pt', conf),
    'rfdetr-nano': lambda conf: load_rfdetr(RFDETRNano, conf),
    'rfdetr-medium': lambda conf: load_rfdetr(RFDETRMedium, conf),
}