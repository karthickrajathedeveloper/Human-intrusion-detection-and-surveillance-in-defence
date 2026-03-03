def detect_loitering(track_history, threshold=50):
    """
    Simple loitering detection.
    If a tracked object stays within small movement range for many frames.
    """
    if len(track_history) < threshold:
        return False

    x_positions = [p[0] for p in track_history]
    y_positions = [p[1] for p in track_history]

    if max(x_positions) - min(x_positions) < 30 and \
       max(y_positions) - min(y_positions) < 30:
        return True

    return False