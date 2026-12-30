import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');

async function readJson(path) {
  return JSON.parse(await readFile(join(root, path), 'utf8'));
}

const [template, terrain, landuse, markers] = await Promise.all([
  readFile(join(root, 'src/viewer.html'), 'utf8'),
  readJson('data/terrain.json'),
  readJson('data/landuse.json'),
  readJson('data/markers.json'),
]);

const data = { terrain, landUse: landuse.landUse, markers };
if (!template.includes('__DATA_JSON__')) {
  throw new Error('src/viewer.html に __DATA_JSON__ が見つかりません');
}
const html = template.replace('__DATA_JSON__', JSON.stringify(data));

await mkdir(join(root, 'dist'), { recursive: true });
await writeFile(join(root, 'dist/ishiyo_no_sato_3d_map.html'), html);
await writeFile(join(root, 'dist/index.html'), html);
console.log('dist/ishiyo_no_sato_3d_map.html と dist/index.html を生成しました');
