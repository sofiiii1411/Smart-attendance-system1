import face_recognition
import cv2
import os
import csv
from datetime import datetime
from tabulate import tabulate

# ================= CONFIG =================
STUDENTS_DIR = "Students"
LOG_FILE = "attendance_log.csv"
EXIT_TIMEOUT = 5  # seconds before marking exit
# ==========================================

# Load known faces
known_encodings = []
known_names = []

for file in os.listdir(STUDENTS_DIR):
    if file.endswith(".jpg"):
        name = file.split(".")[0]
        path = os.path.join(STUDENTS_DIR, file)
        image = face_recognition.load_image_file(path)
        encodings = face_recognition.face_encodings(image)
        if encodings:
            known_encodings.append(encodings[0])
            known_names.append(name)

# Attendance tracking
attendance = {}
rows = []

# Start camera
cap = cv2.VideoCapture(0)
print("📷 Face Attendance Started (ESC to stop)")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    locations = face_recognition.face_locations(rgb)
    encodings = face_recognition.face_encodings(rgb, locations)

    current_time = datetime.now()

    for encoding in encodings:
        matches = face_recognition.compare_faces(known_encodings, encoding, tolerance=0.45)
        if True in matches:
            index = matches.index(True)
            name = known_names[index]

            if name not in attendance:
                attendance[name] = {
                    "entry": current_time,
                    "reentry": None,
                    "exit": None,
                    "last_seen": current_time
                }
                print(f"✔ {name} ENTERED at {current_time.strftime('%H:%M:%S')}")

            else:
                last_seen = attendance[name]["last_seen"]
                gap = (current_time - last_seen).total_seconds()

                if gap > EXIT_TIMEOUT and attendance[name]["exit"] is None:
                    attendance[name]["reentry"] = current_time
                    print(f"🔁 {name} RE-ENTERED at {current_time.strftime('%H:%M:%S')}")

                attendance[name]["last_seen"] = current_time

    # Check for exits
    for name, data in attendance.items():
        if data["exit"] is None:
            gap = (current_time - data["last_seen"]).total_seconds()
            if gap > EXIT_TIMEOUT:
                data["exit"] = data["last_seen"]

    cv2.imshow("Attendance", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

# Stop camera
cap.release()
cv2.destroyAllWindows()

# Prepare output
for name, data in attendance.items():
    if data["exit"] is None:
        data["exit"] = data["last_seen"]

    duration = round((data["exit"] - data["entry"]).total_seconds() / 60, 2)

    rows.append([
        name,
        data["entry"].strftime("%H:%M:%S"),
        data["reentry"].strftime("%H:%M:%S") if data["reentry"] else "-",
        data["exit"].strftime("%H:%M:%S"),
        duration,
        "Present"
    ])

# Display table
headers = ["Name", "Entry Time", "Re-Entry Time", "Exit Time", "Duration (Minutes)", "Status"]
print("\n📊 ATTENDANCE REPORT\n")
print(tabulate(rows, headers=headers, tablefmt="grid"))

# Save to CSV
file_exists = os.path.isfile(LOG_FILE)
with open(LOG_FILE, "a", newline="") as f:
    writer = csv.writer(f)
    if not file_exists:
        writer.writerow(headers)
    writer.writerows(rows)

print("\n✅ Attendance saved successfully")
