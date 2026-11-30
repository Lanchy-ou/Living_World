import type { SpeechAct } from "../api/generated/display-v2.ts";

export type Language = "zh" | "en";
export const defaultLanguage: Language = "zh";

// Dynamic resident names, identifiers and authored words come from the replay.
const en = {
  watch: "Watch", debug: "Debug", language: "Language", chinese: "中文", english: "EN",
  run: "Run", roster: "Residents", back: "Back", island: "Island", mid: "Mid", close: "Close",
  zoomIn: "Zoom in", zoomOut: "Zoom out", follow: "Follow", stopFollowing: "Stop following",
  play: "Play", pause: "Pause", previousTick: "Previous tick", nextTick: "Next tick",
  seek: "Seek to tick", speed: "Ticks per second", day: "Day", daylight: "Daytime", night: "Night",
  tick: "Tick", timeline: "Timeline", talk: "Talk", agreement: "Agreement", delivery: "Delivery",
  dialogue: "Dialogue record", older: "Older records", expand: "Expand", collapse: "Collapse",
  noRecords: "No records yet", participants: "Participants", broadcast: "Broadcast",
  listeners: "Heard by", nobody: "Nobody", reply: "Reply to", terms: "Terms", template: "Template",
  promisor: "Promisor", promisee: "Promisee", proposal: "Proposal", acceptance: "Acceptance",
  handover: "Item handed over", failedSpeech: "Speech the system recorded as failed",
  resident: "Resident card", otherResidents: "Other residents", needs: "Needs", low: "Low",
  activity: "Current action", noAction: "No active action", dead: "Dead",
  carrying: "Carrying", fruit: "Fruit", canteen: "Canteen", servings: "Servings", nothing: "Nothing carried",
  ownWords: "Resident’s own words", intention: "Intention", reason: "Reason", noWords: "No recorded words",
  basedOnNeeds: "Based on needs", displayConstant: "Display constant", recordedThreshold: "Recorded threshold",
  control: { model: "Model resident", rule: "Rule resident" },
  need: { health: "Health", hydration: "Hydration", satiety: "Satiety", stamina: "Stamina" },
  expression: { worried: "Worried", hungry: "Hungry", tired: "Tired", calm: "Calm" },
  act: { statement: "Statement", propose: "Propose", accept: "Accept", refuse: "Refuse" } satisfies Record<SpeechAct, string>,
  action: {
    move_to: "Walking", gather: "Gathering", eat: "Eating", drink: "Drinking", fill_canteen: "Filling canteen",
    rest: "Resting", sleep: "Sleeping", talk: "Talking", give: "Giving", pick_up: "Picking up",
    drop: "Dropping", wait: "Waiting", inspect: "Inspecting", contribute: "Contributing", act: "Acting",
  },
  templateText: { statement: "Statement recorded.", propose: "Proposed terms", accept: "Accepted the proposal.", refuse: "Refused the proposal." },
  give_item: (item: string) => `Give ${item}`,
  return_item: (id: string) => `Return ${id}`,
  be_at: (x: number, y: number) => `Be at (${x}, ${y})`,
  contribute: (id: string, ticks: number) => `Contribute ${ticks} ticks to ${id}`,
  due: (tick: number) => `Due at tick ${tick}`,
  promiseMade: (tick: number) => `Promise made at tick ${tick}`,
};

const zh: typeof en = {
  watch: "观察", debug: "调试", language: "语言", chinese: "中文", english: "EN",
  run: "运行记录", roster: "居民", back: "返回", island: "全岛", mid: "中景", close: "近景",
  zoomIn: "放大", zoomOut: "缩小", follow: "跟随", stopFollowing: "停止跟随",
  play: "播放", pause: "暂停", previousTick: "上一刻", nextTick: "下一刻",
  seek: "跳转到时刻", speed: "每秒播放刻数", day: "天", daylight: "白天", night: "夜间",
  tick: "时刻", timeline: "时间轴", talk: "发言", agreement: "约定", delivery: "交付",
  dialogue: "对话记录", older: "更早的记录", expand: "展开", collapse: "收起",
  noRecords: "暂无记录", participants: "对话双方", broadcast: "广播",
  listeners: "听到的居民", nobody: "无人听到", reply: "回复", terms: "条款", template: "模板",
  promisor: "承诺方", promisee: "受诺方", proposal: "提议", acceptance: "接受提议",
  handover: "物品已移交", failedSpeech: "系统记录的发言失败",
  resident: "居民卡", otherResidents: "其他居民", needs: "需求", low: "偏低",
  activity: "当前行动", noAction: "暂无进行中的行动", dead: "已死亡",
  carrying: "随身物品", fruit: "水果", canteen: "水壶", servings: "份数", nothing: "未携带物品",
  ownWords: "居民自述", intention: "意图", reason: "理由", noWords: "暂无自述",
  basedOnNeeds: "依据需求数值", displayConstant: "显示常量", recordedThreshold: "记录的阈值",
  control: { model: "模型居民", rule: "规则居民" },
  need: { health: "健康", hydration: "水分", satiety: "饱食", stamina: "体力" },
  expression: { worried: "担忧", hungry: "饥饿", tired: "疲倦", calm: "平静" },
  act: { statement: "陈述", propose: "提议", accept: "接受", refuse: "拒绝" },
  action: {
    move_to: "行走", gather: "采集", eat: "进食", drink: "喝水", fill_canteen: "装水",
    rest: "休息", sleep: "睡眠", talk: "交谈", give: "交给", pick_up: "拾取",
    drop: "放下", wait: "等待", inspect: "查看", contribute: "参与工作", act: "行动",
  },
  templateText: { statement: "已记录陈述。", propose: "提出条款", accept: "接受了该提议。", refuse: "拒绝了该提议。" },
  give_item: (item) => `给予 ${item}`,
  return_item: (id) => `归还 ${id}`,
  be_at: (x, y) => `到达 (${x}, ${y})`,
  contribute: (id, ticks) => `为 ${id} 工作 ${ticks} 刻`,
  due: (tick) => `到期时刻 ${tick}`,
  promiseMade: (tick) => `在时刻 ${tick} 作出的承诺`,
};

export const messages = { zh, en };
