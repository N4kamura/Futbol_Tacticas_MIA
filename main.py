from utils import leer_video, guardar_video
from trackers import Tracker
from team_assigner import TeamAssigner
from player_ball_assigner import PlayerBallAssigner
from camera_movement_estimator import CameraMovementEstimator
from view_transformer import ViewTransformer
from speed_and_distance_estimator import SpeedAndDistance_Estimator

import numpy as np

def main():
    # Lectura de video
    video_frames = leer_video("videos/08fd33_4.mp4")

    # Instanciado del Tracker
    tracker = Tracker()
    tracks = tracker.get_object_tracks(
        video_frames,
        read_from_stub=True,
        stub_path="stubs/tracks_stub.pkl"
        )
    
    # Posiciones de los tracks
    tracker.add_posotion_to_track(tracks)

    # Estimación del movimiento de cámara
    camera_movement_estimator = CameraMovementEstimator(video_frames[0])
    camera_movement_per_frame = camera_movement_estimator.get_camera_movement(
        video_frames,
        read_from_stub=True,
        stub_path="stubs/camera_movement_stub.pkl"
    )

    camera_movement_estimator.add_adjust_positions_to_tracks(tracks, camera_movement_per_frame)

    # Visualización de la transformación de pixel a metros
    view_transformer = ViewTransformer()
    view_transformer.add_transformed_position_to_tracks(tracks)
    
    # Interpolación de las posiciones de la pelota
    tracks["ball"] = tracker.interpolate_ball_positions(tracks["ball"])
    
    # Estimador de velocidad y distancia
    speed_and_distance_estimator = SpeedAndDistance_Estimator()
    speed_and_distance_estimator.add_speed_and_distance_to_tracks(tracks)


    # Asignación de equipos
    team_assigner = TeamAssigner()
    team_assigner.assign_team_color( # Asignar colores de equipo a los jugadores detectados en el frame 0
        video_frames[0],
        tracks['players'][0],
        )
    
    for frame_number, player_tracks in enumerate(tracks['players']):
        for player_id, track in player_tracks.items():
            team = team_assigner.get_player_team(
                video_frames[frame_number],
                track['bbox'],
                player_id,
                )
            
            # Actualiza el diccionario con el team asignado
            tracks['players'][frame_number][player_id]['team'] = team

            # Actualiza el color del equipo en el diccionario
            tracks['players'][frame_number][player_id]['team_color'] = team_assigner.team_colors[team]

    # Asignación de quién maneja la pelota
    player_assigner = PlayerBallAssigner()
    team_ball_control = []
    for frame_num, player_track in enumerate(tracks['players']):
        ball_bbox = tracks['ball'][frame_num][1]['bbox'] # 1: Track ID
        assigned_player = player_assigner.assign_ball_to_player(
            player_track,
            ball_bbox
        )

        if assigned_player != -1: # Si encontró a uno que domina la pelota
            tracks['players'][frame_num][assigned_player]['has_ball'] = True

            # Se indica si en el frame_num el equipo controla la pelota
            team_ball_control.append(
                tracks['players'][frame_num][assigned_player]['team']
            )
        else:
            # Si hay un pase o tiro largo, se mantiene el control del equipo anterior
            team_ball_control.append(team_ball_control[-1])
    team_ball_control = np.array(team_ball_control)

    # Dibujar video de salida
    # > Dibujar tracks de objetos
    output_video_frames = tracker.draw_annotations(video_frames, tracks, team_ball_control)

    # > Dibujar movimiento de cámara
    output_video_frames = camera_movement_estimator.draw_camera_movement(
        output_video_frames,
        camera_movement_per_frame
    )

    # > Dibujar la velocidad y distancia
    speed_and_distance_estimator.draw_speed_and_distance(output_video_frames, tracks)

    # Guardar el video
    guardar_video(output_video_frames, "salidas/processed_video.avi")

if __name__ == "__main__":
    main()