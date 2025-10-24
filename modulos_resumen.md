# Resumen de Módulos del Proyecto de Análisis de Video Deportivo

Este documento proporciona un resumen de cada módulo del proyecto de análisis de video deportivo, que se enfoca en el seguimiento de jugadores, pelota y análisis de movimiento en videos de fútbol.

## Módulo: camera_movement_estimator

Este módulo se encarga de estimar y corregir el movimiento de la cámara en videos deportivos. Utiliza técnicas de flujo óptico para detectar características visuales en los frames y calcular cuánto se ha movido la cámara entre cada frame. Incluye funcionalidades para ajustar las posiciones de los objetos detectados en función del movimiento de la cámara, lo que mejora la precisión del seguimiento. También proporciona una función para visualizar el movimiento de la cámara en cada frame.

## Módulo: player_ball_assigner

Este módulo se encarga de asignar la posesión del balón a un jugador específico en cada frame. Calcula la distancia entre el balón y los pies de cada jugador para determinar a quién asignar el balón. Tiene un umbral máximo de distancia para considerar que un jugador tiene control del balón. Devuelve el ID del jugador asignado o -1 si no se encuentra ningún jugador dentro del umbral.

## Módulo: speed_and_distance_estimator

Este módulo calcula la velocidad y la distancia recorrida de los jugadores. Utiliza las posiciones transformadas de los jugadores en el espacio del campo para calcular estos valores. Realiza cálculos entre ventanas de frames para determinar la velocidad instantánea en km/h y la distancia acumulada en metros. Incluye funciones para dibujar estos valores sobre el video de salida.

## Módulo: team_assigner

Este módulo se encarga de asignar a cada jugador detectado a uno de los dos equipos presentes en el campo. Utiliza clustering (K-means) para analizar los colores de la camiseta de los jugadores y distinguir entre los dos equipos. La asignación se basa en el análisis del color predominante en la parte superior del bounding box de cada jugador. Incluye un caso especial para el portero, que puede ser identificado por un ID específico.

## Módulo: trackers

Este módulo implementa el sistema de seguimiento de objetos (jugadores, árbitros y balón) en el video. Utiliza el modelo YOLO para la detección de objetos y el algoritmo ByteTrack para el seguimiento entre frames. Incluye funciones para interpolar posiciones del balón en frames donde no se detectó, dibujar anotaciones en el video (elipses para jugadores y árbitros, triángulos para el balón), y visualizar el control de balón por equipo.

## Módulo: utils

Este módulo contiene funciones de utilidad generales para el proyecto:

- bbox_utils: Funciones para calcular el centro de un bounding box, la distancia entre puntos, el ancho de un bounding box y la posición de los pies de un jugador.
- video_utils: Funciones para leer y guardar videos.

## Módulo: view_transformer

Este módulo se encarga de transformar las coordenadas de los objetos detectados del espacio de imagen (píxeles) al espacio del campo de fútbol (metros). Define una transformación de perspectiva basada en puntos clave del campo para realizar esta conversión. Esto permite calcular distancias y posiciones reales en el campo, lo que es esencial para calcular velocidades y distancias recorridas de manera precisa.

## Archivos principales

### main.py
Es el archivo principal que coordina todos los módulos del sistema. Realiza el flujo completo de procesamiento del video: detección y seguimiento de objetos, estimación del movimiento de cámara, asignación de equipos, asignación de posesión del balón, cálculo de velocidades y distancias, y generación del video de salida con todas las anotaciones.