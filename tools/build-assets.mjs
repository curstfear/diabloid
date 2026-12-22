// Собирает assets/ из CC0-паков KayKit. Запуск: node tools/build-assets.mjs <папка с клонами паков>
// Нужны: @gltf-transform/core, @gltf-transform/functions, @gltf-transform/extensions, sharp
import { NodeIO, Document } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { resample, prune, dedup, mergeDocuments, unpartition } from '@gltf-transform/functions';
import sharp from 'sharp';
import fs from 'fs';
import zlib from 'zlib';

const SRC = process.argv[2], OUT = new URL('../assets/', import.meta.url).pathname;
const P = {
  adv: `${SRC}/KayKit-Character-Pack-Adventures-1.0/r/addons/kaykit_character_pack_adventures`,
  ske: `${SRC}/KayKit-Character-Pack-Skeletons-1.0/r/addons/kaykit_character_pack_skeletons`,
  dun: `${SRC}/KayKit-Dungeon-Remastered-1.0/r/addons/kaykit_dungeon_remastered`,
  hal: `${SRC}/KayKit-Halloween-Bits-1.0/r/addons/kaykit_halloween_bits`,
};
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);

// ---------- атлас текстур: 4x2 ячейки по 512 ----------
const CELL = { barbarian: 0, knight: 1, mage: 2, rogue: 3, skeleton: 4, dungeon: 5, halloween: 6, glow: 7 };
const TEX = {
  barbarian: `${P.adv}/Textures/barbarian_texture.png`, knight: `${P.adv}/Textures/knight_texture.png`,
  mage: `${P.adv}/Textures/mage_texture.png`, rogue: `${P.adv}/Textures/rogue_texture.png`,
  skeleton: `${P.ske}/Textures/skeleton_texture.png`, dungeon: `${P.dun}/Assets/texture/dungeon_texture.png`,
  halloween: `${P.hal}/Assets/textures/halloweenbits_texture.png`,
};
const rgb2hsl = (r, g, b) => { r /= 255; g /= 255; b /= 255; const M = Math.max(r, g, b), m = Math.min(r, g, b), l = (M + m) / 2, d = M - m; let h = 0, s = 0; if (d) { s = l > .5 ? d / (2 - M - m) : d / (M + m); h = M === r ? (g - b) / d + (g < b ? 6 : 0) : M === g ? (b - r) / d + 2 : (r - g) / d + 4; h *= 60; } return [h, s, l]; };
const hsl2rgb = (h, s, l) => { h = ((h % 360) + 360) % 360 / 360; const q = l < .5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q; const f = t => { t = (t + 1) % 1; return t < 1 / 6 ? p + (q - p) * 6 * t : t < .5 ? q : t < 2 / 3 ? p + (q - p) * (2 / 3 - t) * 6 : p; }; return [f(h + 1 / 3), f(h), f(h - 1 / 3)].map(x => Math.round(x * 255)); };
const warm = h => h < 55 || h > 340;
// мрачная перекраска мультяшных палитр
const GRADE = {
  barbarian: (h, s, l) => [warm(h) ? h : 200, s * .62, Math.pow(l, 1.25) * .92],
  knight: (h, s, l) => [h > 180 && h < 260 ? 355 : h, s * .6, Math.pow(l, 1.3) * .9],
  mage: (h, s, l) => [h > 200 && h < 330 ? 222 : h, s * .62, Math.pow(l, 1.3) * .95],
  rogue: (h, s, l) => [h > 80 && h < 190 ? 105 : h, s * .5, Math.pow(l, 1.25) * .9],
  skeleton: (h, s, l) => [h, s * .6, Math.pow(l, 1.2) * .92],
  dungeon: (h, s, l) => [h, s * .6, Math.pow(l, 1.25) * .9],
  halloween: (h, s, l) => (h > 8 && h < 55 && s > .55 && l > .3) ? [95 + h * .3, s * .22, l * .3] : [h, s * .55, Math.pow(l, 1.3) * .85],
};
async function atlas() {
  const S = 512, comps = [];
  for (const [k, f] of Object.entries(TEX)) {
    const { data, info } = await sharp(f).removeAlpha().resize(S, S).raw().toBuffer({ resolveWithObject: true });
    for (let i = 0; i < data.length; i += 3) { const [h, s, l] = GRADE[k](...rgb2hsl(data[i], data[i + 1], data[i + 2])); const c = hsl2rgb(h, Math.min(1, s), Math.min(1, l)); data[i] = c[0]; data[i + 1] = c[1]; data[i + 2] = c[2]; }
    comps.push({ input: data, raw: { width: S, height: S, channels: 3 }, left: (CELL[k] % 4) * S, top: (CELL[k] >> 2) * S });
  }
  await sharp({ create: { width: S * 4, height: S * 2, channels: 3, background: '#fff' } }).composite(comps).webp({ quality: 92, smartSubsample: true }).toFile(OUT + 'atlas.webp');
}
function remapUV(doc, cellOf) {
  const seen = new Set();
  for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) {
    const uv = p.getAttribute('TEXCOORD_0'); if (!uv || seen.has(uv)) continue; seen.add(uv);
    const mat = p.getMaterial()?.getName() || ''; const c = CELL[/glow/i.test(mat) ? 'glow' : cellOf(mat)];
    const a = Float32Array.from(uv.getArray());
    for (let i = 0; i < a.length; i += 2) {
      const u = c === 7 ? .5 : Math.min(.997, Math.max(.003, a[i])), v = c === 7 ? .5 : Math.min(.997, Math.max(.003, a[i + 1]));
      a[i] = (c % 4 + u) / 4; a[i + 1] = ((c >> 2) + v) / 2;
    }
    uv.setArray(a); p.setMaterial(null);
  }
  doc.getRoot().listMaterials().forEach(m => m.dispose()); doc.getRoot().listTextures().forEach(t => t.dispose());
}
const dropAnim = a => { a.listChannels().forEach(c => c.dispose()); a.listSamplers().forEach(x => x.dispose()); a.dispose(); };
const save = async (doc, name) => { await doc.transform(unpartition()); const b = zlib.gzipSync(await io.writeBinary(doc), { level: 9 }); fs.writeFileSync(OUT + name + '.glb.gz', b); console.log(name, (b.length / 1024 | 0) + 'KB'); };

