from tkinter import Canvas
import mediapipe as mp
import cv2
import numpy as np
from interface import Interface
from hand_stablizer import HandStabilizer
from google.protobuf.json_format import MessageToDict
from time import perf_counter

def lerp(v, from_range, to_range):
    # linear interpolates [v] from [from_range] to [to_range] and clamps to [to_range]
    return min(max(0, (v-from_range[0])/(from_range[1]-from_range[0])), 1)*(to_range[1]-to_range[0])+to_range[0]

interface=Interface("hand")
stabilizer=HandStabilizer(buffer_length=1)

mp_hands = mp.solutions.hands

cap = cv2.VideoCapture(0)

HAND_CONNECTIONS=[  ( 1, 2),( 2, 3),( 3, 4),
                    ( 5, 6),( 6, 7),( 7, 8),
                    ( 9,10),(10,11),(11,12),
                    (13,14),(14,15),(15,16),
                    (17,18),(18,19),(19,20)]

try :
    with mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.3) as hands:
        while cap.isOpened():
            ret, frame = cap.read()
            
            # BGR 2 RGB
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Flip on horizontal
            image = cv2.flip(image, 1)
            
            # Set flag
            image.flags.writeable = False
            
            # Detections
            results = hands.process(image)
            
            # # # Set flag to true
            # image.flags.writeable = True
            
            # # # RGB 2 BGR
            # image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
                    
            # Rendering results
            interface.reset()

            stabilizer.update(results)
            for l in stabilizer.getRenderLine():
                interface.line(*l)

            interface.update()
except KeyboardInterrupt:
    pass
cap.release()
cv2.destroyAllWindows()