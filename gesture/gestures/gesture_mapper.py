def map_gesture(lm):
    index_up  = lm[8].y < lm[6].y
    middle_up = lm[12].y < lm[10].y
    ring_up   = lm[16].y < lm[14].y
    pinky_up  = lm[20].y < lm[18].y

    # 🤏 Pinch = select / move cube
    pinch = abs(lm[4].x - lm[8].x) < 0.04
    if pinch:
        return "SELECT"

    # ☝ Add cube
    if index_up and not middle_up and not ring_up and not pinky_up:
        return "ADD"

    # ✊ Delete selected cube
    if not index_up and not middle_up and not ring_up and not pinky_up:
        return "DELETE"

    return "MOVE"
