import cv2
import mediapipe as mp
import csv
import os

# Always save inside ml folder
DATA_PATH = os.path.join("ml", "gesture_data.csv")

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)

cap = cv2.VideoCapture(0)

gesture = input("Enter gesture label (0=MOVE, 1=ADD, 2=DELETE): ")

os.makedirs("ml", exist_ok=True)

with open(DATA_PATH, "a", newline="") as f:
    writer = csv.writer(f)

    print("Collecting data... Press ESC to stop")

    while True:
        ret, frame = cap.read()
        frame = cv2.flip(frame, 1)
        rgb = frame[:, :, ::-1]

        result = hands.process(rgb)
        if result.multi_hand_landmarks:
            lm = result.multi_hand_landmarks[0]
            row = []
            for p in lm.landmark:
                row.extend([p.x, p.y, p.z])
            row.append(gesture)
            writer.writerow(row)

        cv2.imshow("Collecting Gesture Data", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

cap.release()
cv2.destroyAllWindows()

print("✅ Data saved to", DATA_PATH)
