from ultralytics import RTDETR

from config import (
    MODEL_PATH,
    CONFIDENCE,
    PERSON_CLASS_ID
)


class PersonTracker:

    def __init__(self):

        print("Loading RT-DETR tracker...")

        self.model = RTDETR(
            MODEL_PATH
        )

        print("Tracker ready.")


    def update(self, frame):

        results = self.model.track(

            frame,

            persist=True,

            tracker="bytetrack.yaml",

            conf=CONFIDENCE,

            verbose=False
        )

        tracked_people = []


        for result in results:

            if result.boxes is None:
                continue


            boxes = result.boxes


            for i in range(
                len(boxes)
            ):

                class_id = int(
                    boxes.cls[i]
                )

                # Person only

                if class_id != PERSON_CLASS_ID:
                    continue


                x1, y1, x2, y2 = map(
                    int,
                    boxes.xyxy[i].tolist()
                )


                confidence = float(
                    boxes.conf[i]
                )


                # Tracking ID

                if boxes.id is not None:

                    person_id = int(
                        boxes.id[i]
                    )

                else:

                    person_id = -1


                tracked_people.append({

                    "id": person_id,

                    "bbox": (
                        x1,
                        y1,
                        x2,
                        y2
                    ),

                    "confidence":
                        confidence
                })


        return tracked_people