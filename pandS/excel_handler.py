import pandas as pd

def save_attendance(attendance_data):
    rows = []

    for roll_no, data in attendance_data.items():
        duration = int((data["exit"] - data["entry"]).seconds / 60)

        rows.append([
            roll_no,
            data["name"],
            data["entry"],
            data["exit"],
            duration
        ])

    df = pd.DataFrame(rows, columns=[
        "Roll Number",
        "Student Name",
        "Entry Time",
        "Exit Time",
        "Duration (Minutes)"
    ])

    df.to_csv("attendance_log.csv", index=False)
    df.to_excel("attendance_log.xlsx", index=False)
