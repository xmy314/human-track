import cv2
from interface import Interface
from hand_stablizer import HandStabilizer

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

base_options = python.BaseOptions(model_asset_path="hand_landmarker.task")

options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=2,
    min_hand_detection_confidence=0.5,
    min_tracking_confidence=0.3
)


interface = Interface("hand")
stabilizer = HandStabilizer(buffer_length=1)
hands = vision.HandLandmarker.create_from_options(options)
cap = cv2.VideoCapture(0)


def render_loop():
    ret, frame = cap.read()
    if not ret:
        interface.root.after(16, render_loop)
        return

    # BGR → RGB
    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=image
    )

    results = hands.detect(mp_image)

    # Rendering
    interface.reset()

    stabilizer.update(results)

    for l in stabilizer.getRenderLine():
        interface.line(*l)

    # Schedule next frame (~60 FPS)
    interface.root.after(16, render_loop)


try:
    render_loop()
    interface.root.mainloop()

except KeyboardInterrupt:
    pass

finally:
    hands.close()
    cap.release()
    cv2.destroyAllWindows()
