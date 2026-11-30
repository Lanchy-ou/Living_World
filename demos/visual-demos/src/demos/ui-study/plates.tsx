import { STRINGS } from "../../shared/i18n";
import { MOODS, RESIDENTS } from "../../shared/scenario";
import { Icon, Tag, asset, label, type IconName, type Study } from "./ui";

export function Expressions({ state }: { state: Study }) {
  const s = STRINGS[state.lang];
  return (
    <div className="expressions-page">
      <table className="face-table">
        <thead>
          <tr>
            <th scope="col">{s.residents}</th>
            {MOODS.map((m) => (
              <th key={m} scope="col">
                {s.moods[m]}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {RESIDENTS.map((r) => (
            <tr key={r.id}>
              <th scope="row">
                <Tag id={r.id} />
                <strong>{s.names[r.id]}</strong>
              </th>
              {MOODS.map((m) => (
                <td key={m}>
                  <img
                    src={asset(r.id + "-" + m)}
                    alt={s.names[r.id] + " · " + s.moods[m]}
                  />
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="plate-note">
        <Icon name="expressions" />
        {label(
          state.lang,
          "面部贴花固定在同一个头模上，只改变眉眼、嘴形与小记号。表情取自 CH-00 设定稿。",
          "CH-00 face decals share one head and hairline. Only brows, eyes, mouth and small marks change.",
        )}
      </p>
    </div>
  );
}

const palette = [
  ["Forest", "深林", "#293f39"],
  ["Ink", "墨色", "#29352e"],
  ["Silt", "淤泥", "#586158"],
  ["Kiln", "陶土", "#984b35"],
  ["Oat", "燕麦", "#f4f1e9"],
  ["Slip", "陶浆", "#fffcf5"],
  ["Reed", "浅苇", "#e2e8d9"],
  ["Seam", "接缝", "#d1d1c4"],
];
export function StyleBoard({ state }: { state: Study }) {
  const { lang } = state,
    s = STRINGS[lang];
  const specimen = (file: string, caption: string) => (
    <figure key={file}>
      <img src={asset(file)} alt="" />
      <figcaption>{caption}</figcaption>
    </figure>
  );
  const symbols: [IconName, string][] = [
    ["talk", s.kind.utterance],
    ["template", s.kind.rule_utterance],
    ["request", s.request],
    ["reply", s.kind.reply],
    ["agreement", s.legendAgreement],
    ["delivery", s.legendDelivery],
    ["draft", s.kind.draft],
  ];
  return (
    <div className="board">
      <section className="specimens panel">
        <div className="section-head">
          <h2>{label(lang, "黏土样本", "Clay specimens")}</h2>
          <small>SL-02</small>
        </div>
        <div className="trees">
          {specimen("stocked", s.specimens.treeFull)}
          {specimen("picked", s.specimens.treeEmpty)}
        </div>
        <div className="samples">
          {[
            ["shore", "shore"],
            ["woods", "woods"],
            ["cave", "cave"],
            ["spring", "spring"],
            ["apple", "apple"],
            ["canteen", "canteen"],
          ].map(([file, k]) => specimen(file, s.specimens[k]))}
        </div>
      </section>
      <section className="tokens panel">
        <h2>{label(lang, "界面规范", "Interface tokens")}</h2>
        <h3>{label(lang, "色彩", "Colour")}</h3>
        <div className="swatches">
          {palette.map(([en, zh, hex]) => (
            <div key={en}>
              <i style={{ backgroundColor: hex }} />
              <span>
                {label(lang, zh, en)}
                <code>{hex}</code>
              </span>
            </div>
          ))}
        </div>
        <h3>{label(lang, "字号", "Type scale")}</h3>
        <div className="type-samples">
          <span className="type-display">
            {label(lang, "标题", "Title")} <small>32–38</small>
          </span>
          <b>
            {label(lang, "小标题", "Section")} <small>20–24</small>
          </b>
          <span>
            {label(lang, "正文", "Body")} <small>15–16 px</small>
          </span>
        </div>
        <h3>{label(lang, "间距", "Spacing")}</h3>
        <div className="space-samples">
          {[4, 8, 12, 16, 24, 32].map((n) => (
            <span key={n}>
              <i style={{ width: n }} />
              {n}
            </span>
          ))}
        </div>
        <h3>{label(lang, "记录图标", "Record symbols")}</h3>
        <div className="icon-samples">
          {symbols.map(([icon, text]) => (
            <span key={icon}>
              <Icon name={icon} />
              {text}
            </span>
          ))}
        </div>
      </section>
    </div>
  );
}
