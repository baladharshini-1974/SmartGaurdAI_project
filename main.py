import cv2

from config import WINDOW_NAME
from camera import CCTVCamera
from tracker import PersonTracker
from line import VirtualLine
from alarm import Alarm
from logger import EventLogger


def main():

    camera = CCTVCamera()

    if not camera.connect():
        return

    tracker = PersonTracker()
    virtual_line = VirtualLine()
    alarm = Alarm()
    logger = EventLogger()

    # Fullscreen camera window
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)

    cv2.setWindowProperty(
        WINDOW_NAME,
        cv2.WND_PROP_FULLSCREEN,
        cv2.WINDOW_FULLSCREEN
    )

    virtual_line.setup(WINDOW_NAME)

    # Person IDs currently inside restricted area
    intruder_ids = set()

    print()
    print("==========================================")
    print("             SMARTGUARDAI")
    print("==========================================")
    print("LEFT MOUSE : Draw virtual fence")
    print("S           : Switch restricted side")
    print("R           : Redraw fence")
    print("Q           : Quit")
    print("==========================================")
    print()

    while True:

        # -----------------------------
        # READ CAMERA
        # -----------------------------

        ret, frame = camera.read()

        if not ret:
            print("ERROR: Camera frame unavailable.")
            break

        # -----------------------------
        # TRACK PEOPLE
        # -----------------------------

        tracked_people = tracker.update(frame)

        # -----------------------------
        # DRAW VIRTUAL FENCE
        # -----------------------------

        frame = virtual_line.draw(frame)

        # -----------------------------
        # PROCESS EACH PERSON
        # -----------------------------

        for person in tracked_people:

            person_id = person["id"]
            bbox = person["bbox"]

            x1, y1, x2, y2 = bbox

            # Is the bounding box crossing
            # the actual virtual fence?
            crossing = virtual_line.bbox_crosses_line(bbox)

            # Is the person on the restricted side?
            inside_restricted = virtual_line.bbox_is_restricted(bbox)

            # -----------------------------
            # PERSON CROSSED THE FENCE
            # -----------------------------

            if crossing:

               # Ignore temporary ByteTrack IDs
                if person_id != -1:

                    # Save event only once for this ID
                     if person_id not in intruder_ids:

                       logger.log_event(
                       frame.copy(),
                       person_id)
                          

                     # Mark as intruder
                     intruder_ids.add(person_id)

            # -----------------------------
            # PERSON IS INSIDE RESTRICTED AREA
            # -----------------------------

            elif inside_restricted:

                if person_id != -1:
                   intruder_ids.add(person_id)

            # -----------------------------
            # PERSON IS OUTSIDE
            # -----------------------------

            else:

                # Remove the person from the
                # intruder list after leaving
                intruder_ids.discard(person_id)

            # -----------------------------
            # PERSON DISPLAY
            # -----------------------------

            if person_id in intruder_ids:

                box_color = (0, 0, 255)
                status = "INTRUSION"

            else:

                box_color = (0, 255, 0)
                status = "SAFE"

            # Bounding box
            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                box_color,
                2
            )

            # Person ID
            cv2.putText(
                frame,
                f"ID: {person_id}",
                (x1, max(y1 - 30, 25)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                box_color,
                2
            )

            # Status
            cv2.putText(
                frame,
                status,
                (x1, max(y1 - 8, 45)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                box_color,
                2
            )

        # -----------------------------
        # REMOVE IDs THAT ARE NO LONGER
        # BEING TRACKED
        # -----------------------------

        current_ids = {
            person["id"]
            for person in tracked_people
            if person["id"] != -1
        }

        intruder_ids.intersection_update(current_ids)

        # -----------------------------
        # INTRUDER COUNT
        # -----------------------------

        intruder_count = len(intruder_ids)

        # -----------------------------
        # ALARM
        # -----------------------------

        if intruder_count > 0:

            alarm.start()
            alarm_status = "ALARM ACTIVE"
            alarm_color = (0, 0, 255)

        else:

            alarm.stop()
            alarm_status = "ALARM OFF"
            alarm_color = (0, 255, 0)

        # -----------------------------
        # TOP STATUS BAR
        # -----------------------------

        cv2.rectangle(
            frame,
            (0, 0),
            (frame.shape[1], 95),
            (20, 20, 20),
            -1
        )

        cv2.putText(
            frame,
            "SMARTGUARDAI",
            (25, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            "CAMERA ONLINE",
            (25, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 255, 0),
            2
        )

        # -----------------------------
        # INTRUDER COUNT
        # -----------------------------

        cv2.putText(
            frame,
            f"INTRUDERS: {intruder_count}",
            (frame.shape[1] - 300, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            alarm_color,
            2
        )

        # -----------------------------
        # ALARM STATUS
        # -----------------------------

        cv2.putText(
            frame,
            alarm_status,
            (frame.shape[1] - 300, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            alarm_color,
            2
        )

        # -----------------------------
        # BOTTOM INSTRUCTIONS
        # -----------------------------

        if not virtual_line.ready:

            cv2.putText(
                frame,
                "Draw virtual fence with LEFT MOUSE",
                (25, frame.shape[0] - 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 255),
                2
            )

        else:

            cv2.putText(
                frame,
                "S: Switch Side   R: Redraw   Q: Quit",
                (25, frame.shape[0] - 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                2
            )

        # -----------------------------
        # DISPLAY
        # -----------------------------

        cv2.imshow(WINDOW_NAME, frame)

        key = cv2.waitKey(1) & 0xFF

        # -----------------------------
        # SWITCH RESTRICTED SIDE
        # -----------------------------

        if key == ord("s"):

            virtual_line.switch_restricted_side()

            intruder_ids.clear()

            alarm.stop()

            print("Restricted side switched.")

        # -----------------------------
        # REDRAW FENCE
        # -----------------------------

        elif key == ord("r"):

            virtual_line.reset()

            intruder_ids.clear()

            alarm.stop()

            print("Virtual fence cleared.")
            print("Draw a new fence with LEFT MOUSE.")

        # -----------------------------
        # QUIT
        # -----------------------------

        elif key == ord("q"):

            break

    # -----------------------------
    # CLEANUP
    # -----------------------------

    alarm.release()
    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()