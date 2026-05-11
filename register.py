import cv2
import os

os.makedirs("faces", exist_ok=True)

name = input("Enter name: ")

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()

    cv2.imshow("Press S to Save Face", frame)

    key = cv2.waitKey(1)

    if key == ord('s'):
        cv2.imwrite(f"faces/{name}.jpg", frame)
        print("✅ Face saved")
        break

    if key == 27:
        break

cap.release()
cv2.destroyAllWindows()