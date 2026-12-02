bool is_yellow(int h, int s, int v) {
    return h >= 22 && h <= 45 && s >= 120 && s <= 255 && v >= 100 && v <= 255;
}
