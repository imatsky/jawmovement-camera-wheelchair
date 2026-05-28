import os
import time
import cv2
import mediapipe as mp

from wheelchair_commands import map_to_wheelchair_command

from config import (
    CAMERA_INDEX,
    JAW_OPEN_THRESHOLD,
    JAW_LEFT_THRESHOLD,
    JAW_RIGHT_THRESHOLD,
    LEFT_RIGHT_GAP,
    SMOOTHING_ALPHA
)

MODEL_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "face_landmarker.task"
)

BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode


def classify_jaw(jaw_open, jaw_left, jaw_right):
    if jaw_open > JAW_OPEN_THRESHOLD:
        return "OPEN", (0, 0, 255)

    if jaw_left > JAW_LEFT_THRESHOLD and jaw_left > jaw_right + LEFT_RIGHT_GAP:
        return "LEFT", (255, 0, 0)

    if jaw_right > JAW_RIGHT_THRESHOLD and jaw_right > jaw_left + LEFT_RIGHT_GAP:
        return "RIGHT", (0, 255, 0)

    return "NEUTRAL", (255, 255, 255)


def main():
    if not os.path.exists(MODEL_PATH):
        print("ERROR: face_landmarker.task not found.")
        print("Put face_landmarker.task in the same folder as wheelchair_demo.py.")
        return

    options = FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=MODEL_PATH),
        running_mode=VisionRunningMode.VIDEO,
        num_faces=1,
        output_face_blendshapes=True,
        output_facial_transformation_matrixes=True
    )

    cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)

    if not cap.isOpened():
        print("ERROR: Camera not opened.")
        print("Try changing CAMERA_INDEX in config.py from 0 to 1.")
        return

    smooth_open = 0.0
    smooth_left = 0.0
    smooth_right = 0.0
    

    print("Wheelchair jaw-command demo started. Press ESC to close.")

    with FaceLandmarker.create_from_options(options) as landmarker:
        while True:
            ret, frame = cap.read()

            if not ret:
                print("Could not read camera frame.")
                break

            # Detect using original frame
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Display using mirrored frame
            display_frame = cv2.flip(frame, 1)

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb
            )

            timestamp_ms = int(time.time() * 1000)
            result = landmarker.detect_for_video(mp_image, timestamp_ms)

            label = "NO FACE"
            color = (0, 0, 255)

            wheelchair_command, linear_speed, angular_speed = map_to_wheelchair_command(label)

            values_text = (
                f"jaw: {label}  "
                f"cmd: {wheelchair_command}  "
                f"v: {linear_speed:.2f}  "
                f"w: {angular_speed:.2f}"
            )

            raw_values_text = ""

            if result.face_blendshapes:
                blendshapes = result.face_blendshapes[0]
                scores = {b.category_name: b.score for b in blendshapes}

                jaw_open = scores.get("jawOpen", 0.0)
                jaw_left = scores.get("jawLeft", 0.0)
                jaw_right = scores.get("jawRight", 0.0)

                smooth_open = (
                    SMOOTHING_ALPHA * jaw_open
                    + (1 - SMOOTHING_ALPHA) * smooth_open
                )
                smooth_left = (
                    SMOOTHING_ALPHA * jaw_left
                    + (1 - SMOOTHING_ALPHA) * smooth_left
                )
                smooth_right = (
                    SMOOTHING_ALPHA * jaw_right
                    + (1 - SMOOTHING_ALPHA) * smooth_right
                )

                label, color = classify_jaw(
                    smooth_open,
                    smooth_left,
                    smooth_right
                )

                wheelchair_command, linear_speed, angular_speed = map_to_wheelchair_command(label)

                values_text = (
                    f"jaw: {label}  "
                    f"cmd: {wheelchair_command}  "
                    f"v: {linear_speed:.2f}  "
                    f"w: {angular_speed:.2f}"
                )

                raw_values_text = (
                    f"open: {smooth_open:.2f}  "
                    f"left: {smooth_left:.2f}  "
                    f"right: {smooth_right:.2f}"
                )

            cv2.putText(
                display_frame,
                label,
                (20, 45),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.2,
                (0, 0, 0),
                3
            )

            cv2.putText(
                display_frame,
                values_text,
                (20, 85),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 0),
                2
            )

            cv2.putText(
                display_frame,
                raw_values_text,
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 0),
                2
            )

            cv2.imshow("Jaw Wheelchair Command Demo", display_frame)

            if cv2.waitKey(1) & 0xFF == 27:
                break

    cap.release()
    cv2.destroyAllWindows()
    print("Closed.")


if __name__ == "__main__":
    main()