"""現代DEMから細い盛土（道路・線路・堤防）を除いた推定地形を作る試作。

方法: 形態学的オープニング（半径5セル=25mの円盤）で、幅の狭い
尾根状の盛土だけを取り除く。台地のような広い地形は残る。
元の data/terrain.json は変更せず、data/terrain_heian.json を生成する。
"""
import json
import numpy as np
from scipy import ndimage

src = json.load(open('data/terrain.json'))
h = np.array(src['elevation_m'], dtype=float)

y, x = np.ogrid[-5:6, -5:6]
disk = x * x + y * y <= 25
opened = ndimage.grey_opening(h, footprint=disk)
diff = h - opened
mask = diff > 1.0
edited = h.copy()
edited[mask] = opened[mask]
# 置き換えた部分だけ軽く平滑化して段差をならす
smooth = ndimage.gaussian_filter(edited, 1.0)
edited[mask] = smooth[mask]

out = dict(src)
out['name'] = '平安風推定地形（試作）'
out['source'] = '国土地理院DEM5Aから細い盛土を除去した推定'
out['elevation_m'] = [[round(float(v), 2) for v in row] for row in edited]
out['note'] = '試作: 幅の狭い盛土（道路・線路・堤防）を形態学的オープニングで除去。平安時代の復元ではなく推定。'
json.dump(out, open('data/terrain_heian.json', 'w'), ensure_ascii=False)
print(f"changed cells: {mask.sum()} / {h.size} ({mask.mean()*100:.1f}%)")
print(f"max lowered: {diff[mask].max():.1f}m, mean lowered: {diff[mask].mean():.1f}m")
print(f"elevation range: {edited.min():.2f}..{edited.max():.2f} (orig {h.min():.2f}..{h.max():.2f})")
