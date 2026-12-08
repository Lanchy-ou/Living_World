import { Glyph } from "../controls/glyphs.tsx";
import { messages, type Language } from "../i18n/watch.ts";
import type { WatchScene } from "../render3d/watch.ts";
import { shirt, type Person } from "./people.ts";
import { Letter, Portrait } from "./parts.tsx";

/** A small portrait card: letter, face and name. It opens the resident's card. */
export function MiniCard({ person, scene, grey, current, language, onOpen }: {
  person: Person; scene: WatchScene | undefined; grey: boolean; current: boolean; language: Language;
  onOpen: (id: string) => void;
}) {
  return (
    <button type="button" className="mini" style={shirt(person)} data-grey={grey} aria-current={current}
      aria-label={messages[language].openCard(person.name)} onClick={() => onOpen(person.id)}>
      <Portrait scene={scene} person={person} expression={0} grey={grey} tight width={76} height={54} />
      <Letter person={person} />
      <span className="mini-name">{person.name}</span>
    </button>
  );
}

/**
 * The roster (frontend-design-v0.2 §5.1). Choosing a card selects the resident and opens
 * the resident card; it never moves the camera or pauses playback. Follow is the separate
 * control on each card (§3.1).
 */
export function Roster({ people, scene, dead, shown, selectedId, followId, language, onOpen, onFollow }: {
  people: readonly Person[]; scene: WatchScene | undefined;
  /** Residents the frame records as dead, and those the map shows (alive, or remains). */
  dead: ReadonlySet<string>; shown: ReadonlySet<string>;
  selectedId: string | null; followId: string | null; language: Language;
  onOpen: (id: string) => void; onFollow: (id: string | null) => void;
}) {
  const copy = messages[language];
  return (
    <nav className="watch-hand" aria-label={copy.roster} data-reserve="">
      <span className="hand-caption">{copy.roster}</span>
      <div className="hand-cards">
        {people.map(person => {
          const following = followId === person.id;
          const label = following ? copy.stopFollowingName(person.name) : copy.followName(person.name);
          return (
            <div className="hand-card" key={person.id}>
              <MiniCard person={person} scene={scene} grey={dead.has(person.id)} current={selectedId === person.id}
                language={language} onOpen={onOpen} />
              <button type="button" className="mini-follow" aria-pressed={following} aria-label={label} title={label}
                disabled={!shown.has(person.id)} onClick={() => onFollow(following ? null : person.id)}>
                <Glyph name="follow" size={15} />
              </button>
            </div>
          );
        })}
      </div>
    </nav>
  );
}
