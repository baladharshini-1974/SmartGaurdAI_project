from ultralytics import RTDETR

from config import (
    MODEL_PATH,
    CONFIDENCE,
    PERSON_CLASS_ID
)


class PersonDetector:

    def __init__(self):

        print("Loading RT-DETR...")

        self.model = RTDETR(
            MODEL_PATH
        )

        print("RT-DETR loaded successfully.")


    def detect(self, frame):

        results = self.model(
            frame,
            conf=CONFIDENCE,
            verbose=False
        )

        people = []

        for result in results:

            if result.boxes is None:
                continue

            for box in result.boxes:

                class_id = int(
                    box.cls[0]
                )

                # Keep only people

                if class_id != PERSON_CLASS_ID:
                    continue

                confidence = float(
                    box.conf[0]
                )

                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0].tolist()
                )

                people.append({

                    "bbox": (
                        x1,
                        y1,
                        x2,
                        y2
                    ),

                    "confidence":
                        confidence
                })

        return people