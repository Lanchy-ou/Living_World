import { useState } from "react";
import { entityMessages } from "../i18n/entities.ts";
import type { Language } from "../i18n/watch.ts";
import { frameAt } from "../replay/store.ts";
import type { ReplayStore } from "../replay/store.ts";
import type { ReplayBundle } from "../replay/types.ts";
import { useReplayState } from "../replay/useStore.ts";
import { entityDetail, entityGroups } from "./entityView.ts";

export function EntityPanel({ store }: { store: ReplayStore }) {
  const { bundle, currentTick } = useReplayState(store);
  if (bundle === null) return null;
  return <EntityInspector bundle={bundle} tick={currentTick} />;
}

/**
 * The entity rows of the frame at `tick` (display/0.3) and, for the picked one, its name,
 * its place and its descriptor words. Debug is English; the words of the pack also have
 * Chinese strings, so the panel carries its own language switch.
 */
export function EntityInspector({ bundle, tick }: { bundle: ReplayBundle; tick: number }) {
  const [language, setLanguage] = useState<Language>("en");
  const [picked, setPicked] = useState<string | null>(null);
  const copy = entityMessages[language], frame = frameAt(bundle, tick);
  const groups = entityGroups(frame, bundle.residents, copy);
  const detail = picked === null ? null : entityDetail(frame, picked, bundle.residents, copy);
  return (
    <section className="resources-panel entity-panel" aria-label={copy.title} lang={language === "zh" ? "zh-CN" : "en"}>
      <h2>
        {copy.heading(tick)}{" "}
        <span role="group" aria-label={copy.language}>
          <button type="button" className="text-button" lang="en" aria-pressed={language === "en"}
            onClick={() => setLanguage("en")}>{copy.english}</button>{" "}
          <button type="button" className="text-button" lang="zh-CN" aria-pressed={language === "zh"}
            onClick={() => setLanguage("zh")}>{copy.chinese}</button>
        </span>
      </h2>
      {groups.length === 0 && <p>{copy.none}</p>}
      {groups.length > 0 && (
        <div className="entity-detail" role="status" style={{ breakInside: "avoid" }}>
          {picked === null && <p>{copy.pick}</p>}
          {picked !== null && detail === null && <p>{copy.gone}</p>}
          {detail !== null && (
            <>
              <dl>
                {detail.rows.map(({ label, value }) => (
                  <div key={label}><dt style={{ display: "inline", fontWeight: 600 }}>{label}: </dt>
                    <dd style={{ display: "inline", margin: 0 }}>{value}</dd></div>
                ))}
              </dl>
              {detail.words === 0 && <p>{copy.noWords}</p>}
            </>
          )}
        </div>
      )}
      {groups.map(group => (
        <div key={group.kind}>
          <h3>{group.title}</h3>
          <ul>
            {group.entries.map(entry => (
              <li key={entry.id}>
                <button type="button" className="text-button" aria-pressed={entry.id === picked}
                  onClick={() => setPicked(entry.id === picked ? null : entry.id)}>{entry.name}</button>{" "}
                {entry.place}
              </li>
            ))}
          </ul>
        </div>
      ))}
    </section>
  );
}
