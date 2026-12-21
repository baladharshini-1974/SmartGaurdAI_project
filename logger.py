import os
import csv
from datetime import datetime

import cv2

from config import (
    SCREENSHOT_FOLDER,
    LOG_FILE
)


class EventLogger:

    def __init__(self):

        os.makedirs(
            SCREENSHOT_FOLDER,
            exist_ok=True
        )

        os.makedirs(
            os.path.dirname(LOG_FILE),
            exist_ok=True
        )


        # Create CSV if missing

        if not os.path.exists(
            LOG_FILE
        ):

            with open(
                LOG_FILE,
                "w",
                newline=""
            ) as file:

                writer = csv.writer(
                    file
                )

                writer.writerow([

                    "Date",

                    "Time",

                    "Person_ID",

                    "Event",

                    "Screenshot"

                ])


    def log_event(
        self,
        frame,
        person_id
    ):

        now = datetime.now()


        date_text = (
            now.strftime(
                "%Y-%m-%d"
            )
        )


        time_text = (
            now.strftime(
                "%H-%M-%S"
            )
        )


        screenshot_name = (

            f"event_"
            f"{date_text}_"
            f"{time_text}_"
            f"ID_{person_id}.jpg"

        )


        screenshot_path = os.path.join(

            SCREENSHOT_FOLDER,

            screenshot_name

        )


        cv2.imwrite(

            screenshot_path,

            frame

        )


        with open(

            LOG_FILE,

            "a",

            newline=""

        ) as file:


            writer = csv.writer(
                file
            )


            writer.writerow([

                date_text,

                now.strftime(
                    "%H:%M:%S"
                ),

                person_id,

                "LINE_CROSSED",

                screenshot_name

            ])


        print(
            f"EVENT: Person {person_id} crossed the line."
        )

        return screenshot_path