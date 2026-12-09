// View-model of the entity inspector (FE-06): the rows of one display/0.3 frame, and for a
// picked row its name, its place and the descriptor words a resident there would get
// (display-envelope-v0.3 §3). Nothing else about a row is shown: no quantity, no value
// behind a word.
import type { EntityCopy } from "../i18n/entities.ts";
import { entitiesOf, type EntityRow } from "../render3d/entityRows.ts";
import type { DisplayFrame, ReplayBundle } from "../replay/types.ts";

type Roster = ReplayBundle["residents"];

/** What a row is called: its archetype, told apart by material for a deposit and a cord. */
export function entityName(row: EntityRow, copy: EntityCopy): string {
  const material = row.material_id ?? "";
  const special = row.archetype_id === "deposit" ? copy.deposits[material]
    : row.archetype_id === "cord" ? copy.cords[material] : undefined;
  // An archetype of a later pack keeps its recorded identifier.
  return special ?? copy.archetypes[row.archetype_id] ?? row.archetype_id;
}

function entityPlace(row: EntityRow, rows: readonly EntityRow[], roster: Roster, copy: EntityCopy): string {
  const { x, y } = row.position;
  switch (row.where.kind) {
    case "tile": return copy.onTile(x, y);
    case "held": return copy.heldBy(roster.find(resident => resident.id === row.where.id)!.display_name, x, y);
    case "in": return copy.inside(entityName(rows.find(other => other.id === row.where.id)!, copy), x, y);
  }
}

export interface EntityEntry { id: string; name: string; place: string }
export interface EntityGroup { kind: EntityRow["where"]["kind"]; title: string; entries: EntityEntry[] }
export interface EntityDetail { id: string; rows: { label: string; value: string }[]; words: number }

/** The frame's rows in the file's order, grouped by the kind of place; empty groups are left out. */
export function entityGroups(frame: DisplayFrame, roster: Roster, copy: EntityCopy): EntityGroup[] {
  const rows = entitiesOf(frame);
  return (["tile", "held", "in"] as const).map(kind => ({
    kind, title: copy.groups[kind],
    entries: rows.filter(row => row.where.kind === kind)
      .map(row => ({ id: row.id, name: entityName(row, copy), place: entityPlace(row, rows, roster, copy) })),
  })).filter(group => group.entries.length > 0);
}

/** The inspector rows of one row of the frame, or null when the frame has no such row. */
export function entityDetail(frame: DisplayFrame, id: string, roster: Roster, copy: EntityCopy): EntityDetail | null {
  const rows = entitiesOf(frame), row = rows.find(candidate => candidate.id === id);
  if (!row) return null;
  return {
    id, words: row.descriptors.length,
    rows: [
      { label: copy.name, value: entityName(row, copy) },
      { label: copy.place, value: entityPlace(row, rows, roster, copy) },
      // A property or a word this interface has no string for is shown as recorded.
      ...row.descriptors.map(({ property_id, value }) =>
        ({ label: copy.properties[property_id] ?? property_id, value: copy.words[value] ?? value })),
    ],
  };
}
