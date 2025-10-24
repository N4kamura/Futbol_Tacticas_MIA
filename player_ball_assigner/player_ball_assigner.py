import sys
sys.path.append('../')
from utils import get_center_bbox, measure_distance

class PlayerBallAssigner():
    def __init__(self):
        self.max_player_distance = 70

    def assign_ball_to_player(self, players, ball_bbox):
        ball_position = get_center_bbox(ball_bbox)

        minimum_distance = float('inf')
        assigned_player = -1 # Ningún jugador asignado aún

        for player_id, player in players.items():
            player_bbox = player['bbox']

            distance_left_foot = measure_distance(
                (player_bbox[0], player_bbox[-1]),
                ball_position
            )
            distance_right_foot = measure_distance(
                (player_bbox[2], player_bbox[-1]),
                ball_position
            )

            distance = min(distance_left_foot, distance_right_foot)

            if distance < self.max_player_distance:
                if distance < minimum_distance:
                    minimum_distance = distance
                    assigned_player = player_id
        
        return assigned_player