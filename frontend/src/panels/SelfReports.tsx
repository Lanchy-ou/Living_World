import type { ReactNode } from "react";
import type { ReplayBundle } from "../replay/types.ts";

interface Props {
  bundle: ReplayBundle;
  resident: ReplayBundle["residents"][number];
  tick: number;
  inspectReport?: (callId: string) => ReactNode;
}

export function SelfReports({ bundle, resident, tick, inspectReport }: Props) {
  const reports = bundle.self_reports.filter((r) => r.resident_id === resident.id && r.tick <= tick);
  const last = reports.filter((r) => r.intention !== null).at(-1);
  const reason = reports.find((r) => r.tick === tick && r.reason !== null);
  if (!last && !reason) return null;
  return (
    <section aria-label="Resident’s own words">
      <h3>{resident.display_name}’s own words</h3>
      {last?.intention && (
        <p>
          Intention at tick {last.tick} · {"set" in last.intention ? <q>{last.intention.set}</q> : "cleared"}{" "}
          {inspectReport?.(last.call_id)}
        </p>
      )}
      {reason && (
        <p>
          Reason at tick {reason.tick} · <q>{reason.reason}</q>{" "}
          {reason.call_id !== last?.call_id && inspectReport?.(reason.call_id)}
        </p>
      )}
    </section>
  );
}
