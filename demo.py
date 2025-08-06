import math
import cv2
import mediapipe as mp
import numpy as np
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
device = AudioUtilities.GetSpeakers()
interface = device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))
vMin, vMax = volume.GetVolumeRange()[0], volume.GetVolumeRange()[1]


mphands = mp.solutions.hands
draw = mp.solutions.drawing_utils

hands = mphands.Hands()

capture = cv2.VideoCapture(0)

while True :
    value, image = capture.read()
    image = cv2.flip(image, 1)
    rbg_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    processed_image = hands.process(rbg_image)
    # print(processed_image.multi_hand_landmarks)
    if processed_image.multi_hand_landmarks :
        for idx, hand_landmarks in enumerate(processed_image.multi_hand_landmarks) :
            hand_label = processed_image.multi_handedness[idx].classification[0].label
            if hand_label == "Left" : 
                draw.draw_landmarks(image, hand_landmarks, mphands.HAND_CONNECTIONS)
                for fingerId, landmark_coordinate in enumerate(hand_landmarks.landmark) :
                    height, width, channel = image.shape
                    cx, cy = int(landmark_coordinate.x * width), int(landmark_coordinate.y * height)
                    # print(fingerId, cx, cy)
                    if fingerId in (4, 8):
                        cv2.circle(image, (cx, cy), 5, (255, 0, 255), cv2.FILLED)
                    if fingerId == 4 :
                        thumbx, thumby = cx, cy
                    if fingerId == 8 :
                        indexx, indexy = cx, cy
                        cv2.line(image, (thumbx, thumby), (indexx, indexy), (0,255,0), 2)
                        distance = math.sqrt((thumbx-indexx)**2 + (thumby-indexy)**2)
                        print(distance)
                        vol = np.interp(distance, [15, 300], [vMin, vMax])
                        volume.SetMasterVolumeLevel(vol, None)

    cv2.imshow('Image Capture', image)
    # cv2.waitKey(1) processes both key events and window (GUI) events like the close button.
    # Only after that will cv2.getWindowProperty(...) return the updated window state.
    # The function returns an integer corresponding to the ASCII value of the key pressed.
    # You often mask it using & 0xFF to get only the last 8 bits (especially on Windows)
    #exit is press esc
    if cv2.waitKey(1) & 0xFF == 27 : 
        break
    #Exit if window closed
    if cv2.getWindowProperty('Image Capture', cv2.WND_PROP_VISIBLE) < 1:
        break

capture.release()
cv2.destroyAllWindows()