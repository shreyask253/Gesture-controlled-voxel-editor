import cv2
import time

print("Script started")

cap = cv2.VideoCapture(0)
print("Camera object created")

time.sleep(1)

ret, frame = cap.read()
print("Frame read:", ret)

if ret:
    cv2.imshow("ABSOLUTE TEST", frame)
    cv2.waitKey(3000)
else:
    print("❌ No frame from camera")

cap.release()
cv2.destroyAllWindows()

print("Script finished")
