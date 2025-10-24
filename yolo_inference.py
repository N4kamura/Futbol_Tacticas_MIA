from ultralytics import YOLO

# Cargar el modelo yolov8x
model = YOLO("models/best.pt")

# Realizar la predicción y guardar el video con detecciones
results = model.predict(
    source="videos/08fd33_4.mp4",
    save=True,
    project="runs/detect",
    name="yolov8x_detection",
    exist_ok=True
)

