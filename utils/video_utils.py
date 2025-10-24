import cv2

def leer_video(ruta_video: str):
    cap = cv2.VideoCapture(ruta_video)
    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)

    return frames

def guardar_video(salida_video_frames, salida_video_path):
    fourcc = cv2.VideoWriter_fourcc(*'XVID')
    out = cv2.VideoWriter(
        salida_video_path,
        fourcc,
        24,
        (salida_video_frames[0].shape[1], salida_video_frames[0].shape[0])
    )

    for frame in salida_video_frames:
        out.write(frame)

    out.release()