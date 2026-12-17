def decide(coverage, clipped=False):
    if coverage is None or clipped or not 0 < coverage <= 100:
        return 'HOLD'
    return 'STOP' if coverage >= 30 else 'APPROACH'
