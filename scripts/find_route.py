"""4か所（小野遺跡・戸定邸・北東の角・南の辺）を最短ルートの道でつなぐ。

条件: 隣のセルとの高さの差が0.6m以内（歩行の段差条件1.2mの半分）。
地形は平安風推定地形（data/terrain_heian.json）。
南の辺の地点は、他の3か所への距離の合計が最小になる場所を選ぶ。
本道は小野遺跡〜北東の角と小野遺跡〜南の辺。戸定邸へは本道の途中から最短で分かれる。
結果を data/route.json に保存する。
"""
import heapq
import itertools
import json
import math

src = json.load(open('data/terrain_heian.json'))
h = src['elevation_m']
rows, cols = src['height'], src['width']
b = src['bounds']
markers = json.load(open('data/markers.json'))

def cell(m):
    c = round((m['longitude'] - b['west']) / (b['east'] - b['west']) * (cols - 1))
    r = round((m['latitude'] - b['south']) / (b['north'] - b['south']) * (rows - 1))
    return r, c

LIMIT = 0.6

def dijkstra(start):
    dist = {start: 0.0}
    prev = {}
    pq = [(0.0, start)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e18):
            continue
        r, c = u
        for dr, dc in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
            v = (r + dr, c + dc)
            if not (0 <= v[0] < rows and 0 <= v[1] < cols):
                continue
            if abs(h[v[0]][v[1]] - h[r][c]) > LIMIT:
                continue
            nd = d + math.hypot(dr, dc)
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    return dist, prev

points = {
    'ono': cell(markers['ono']),
    'tojo': cell(markers['tojo']),
    'northeast': (rows - 1, cols - 1),
}
searches = {name: dijkstra(p) for name, p in points.items()}

# 南の辺で、他の3か所への距離の合計が最小の地点
best = None
for c in range(cols):
    vals = [searches[name][0].get((0, c)) for name in points]
    if all(v is not None for v in vals) and (best is None or sum(vals) < best[0]):
        best = (sum(vals), c)
points['south'] = (0, best[1])
searches['south'] = dijkstra(points['south'])

def path_between(a, bname):
    prev = searches[a][1]
    path = [points[bname]]
    while path[-1] != points[a]:
        path.append(prev[path[-1]])
    return path

cells = set()
segments = []
# 本道: 小野遺跡〜北東の角、小野遺跡〜南の辺
for a, bname in [('ono', 'northeast'), ('ono', 'south')]:
    cells.update(path_between(a, bname))
    segments.append({'from': a, 'to': bname,
                     'length_m_approx': round(searches[a][0][points[bname]] * 5)})

# 戸定邸へは、本道の途中から一番短く分かれる道を通す
dist_tojo, prev_tojo = searches['tojo']
branch_cell = min(cells, key=lambda cell: dist_tojo[cell])
branch_path = [branch_cell]
while branch_path[-1] != points['tojo']:
    branch_path.append(prev_tojo[branch_path[-1]])
cells.update(branch_path)
segments.append({'from': 'road', 'to': 'tojo',
                 'length_m_approx': round(dist_tojo[branch_cell] * 5),
                 'branch_cell': list(branch_cell)})

out = {
    'name': '小野遺跡・戸定邸・北東の角・南の辺をつなぐ道（試作）',
    'step_limit_m': LIMIT,
    'terrain': 'terrain_heian.json',
    'points': {name: list(p) for name, p in points.items()},
    'segments': segments,
    'cells': sorted([list(c) for c in cells]),
}
json.dump(out, open('data/route.json', 'w'), ensure_ascii=False)
print(points)
print(segments, 'cells=', len(cells))
