from dronevision.mission import load_route

route = load_route("configs/practice_route.txt")
assert len(route) == 3
for waypoint in route:
    print(waypoint)
