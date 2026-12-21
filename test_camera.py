import cv2

from camera import CCTVCamera
from config import WINDOW_NAME


camera = CCTVCamera()

if not camera.connect():
    print("Camera connection failed.")
    exit()


while True:

    ret, frame = camera.read()

    if not ret:
        print("Could not read CCTV frame.")
        break

    cv2.imshow(
        WINDOW_NAME,
        frame
    )

    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):
        break


camera.release()

cv2.destroyAllWindows()