"""小野遺跡〜戸定邸の最短ルートを導き出す。

条件: 隣のセルとの高さの差が0.6m以内（歩行の段差条件1.2mの半分）。
地形は平安風推定地形（data/terrain_heian.json）を使う。
結果を data/route.json に保存する。
"""
import heapq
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

start = cell(markers['ono'])
goal = cell(markers['tojo'])
limit = 0.6
dist = {start: 0.0}
prev = {}
pq = [(0.0, start)]
while pq:
    d, u = heapq.heappop(pq)
    if u == goal:
        break
    if d > dist.get(u, 1e18):
        continue
    r, c = u
    for dr, dc in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
        v = (r + dr, c + dc)
        if not (0 <= v[0] < rows and 0 <= v[1] < cols):
            continue
        if abs(h[v[0]][v[1]] - h[r][c]) > limit:
            continue
        nd = d + math.hypot(dr, dc)
        if nd < dist.get(v, 1e18):
            dist[v] = nd
            prev[v] = u
            heapq.heappush(pq, (nd, v))

path = [goal]
while path[-1] != start:
    path.append(prev[path[-1]])
path = path[::-1]
out = {
    'name': '小野遺跡〜戸定邸 最短ルート（試作）',
    'step_limit_m': limit,
    'terrain': 'terrain_heian.json',
    'length_m_approx': round(dist[goal] * 5),
    'cells': [[r, c] for r, c in path],
}
json.dump(out, open('data/route.json', 'w'), ensure_ascii=False)
print(f"cells={len(path)} length~{out['length_m_approx']}m")
