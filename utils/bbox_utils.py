def get_center_bbox(bbox):
    x1,y1,x2,y2 = bbox
    cx = int((x1 + x2) / 2)
    cy = int((y1 + y2) / 2)

    return cx, cy

def get_bbox_width(bbox):
    x1,_,x2,_ = bbox
    width = int(x2 - x1)

    return width

def measure_distance(p1, p2):
    x1, y1 = p1
    x2, y2 = p2

    distance = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5

    return distance

def measure_xy_distance(p1, p2):
    x1, y1 = p1
    x2, y2 = p2

    x_distance = x2 - x1
    y_distance = y2 - y1

    return x_distance, y_distance

def get_foot_position(bbox):
    x1, y1, x2, y2 = bbox
    return int((x1 + x2) / 2), int(y2)