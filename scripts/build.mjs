import { copyFile, mkdir, readFile, writeFile, cp } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');

async function readJson(path) {
  return JSON.parse(await readFile(join(root, path), 'utf8'));
}

const [template, terrain, terrainHeian, route, houses, markers, stream, paddy, field] = await Promise.all([
  readFile(join(root, 'src/viewer.html'), 'utf8'),
  readJson('data/terrain.json'),
  readJson('data/terrain_heian.json'),
  readJson('data/route.json'),
  readJson('data/houses.json'),
  readJson('data/markers.json'),
  readJson('data/stream.json'),
  readJson('data/paddy.json'),
  readJson('data/field.json'),
]);

const data = { terrain, terrainHeian, route, houses, markers, stream, paddy, field };
if (!template.includes('__DATA_JSON__')) {
  throw new Error('src/viewer.html に __DATA_JSON__ が見つかりません');
}
const html = template.replace('__DATA_JSON__', JSON.stringify(data));

await mkdir(join(root, 'dist'), { recursive: true });
await writeFile(join(root, 'dist/ishiyo_no_sato_3d_map.html'), html);
await writeFile(join(root, 'dist/index.html'), html);
await copyFile(join(root, 'sitemap.xml'), join(root, 'dist/sitemap.xml'));
await copyFile(join(root, 'llms.txt'), join(root, 'dist/llms.txt'));
await cp(join(root, 'assets'), join(root, 'dist/assets'), { recursive: true });
console.log('dist/ishiyo_no_sato_3d_map.html、dist/index.html、dist/sitemap.xml、dist/llms.txt を生成しました');
