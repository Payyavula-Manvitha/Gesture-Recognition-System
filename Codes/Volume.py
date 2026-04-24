pip
install
opencv - python
mediapipe
pycaw
import cv2
import numpy as np
import math
import mediapipe as mp
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume


# Initialize mediapipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils


# Get the volume range
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(
   IAudioEndpointVolume.iid, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))
vol_range = volume.GetVolumeRange()


# Set initial volume to 50%
volume.SetMasterVolumeLevelScalar(0.5, None)




# Map function to scale volume
def map_volume(distance, min_distance, max_distance, min_volume, max_volume):
   if distance < min_distance:
       distance = min_distance
   elif distance > max_distance:
       distance = max_distance
   return (distance - min_distance) * (max_volume - min_volume) / (max_distance - min_distance) + min_volume




# Open webcam
cap = cv2.VideoCapture(0)


while True:
   success, img = cap.read()
   if not success:
       continue


   # Convert image to RGB
   img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


   # Process the frame for hand landmarks
   results = hands.process(img_rgb)


   lm_list = []
   if results.multi_hand_landmarks:
       for hand_landmarks in results.multi_hand_landmarks:
           for id, lm in enumerate(hand_landmarks.landmark):
               h, w, c = img.shape
               cx, cy = int(lm.x * w), int(lm.y * h)
               lm_list.append((cx, cy))


           mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)


   # Calculate distance between index and thumb tip for volume control
   if len(lm_list) > 0:
       x1, y1 = lm_list[4][0], lm_list[4][1]  # Thumb tip
       x2, y2 = lm_list[8][0], lm_list[8][1]  # Index tip
       cv2.line(img, (x1, y1), (x2, y2), (255, 0, 0), 3)
       distance = math.hypot(x2 - x1, y2 - y1)


       # Scale the distance to the volume range
       vol = map_volume(distance, 15, 220, vol_range[0], vol_range[1])
       volume.SetMasterVolumeLevel(vol, None)


   # Show the image
   cv2.imshow("Img", img)
   if cv2.waitKey(1) & 0xFF == ord('q'):
       break


# Release the webcam and destroy all OpenCV windows
cap.release()
cv2.destroyAllWindows()