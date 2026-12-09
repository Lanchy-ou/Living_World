import type { Language } from "./watch.ts";

// Strings of the entity inspector (FE-06). Identifiers and descriptor words come from the
// replay; a name or word this table does not know is shown as recorded.
const en = {
  title: "Entities",
  heading: (tick: number) => `Entities at tick ${tick}`,
  none: "This frame has no entity rows.",
  language: "Language",
  chinese: "中文",
  english: "EN",
  groups: { tile: "On the map", held: "Held by a resident", in: "Inside a site" },
  pick: "Pick a row to see what a resident there would see.",
  gone: "The picked row is not in this frame.",
  name: "Name",
  place: "Place",
  noWords: "No visible words.",
  onTile: (x: number, y: number) => `On tile (${x}, ${y})`,
  heldBy: (who: string, x: number, y: number) => `Held by ${who} at (${x}, ${y})`,
  inside: (what: string, x: number, y: number) => `In the ${what.toLowerCase()} at (${x}, ${y})`,
  /** A deposit is told apart by its material, and so is a cord by its fibre. */
  deposits: { clay: "Clay bank", grass: "Grass patch", stone: "Stone outcrop", flint: "Flint scatter",
    wood: "Deadwood", vine: "Vine tangle" } as Record<string, string>,
  cords: { grass: "Grass cord", vine: "Vine cord" } as Record<string, string>,
  archetypes: {
    deposit: "Deposit", stone: "Stone", flint_nodule: "Flint nodule", sharp_flake: "Sharp flake", branch: "Branch",
    vine: "Vine", grass_tuft: "Grass tuft", cord: "Cord", clay_lump: "Clay lump", unfired_pot: "Unfired pot",
    clay_pot: "Clay pot", stone_axe: "Stone axe", rotten_fruit: "Rotten fruit", campfire: "Campfire",
    shelter_site: "Shelter site", shelter: "Shelter",
  } as Record<string, string>,
  properties: {
    hardness: "Hardness", strength: "Strength", weight: "Weight", sharp: "Edge", long: "Length", dry: "Dryness",
    flexible: "Bend", malleable: "Shaping", fruit_amount: "Fruit", stock_amount: "Stock", water_amount: "Water",
    wear_state: "Wear", fire_state: "Fire", progress: "Progress",
  } as Record<string, string>,
  /** English shows a word as recorded, but for the one written with an underscore. */
  words: { nearly_done: "nearly done" } as Record<string, string>,
};

const zh: typeof en = {
  title: "实体",
  heading: (tick) => `第 ${tick} 刻的实体`,
  none: "这一帧没有实体行。",
  language: "语言",
  chinese: "中文",
  english: "EN",
  groups: { tile: "在地图上", held: "居民手持", in: "在工地里" },
  pick: "选一行，查看站在那里的居民能看到什么。",
  gone: "所选的行不在这一帧里。",
  name: "名称",
  place: "位置",
  noWords: "没有可见的描述词。",
  onTile: (x, y) => `在格子 (${x}, ${y})`,
  heldBy: (who, x, y) => `${who} 手持，位于 (${x}, ${y})`,
  inside: (what, x, y) => `在 (${x}, ${y}) 的${what}里`,
  deposits: { clay: "粘土坡", grass: "草丛", stone: "石堆", flint: "燧石散落地", wood: "枯木", vine: "藤蔓丛" },
  cords: { grass: "草绳", vine: "藤绳" },
  archetypes: {
    deposit: "矿点", stone: "石块", flint_nodule: "燧石结核", sharp_flake: "锋利石片", branch: "树枝",
    vine: "藤条", grass_tuft: "草束", cord: "绳子", clay_lump: "粘土块", unfired_pot: "陶坯",
    clay_pot: "陶罐", stone_axe: "石斧", rotten_fruit: "烂果", campfire: "营火",
    shelter_site: "庇护所工地", shelter: "庇护所",
  },
  properties: {
    hardness: "硬度", strength: "结实程度", weight: "重量", sharp: "刃口", long: "长短", dry: "干湿",
    flexible: "弯折", malleable: "塑形", fruit_amount: "果量", stock_amount: "存量", water_amount: "水量",
    wear_state: "磨损", fire_state: "火势", progress: "进度",
  },
  // The words of content/vocabulary/vocab-0.1.toml and the built-in progress words.
  words: {
    soft: "软", firm: "较硬", hard: "坚硬", weak: "不结实", sturdy: "结实", strong: "很结实",
    light: "轻", heavy: "重", "very heavy": "很重", sharp: "锋利", blunt: "钝", long: "长", short: "短",
    dry: "干", damp: "潮", "bends easily": "易弯", stiff: "僵硬", "can be shaped": "可塑形",
    "keeps its shape": "定形", empty: "空", few: "少", many: "多", "a little": "少量", plenty: "充足",
    "one serving": "一份", "two servings": "两份", "nearly broken": "快坏了", worn: "有磨损", sound: "完好",
    out: "熄灭", embers: "余烬", burning: "燃烧", started: "刚开始", halfway: "过半", nearly_done: "快完成",
  },
};

export const entityMessages: Record<Language, typeof en> = { zh, en };
export type EntityCopy = typeof en;
