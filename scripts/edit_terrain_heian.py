"""現代DEMから現代の盛土（国道・線路・堤防）だけを除いた推定地形を作る試作。

方法:
- OpenStreetMapの国道・主要道・線路の線に沿った帯だけを対象にする
- 江戸川の堤防は、低地の中で帯状に高い部分を対象にする
- 対象部分は周囲の高さで補間し、元の高さより低くなる場合だけ置き換える
台地など対象外の地形は一切変更しない。
元の data/terrain.json は変更せず、data/terrain_heian.json を生成する。
"""
import json
import numpy as np
from scipy import ndimage

src = json.load(open('data/terrain.json'))
h = np.array(src['elevation_m'], dtype=float)
rows, cols = h.shape
b = src['bounds']

def to_cell(lon, lat):
    c = (lon - b['west']) / (b['east'] - b['west']) * (cols - 1)
    r = (lat - b['south']) / (b['north'] - b['south']) * (rows - 1)
    return r, c

mask = np.zeros_like(h, dtype=bool)
for path in ['data/osm/roads_rail.json', 'data/osm/water_embankment.json']:
    data = json.load(open(path))
    for e in data['elements']:
        tags = e.get('tags', {})
        if tags.get('natural') == 'water':
            continue
        # 帯の半幅（セル数、1セル約5m）
        half = 3 if tags.get('highway') else 2
        geom = e.get('geometry') or []
        pts = [to_cell(p['lon'], p['lat']) for p in geom]
        for (r1, c1), (r2, c2) in zip(pts, pts[1:]):
            steps = int(max(abs(r2 - r1), abs(c2 - c1))) + 1
            for i in range(steps + 1):
                r = round(r1 + (r2 - r1) * i / steps)
                c = round(c1 + (c2 - c1) * i / steps)
                mask[max(0, r-half):max(0, min(rows, r+half+1)), max(0, c-half):max(0, min(cols, c+half+1))] = True

# 江戸川の堤防: 西側低地で、周囲より帯状に高い部分
lon_grid = np.linspace(b['west'], b['east'], cols)[None, :]
west = np.broadcast_to(lon_grid < 139.897, h.shape)
levee = west & (h > 5) & (h < 16)
levee = ndimage.binary_opening(levee, np.ones((3, 3)))
mask |= ndimage.binary_dilation(levee, np.ones((5, 5)))

# 対象部分を、対象外の最寄りセルの高さで補間する
_, indices = ndimage.distance_transform_edt(mask, return_indices=True)
filled = h[tuple(indices)]
filled = ndimage.gaussian_filter(filled, 1.5)
edited = h.copy()
lower = mask & (filled < h - 0.5)
edited[lower] = filled[lower]

out = dict(src)
out['name'] = '平安風推定地形（試作）'
out['source'] = '国土地理院DEM5Aから現代の盛土（国道・線路・堤防）だけを除去した推定'
out['elevation_m'] = [[round(float(v), 2) for v in row] for row in edited]
out['note'] = '試作: OpenStreetMapの道路・線路と江戸川堤防の帯だけを周囲の高さで補間。平安時代の復元ではなく推定。'
json.dump(out, open('data/terrain_heian.json', 'w'), ensure_ascii=False)
diff = h - edited
print(f"changed cells: {lower.sum()} / {h.size} ({lower.mean()*100:.1f}%)")
print(f"max lowered: {diff.max():.1f}m, mean lowered: {diff[lower].mean():.1f}m")
