from dronevision.basics import target_percentage

coverage = target_percentage(30, 100)
print(f"Target coverage: {coverage:.1f}%")
print("STOP" if coverage >= 30 else "FORWARD")