// ---------- персонажи ----------
const CHARS = {
  barbarian: [P.adv, 'Barbarian', 'barbarian'], knight: [P.adv, 'Knight', 'knight'], mage: [P.adv, 'Mage', 'mage'], rogue: [P.adv, 'Rogue_Hooded', 'rogue'],
  sk_minion: [P.ske, 'Skeleton_Minion', 'skeleton'], sk_warrior: [P.ske, 'Skeleton_Warrior', 'skeleton'], sk_rogue: [P.ske, 'Skeleton_Rogue', 'skeleton'], sk_mage: [P.ske, 'Skeleton_Mage', 'skeleton'],
};
async function chars() {
  const all = new Document();
  for (const [id, [pack, file, cell]] of Object.entries(CHARS)) {
    const d = await io.read(`${pack}/Characters/gltf/${file}.glb`);
    d.getRoot().listAnimations().forEach(dropAnim);
    remapUV(d, () => cell);
    // оружие берём отдельно (из Assets)
    for (const n of d.getRoot().listNodes()) if (n.getMesh() && /^handslot/.test(n.getParentNode()?.getName() || '')) { n.getParentNode().removeChild(n); n.dispose(); }
    await d.transform(prune({ keepLeaves: true }));
    const sc = d.getRoot().listScenes()[0]; const wrap = d.createNode('CHAR_' + id); sc.listChildren().forEach(c => { wrap.addChild(c); }); sc.addChild(wrap);
    mergeDocuments(all, d);
  }
  const root = all.getRoot(), s0 = root.listScenes()[0];
  root.listScenes().slice(1).forEach(s => { s.listChildren().forEach(c => s0.addChild(c)); s.dispose(); });
  await all.transform(dedup());
  await save(all, 'chars');
}

