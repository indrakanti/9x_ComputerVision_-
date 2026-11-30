def decide(coverage: float) -> str:
    if not 0 <= coverage <= 100:
        raise ValueError("Coverage must be between 0 and 100")
    return "STOP" if coverage >= 30 else "FORWARD"
