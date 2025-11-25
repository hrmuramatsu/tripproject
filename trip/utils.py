import math

# --- 距離計算（Haversine） ---
def haversine(lat1, lon1, lat2, lon2):
    R = 6371  # 地球の半径（km）
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))

    return R * c


# --- 最適ルート（貪欲法） ---
def make_route(spots):
    spots = list(spots)

    if not spots:
        return []

    route = [spots.pop(0)]  # 最初をスタート地点に

    while spots:
        last = route[-1]
        nearest = min(
            spots,
            key=lambda s: haversine(last.latitude, last.longitude, s.latitude, s.longitude)
        )
        route.append(nearest)
        spots.remove(nearest)

    return route


# --- スタート地点に対応した距離付きルート生成 ---
def make_route_with_distance(spots):
    if not spots:
        return [], [], 0

    route = [spots[0]]
    rest = spots[1:]

    distances = []
    total_distance = 0

    while rest:
        last = route[-1]

        # 最近傍スポットを選ぶ
        nearest = min(
            rest,
            key=lambda s: haversine(
                last.latitude, last.longitude,
                s.latitude, s.longitude
            )
        )

        # 距離計算
        dist = haversine(
            last.latitude, last.longitude,
            nearest.latitude, nearest.longitude
        )

        distances.append(round(dist, 2))
        total_distance += dist

        route.append(nearest)
        rest.remove(nearest)

    return route, distances, round(total_distance, 2)
# -----------------------------------------
# A: 移動時間計算（徒歩/自転車/車）
# -----------------------------------------

def travel_time_km(distance_km, mode="car"):
    """
    移動手段に応じて時間を算出
    mode: 'walk', 'bike', 'car'
    return: 時間（時間単位）
    """

    speeds = {
        "walk": 4,   # km/h
        "bike": 15,  # km/h
        "car": 40,   # km/h
    }

    speed = speeds.get(mode, 40)
    return distance_km / speed


# -----------------------------------------
# C: 滞在時間 + 移動時間込みルート作成
# -----------------------------------------

import math

def make_route_with_time_and_stay(spots, mode="car"):
    import math

    speed_table = {
        "car": 40,
        "walk": 4,
        "bicycle": 15,
    }
    speed = speed_table.get(mode, 40)

    # ---- ルートが0または1件の時：安全に返す ----
    if len(spots) <= 1:
        route = []
        for s in spots:
            route.append({
                "name": s.name,
                "latitude": s.latitude,
                "longitude": s.longitude,
                "stay": getattr(s, "stay_time", 0),
            })
        return route, [], [], [route[0]["stay"]] if route else [], 0, route[0]["stay"] if route else 0

    # ---- 通常処理 ----
    route = []
    for s in spots:
        route.append({
            "name": s.name,
            "latitude": s.latitude,
            "longitude": s.longitude,
            "stay": getattr(s, "stay_time", 0),
        })

    distances = []
    move_times = []
    stay_times = []
    total_distance = 0
    total_time = 0

    for i in range(len(route) - 1):
        lat1, lon1 = route[i]["latitude"], route[i]["longitude"]
        lat2, lon2 = route[i+1]["latitude"], route[i+1]["longitude"]

        dist = haversine(lat1, lon1, lat2, lon2)
        distances.append(round(dist, 2))

        move_min = (dist / speed) * 60
        move_times.append(round(move_min))

        stay_min = route[i]["stay"]
        stay_times.append(stay_min)

        total_distance += dist
        total_time += move_min + stay_min

    stay_times.append(route[-1]["stay"])
    total_time += route[-1]["stay"]

    return (
        route,
        distances,
        move_times,
        stay_times,
        round(total_distance, 2),
        round(total_time, 1)
    )
