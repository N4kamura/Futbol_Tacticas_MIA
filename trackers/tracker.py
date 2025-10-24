from ultralytics import YOLO
import supervision as sv
import pickle
import os
import cv2
import numpy as np
import pandas as pd

import sys
sys.path.append('../')
from utils import get_center_bbox, get_bbox_width

class Tracker:
    def __init__(self, model_path="models/best.pt"):
        self.model = YOLO(model_path)
        self.tracker = sv.ByteTrack()

    def add_posotion_to_track(self, tracks):
        for object, object_tracks in tracks.items():
            for frame_num, track in enumerate(object_tracks):
                for track_id, track_info in track.items():
                    bbox = track_info['bbox']
                    if object == 'ball':
                        position = get_center_bbox(bbox)
                    else:
                        position = get_center_bbox(bbox)
                    tracks[object][frame_num][track_id]['position'] = position

    def interpolate_ball_positions(self, ball_positions):
        ball_positions = [
            x.get(1, { }).get('bbox', []) for x in ball_positions
        ]
        df_ball_positions = pd.DataFrame(ball_positions, columns = ['x1', 'y1', 'x2', 'y2'])

        # Interpolación de las posiciones faltantes no detectadas
        df_ball_positions = df_ball_positions.interpolate()
        df_ball_positions = df_ball_positions.bfill() # Para los primeros 2 o 3 frames!

        ball_positions = [{1: {"bbox": x}} for x in df_ball_positions.to_numpy().tolist()]
    
        return ball_positions

    def detect_frames(self, frames):
        # Para que no detecte, se predice según batch_size
        batch_size = 20
        detections = []
        for i in range(0, len(frames), batch_size):
            detections_batch = self.model.predict(frames[i:i+batch_size], conf=0.1)
            # NOTE: El arquero será tomado como jugador, por eso se usa predict.
            detections += detections_batch
        return detections

    def get_object_tracks(self, frames, read_from_stub = False, stub_path = None):

        if read_from_stub and stub_path is not None and os.path.exists(stub_path):
            with open(stub_path, "rb") as f:
                tracks = pickle.load(f)
            return tracks    

        detections = self.detect_frames(frames)

        tracks = {
            "players":[], #Ejem: {0: {"bbox": [x1, y1, x2, y2]}, ..., 21: {"bbox": [x1, y1, x2, y2]}} <- Frame 0
            "referees": [],
            "ball": []
        }

        for frame_num, detection in enumerate(detections):
            class_names = detection.names
            class_names_inv = {v:k for k, v in class_names.items()} # NOTE: Se invierte para usarlo en el cambio

            # Convertir a formato de detección de Supervision
            detection_supervision = sv.Detections.from_ultralytics(detection)

            # Arquero -> Jugador
            for object_ind, class_id in enumerate(detection_supervision.class_id):
                if class_names[class_id] == "goalkeeper":
                    detection_supervision.class_id[object_ind] = class_names_inv["player"]

            # Trackeo
            detection_with_tracks = self.tracker.update_with_detections(
                detection_supervision,
            )

            # Guardando los track_id y los xyxy
            tracks["players"].append({})
            tracks["referees"].append({})
            tracks["ball"].append({})

            for frame_detection in detection_with_tracks:
                #0: xyxy, 1: max, 2: conf, 3: classes_id, 4: tracks_id.
                bbox = frame_detection[0].tolist() 
                cls_id = frame_detection[3]
                track_id = frame_detection[4]

                if cls_id == class_names_inv["player"]:
                    tracks["players"][frame_num][track_id] = {"bbox": bbox}

                if cls_id == class_names_inv["referee"]:
                    tracks["referees"][frame_num][track_id] = {"bbox": bbox}

            for frame_detection in detection_supervision:
                bbox = frame_detection[0].tolist()
                cls_id = frame_detection[3]

                if cls_id == class_names_inv["ball"]:
                    tracks["ball"][frame_num][1] = {"bbox": bbox} # 1: Ball

        if stub_path is not None:
            with open(stub_path, "wb") as f:
                pickle.dump(tracks, f)

        return tracks
    
    def draw_ellipse(self, frame, bbox, color, track_id = None):
        y2 = int(bbox[3]) # Es la coordenada Bottom Right
        x_center, _ = get_center_bbox(bbox)
        width = get_bbox_width(bbox)
        
        cv2.ellipse(
            frame,
            center=(x_center, y2),
            axes = (
                int(width), # Eje mayor de elipse
                int(0.35*width), # Eje menor de elipse
            ),
            angle = 0,
            startAngle = -45,
            endAngle = 235,
            color = color,
            thickness = 2,
            lineType = cv2.LINE_4
        )

        # Creación de rectángulo para el ID
        rectangle_width, rectangle_height = 40, 20
        x1_rect = x_center - rectangle_width // 2
        x2_rect = x_center + rectangle_width // 2

        y1_rect = (y2 - rectangle_height // 2) + 15
        y2_rect = (y2 + rectangle_height // 2) + 15

        if track_id is not None:
            cv2.rectangle(
                frame,
                (int(x1_rect), int(y1_rect)),
                (int(x2_rect), int(y2_rect)),
                color,
                cv2.FILLED # Con relleno
            )

            x1_text = x1_rect + 12 # Un padding para centrar el texto
            if track_id > 99:
                x1_text -= 10 # Ajuste para IDs de 3 dígitos

            cv2.putText(
                frame,
                f"J{track_id}",
                (int(x1_text), int(y1_rect + 15)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.4, # Tamaño de fuente
                (0, 0, 0), # Color negro
                2, # Grosor
            )

        return frame

    def draw_triangle(self, frame, bbox, color):
        y = int(bbox[1]) # Es la coordenada Top Left
        x, _ = get_center_bbox(bbox)

        triangle_points = np.array([
            [x, y],
            [x - 10, y - 20],
            [x + 10, y - 20],
        ])
        cv2.drawContours(frame, [triangle_points], 0, color, cv2.FILLED) # Relleno
        cv2.drawContours(frame, [triangle_points], 0, (0, 0, 0), 2) # Bordes

        return frame

    def draw_team_ball_control(self, frame, frame_num, team_ball_control):
        overlay = frame.copy()
        # Dibujar rectángulo semi-transparente en la parte superior
        cv2.rectangle(overlay, (0,0), (frame.shape[1], 30), (255, 255, 255), -1) # -1: Relleno
        alpha = 0.4
        cv2.addWeighted(
            overlay,
            alpha, # Peso del overlay
            frame,
            1 - alpha, # Peso del frame original
            0, # Valor de gamma
            frame 
        )

        team_ball_control_still_frame = team_ball_control[:frame_num + 1]
        # Cálculo del tiempo de control del balón por equipo
        team_1_num_frames = team_ball_control_still_frame[team_ball_control_still_frame == 1].shape[0]
        team_2_num_frames = team_ball_control_still_frame[team_ball_control_still_frame == 2].shape[0]

        total_frames_accumulated = team_1_num_frames + team_2_num_frames + 1e-6 # Evitar división por cero
        team_1 = team_1_num_frames / (total_frames_accumulated)
        team_2 = team_2_num_frames / (total_frames_accumulated)

        cv2.putText(frame, f"Control Equipo Local   : {team_1*100:.2f}%", (10,30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), 3)
        cv2.putText(frame, f"Control Equipo Visitante: {team_2*100:.2f}%", (10,80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), 3)

        return frame

    def draw_annotations(self, video_frames, tracks, team_ball_control):
        output_video_frames = []
        for frame_num, frame in enumerate(video_frames):
            frame = frame.copy() # Evitar modificar el frame original

            player_dict = tracks["players"][frame_num]
            referee_dict = tracks["referees"][frame_num]
            ball_dict = tracks["ball"][frame_num]

            # Dibujar etiqueta de jugadores
            for track_id, player in player_dict.items():
                color = player.get("team_color", (0, 0, 255)) # Default rojo si no tiene team_color

                frame = self.draw_ellipse(
                    frame,
                    player["bbox"],
                    color = color,
                    track_id=track_id,
                )

                # Agregamos el control de la pelota
                if player.get('has_ball', False):
                    frame = self.draw_triangle(
                        frame,
                        player['bbox'],
                        color = (0, 0, 255),
                    )

            # Dibujar etiqueta de árbitros
            for track_id, referee in referee_dict.items():
                frame = self.draw_ellipse(
                    frame,
                    referee["bbox"],
                    color = (0, 0, 100),
                )

            # Dibujar etiqueta del balón
            for track_id, ball in ball_dict.items():
                frame = self.draw_triangle(
                    frame,
                    ball["bbox"],
                    color = (0, 255, 255)
                )

            # Dibujo de estadística del dominio del balón por equipo
            frame = self.draw_team_ball_control(frame, frame_num, team_ball_control)

            output_video_frames.append(frame)
        
        return output_video_frames