// ---------- анимации ----------
const CLIPS = `Idle 2H_Melee_Idle Unarmed_Idle Idle_Combat Running_A Running_B Running_C Walking_A Walking_D_Skeletons Walking_Backwards
1H_Melee_Attack_Chop 1H_Melee_Attack_Slice_Diagonal 1H_Melee_Attack_Slice_Horizontal 1H_Melee_Attack_Jump_Chop 1H_Melee_Attack_Stab
2H_Melee_Attack_Chop 2H_Melee_Attack_Slice 2H_Melee_Attack_Spin 2H_Melee_Attack_Spinning 1H_Ranged_Shoot 2H_Ranged_Shoot 2H_Ranged_Aiming
Spellcast_Shoot Spellcast_Raise Spellcast_Long Spellcast_Summon Spellcasting Throw Block Blocking Cheer Dodge_Forward Jump_Full_Short Jump_Idle Jump_Land
Hit_A Hit_B Death_A Death_B Death_C_Skeletons Death_C_Skeletons_Resurrect Spawn_Ground_Skeletons Skeletons_Awaken_Floor Skeletons_Awaken_Standing Spawn_Air
Taunt Taunt_Longer Use_Item Dualwield_Melee_Attack_Slice Unarmed_Melee_Attack_Punch_A Sit_Floor_Idle`.split(/\s+/);
async function anims() {
  const d = await io.read(`${P.ske}/Characters/gltf/Skeleton_Warrior.glb`); const r = d.getRoot();
  for (const a of r.listAnimations()) {
    if (!CLIPS.includes(a.getName())) { dropAnim(a); continue; }
    for (const c of a.listChannels()) { const n = c.getTargetNode()?.getName() || ''; if (/IK|control|heel/.test(n) || c.getTargetPath() === 'scale') c.dispose(); }
  }
  r.listSkins().forEach(s => s.dispose()); r.listMeshes().forEach(m => m.dispose()); r.listMaterials().forEach(m => m.dispose()); r.listTextures().forEach(m => m.dispose());
  await d.transform(resample({ tolerance: 6e-4 }), prune({ keepLeaves: true }), dedup());
  console.log('clips', r.listAnimations().length, CLIPS.filter(c => !r.listAnimations().some(a => a.getName() === c)));
  await save(d, 'anims');
}

// ---------- окружение ----------
const DUN = `wall wall_cracked wall_arched wall_gated wall_broken pillar pillar_decorated barrel_large barrel_small box_large box_small crates_stacked chest chest_gold torch_mounted candle_lit candle_thin_lit candle_triple
rubble_large rubble_half table_long_broken table_medium_broken column coin_stack_small coin_stack_medium barrier_column banner_red banner_shield_red banner_thin_red banner_patternA_red keg trunk_medium_A floor_tile_big_grate sword_shield_broken floor_tile_small_weeds_A`.split(/\s+/);
const HAL = `arch arch_gate bench bone_A bone_B bone_C coffin coffin_decorated crypt fence fence_broken fence_pillar grave_A grave_A_destroyed grave_B gravemarker_A gravemarker_B gravestone lantern_standing plaque plaque_candles post_lantern post_skull ribcage shrine shrine_candles skull skull_candle tree_dead_large tree_dead_medium tree_dead_small tree_pine_orange_large tree_pine_orange_medium`.split(/\s+/);
async function props() {
  const all = new Document();
  const add = async (file, name, cell) => {
    const d = await io.read(file); d.getRoot().listAnimations().forEach(dropAnim); remapUV(d, () => cell);
    const sc = d.getRoot().listScenes()[0], w = d.createNode('P_' + name); sc.listChildren().forEach(c => w.addChild(c)); sc.addChild(w); mergeDocuments(all, d);
  };
  for (const n of DUN) { const f = [`${n}.gltf.glb`, `${n}.glb`].map(x => `${P.dun}/Assets/gltf/${x}`).find(fs.existsSync); if (!f) { console.log('нет', n); continue; } await add(f, n, 'dungeon'); }
  for (const n of HAL) await add(`${P.hal}/Assets/gltf/${n}.gltf`, 'h_' + n, 'halloween');
  const W = { [`${P.adv}/Assets/gltf`]: { axe_1handed: 'barbarian', axe_2handed: 'barbarian', sword_1handed: 'knight', sword_2handed: 'knight', shield_spikes: 'knight', shield_square: 'knight', shield_round: 'knight', shield_badge: 'knight', dagger: 'rogue', crossbow_1handed: 'rogue', crossbow_2handed: 'rogue', wand: 'mage', staff: 'mage', arrow: 'rogue' }, [`${P.ske}/Assets/gltf`]: { Skeleton_Axe: 'skeleton', Skeleton_Blade: 'skeleton', Skeleton_Crossbow: 'skeleton', Skeleton_Staff: 'skeleton', Skeleton_Shield_Large_A: 'skeleton', Skeleton_Shield_Small_A: 'skeleton' } };
  for (const [dir, m] of Object.entries(W)) for (const [n, cell] of Object.entries(m)) await add(`${dir}/${n}.gltf`, 'w_' + n, cell);
  const root = all.getRoot(), s0 = root.listScenes()[0];
  root.listScenes().slice(1).forEach(s => { s.listChildren().forEach(c => s0.addChild(c)); s.dispose(); });
  await all.transform(dedup(), prune());
  await save(all, 'props');
}
await atlas(); await chars(); await anims(); await props();
