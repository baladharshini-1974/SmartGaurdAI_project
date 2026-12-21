import cv2

from config import CAMERA_SOURCE


class CCTVCamera:

    def __init__(self):

        self.source = CAMERA_SOURCE

        self.cap = None


    def connect(self):

        print("Connecting to CCTV...")

        self.cap = cv2.VideoCapture(
            self.source
        )

        if not self.cap.isOpened():

            print("ERROR: CCTV connection failed.")

            return False

        print("CCTV connected successfully.")

        return True


    def read(self):

        if self.cap is None:

            return False, None

        return self.cap.read()


    def release(self):

        if self.cap is not None:

            self.cap.release()