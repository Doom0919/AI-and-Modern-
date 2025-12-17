"""
Lab 8: Object detection and semantic feature collection using YOLOv8
- Count target objects per image/video frame (person, vehicles, animals, etc.)
- Save annotated outputs and per-frame counts to CSV
"""

import os
import csv
from typing import Dict, List, Optional

import cv2
import numpy as np
from PIL import Image
from ultralytics import YOLO


TARGET_CLASSES = [
    # People
    "person",
    # Vehicles
    "car", "truck", "bus", "motorcycle", "bicycle",
    # Animals (COCO supports these)
    "dog", "cat", "horse", "sheep", "cow",
]


class YoloDetector:
    def __init__(self, model_name: str = "yolov8n.pt") -> None:
        # Load pretrained model
        self.model = YOLO(model_name)
        self.names = self.model.model.names  # class index -> name mapping

    def _count_classes(self, result) -> Dict[str, int]:
        counts: Dict[str, int] = {name: 0 for name in TARGET_CLASSES}
        for box in result.boxes:
            cls_id = int(box.cls[0].item())
            cls_name = self.names.get(cls_id, str(cls_id))
            if cls_name in counts:
                counts[cls_name] += 1
        return counts

    def detect_image(self, source: str, out_image: Optional[str] = None) -> Dict[str, int]:
        results = self.model.predict(source, verbose=False)
        result = results[0]
        counts = self._count_classes(result)
        # Save annotated image
        annotated = result.plot()
        if out_image is None:
            base = os.path.splitext(os.path.basename(source))[0]
            out_image = f"{base}_yolo8_annotated.jpg"
        Image.fromarray(annotated).save(out_image)
        print(f"Saved annotated image: {out_image}")
        print("Counts:", counts)
        return counts

    def detect_video(self, source: str, out_video: Optional[str] = None, out_csv: Optional[str] = None) -> None:
        cap = cv2.VideoCapture(source)
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open video: {source}")
        fps = cap.get(cv2.CAP_PROP_FPS) or 25
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if out_video is None:
            base = os.path.splitext(os.path.basename(source))[0]
            out_video = f"{base}_yolo8_annotated.mp4"
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(out_video, fourcc, fps, (width, height))

        # Prepare CSV
        if out_csv is None:
            base = os.path.splitext(os.path.basename(source))[0]
            out_csv = f"{base}_counts.csv"
        fieldnames = ["frame"] + TARGET_CLASSES
        csv_file = open(out_csv, "w", newline="", encoding="utf-8")
        csv_writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        csv_writer.writeheader()

        frame_idx = 0
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                frame_idx += 1
                # Predict on frame (numpy array in BGR)
                results = self.model.predict(frame, verbose=False)
                result = results[0]
                counts = self._count_classes(result)
                counts_row = {"frame": frame_idx, **counts}
                csv_writer.writerow(counts_row)

                # Annotate
                annotated = result.plot()  # returns RGB array
                annotated_bgr = cv2.cvtColor(annotated, cv2.COLOR_RGB2BGR)
                writer.write(annotated_bgr)

                if frame_idx % int(fps) == 0:
                    print(f"Processed {frame_idx} frames...")
        finally:
            cap.release()
            writer.release()
            csv_file.close()
            print(f"Saved annotated video: {out_video}")
            print(f"Saved per-frame counts: {out_csv}")


def main():
    print("== YOLOv8 Object Detection Demo ==")
    detector = YoloDetector(model_name="yolov8n.pt")  # small, fast model

    # Demo 1: Image from URL
    img_source = "https://ultralytics.com/images/bus.jpg"
    print("\n[Image demo]", img_source)
    counts = detector.detect_image(img_source, out_image="bus_annotated.jpg")

    # Demo 2: Optional local video (set path below)
    video_path = os.environ.get("YOLO_VIDEO", "")  # set env var or change here
    if video_path and os.path.exists(video_path):
        print("\n[Video demo]", video_path)
        detector.detect_video(video_path, out_video="video_annotated.mp4", out_csv="video_counts.csv")
    else:
        print("\n[Video demo skipped] Set YOLO_VIDEO env var to a local video path.")


if __name__ == "__main__":
    main()
