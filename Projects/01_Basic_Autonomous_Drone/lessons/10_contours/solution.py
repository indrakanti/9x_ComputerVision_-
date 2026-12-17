def center(x, y, w, h):
    if w <= 0 or h <= 0:
        raise ValueError('Invalid size')
    return x + (w - 1) / 2, y + (h - 1) / 2
