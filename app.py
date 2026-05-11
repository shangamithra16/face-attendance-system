import face_recognition
import cv2
import os
import pandas as pd
from datetime import datetime
import numpy as np
import threading
import time
from azure_upload import upload_to_azure

# ---------------- PATH SETUP ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "attendance.csv")

# ---------------- LOAD FACES ----------------
faces_path = os.path.join(BASE_DIR, "faces")
known_encodings = []
names = []

for file in os.listdir(faces_path):
    if file.endswith((".jpg", ".png", ".jpeg")):
        img = face_recognition.load_image_file(os.path.join(faces_path, file))
        enc = face_recognition.face_encodings(img)

        if enc:
            known_encodings.append(enc[0])
            names.append(os.path.splitext(file)[0])

print("✅ Faces Loaded:", names)

# ---------------- ATTENDANCE (SINGLE ENTRY PER DAY) ----------------
def mark_attendance(name):

    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")

    if os.path.exists(CSV_PATH):
        df = pd.read_csv(CSV_PATH)
    else:
        df = pd.DataFrame(columns=["Name", "Date", "Time"])

    # ensure correct columns exist
    for col in ["Name", "Date", "Time"]:
        if col not in df.columns:
            df[col] = "-"

    # check duplicate per day
    already_marked = (
        (df["Name"] == name) &
        (df["Date"] == date)
    ).any()

    if not already_marked:
        df.loc[len(df)] = [name, date, time_str]
        df.to_csv(CSV_PATH, index=False)
        print(f"✅ MARKED: {name} at {time_str}")

    else:
        print(f"⚠️ Already marked today: {name}")

# ---------------- AUTO AZURE SYNC ----------------
def auto_sync():
    while True:
        try:
            if os.path.exists(CSV_PATH):
                upload_to_azure(CSV_PATH)
        except Exception as e:
            print("❌ Azure sync error:", e)

        time.sleep(5)

threading.Thread(target=auto_sync, daemon=True).start()

# ---------------- CAMERA ----------------
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Camera not accessible")
    exit()

print("🎥 Face Attendance Running (Single Entry Mode)")

while True:

    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    faces = face_recognition.face_locations(rgb)
    encodings = face_recognition.face_encodings(rgb, faces)

    for enc, loc in zip(encodings, faces):

        name = "Unknown"
        color = (0, 0, 255)

        if len(known_encodings) > 0:

            matches = face_recognition.compare_faces(known_encodings, enc, 0.6)
            distances = face_recognition.face_distance(known_encodings, enc)

            best_index = np.argmin(distances)

            if matches[best_index]:
                name = names[best_index]
                color = (0, 255, 0)
                mark_attendance(name)

            else:
                name = "PROXY"
                color = (0, 0, 255)
                mark_attendance("PROXY")

                # save proxy image
                y1, x2, y2, x1 = loc
                os.makedirs("proxy_faces", exist_ok=True)
                cv2.imwrite(
                    f"proxy_faces/{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg",
                    frame[y1:y2, x1:x2]
                )

        y1, x2, y2, x1 = loc

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, name, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

    cv2.imshow("Face Attendance System", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()