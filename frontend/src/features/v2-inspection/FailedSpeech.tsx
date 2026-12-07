import { useEffect, useState } from "react";
import { describeTerms } from "../../panels/eventView.ts";
import { joinAllSpeech } from "./failedSpeech.ts";
import type { SpeechJoin } from "./failedSpeech.ts";
import type { Inspection } from "./import.ts";
import type { Utterance } from "./generated/shard.ts";

type Seek = (resident: string, tick: number) => void;

function Words({ utterance }: { utterance: Utterance }) {
  return (
    <p className="failed-speech-words">
      → {utterance.addressee_id ?? "everyone in range"} · {utterance.speech_act}
      {utterance.text !== "" && <> · “{utterance.text}”</>}
      {utterance.terms !== null && <> · {describeTerms(utterance.terms)}</>}
      {utterance.in_reply_to !== null && <> · reply to {utterance.in_reply_to}</>}
    </p>
  );
}

/**
 * One join result as a Debug card (§5.4 table, typed face, dashed). A resolved failure says
 * "speech the system recorded as failed"; an unresolved join says so and gives the reason.
 * A spoken utterance is not failed speech and has no card.
 */
export function SpeechCard({ join, seek }: { join: SpeechJoin; seek?: Seek }) {
  if (join.status === "spoken") return null;
  const failed = join.status === "failed";
  return (
    <article className={`failed-speech${failed ? "" : " unresolved"}`} aria-label={failed ? "Failed speech" : "Unresolved speech join"}>
      <header>
        <strong>{failed ? "Speech the system recorded as failed" : "Failed-speech join unresolved"}</strong>
        <span>
          {join.speaker} ·{" "}
          {join.turnId === null
            ? `feedback at boundary ${join.boundary + 1} · no committed submission at ${join.boundary}`
            : `submitted at boundary ${join.boundary} · feedback expected at ${join.boundary + 1}`}
        </span>
      </header>
      {join.utterance !== null && <Words utterance={join.utterance} />}
      {join.failureCode !== null && <p>Failure code <code>{join.failureCode}</code></p>}
      {!failed && <p className="failed-speech-reason">Not shown as failed speech: {join.reason}</p>}
      {seek !== undefined && (
        <button type="button" className="p3-link" onClick={() => seek(join.speaker, join.boundary)}>
          Show {join.speaker} at tick {join.boundary}
        </button>
      )}
    </article>
  );
}

export function SpeechJoins({ joins, seek }: { joins: readonly SpeechJoin[]; seek?: Seek }) {
  const spoken = joins.filter((j) => j.status === "spoken").length;
  const failed = joins.filter((j) => j.status === "failed").length;
  const unresolved = joins.length - spoken - failed;
  return (
    <section className="failed-speech-list" aria-label="Failed speech">
      <p role="status">
        {joins.length} committed utterances: {failed} recorded as failed, {unresolved} unresolved, {spoken} spoken
        (their feedback carries an utterance ID).
      </p>
      {joins.map((join) => (
        <SpeechCard key={join.speaker + ":" + join.boundary} join={join} seek={seek} />
      ))}
    </section>
  );
}

/** Joins every committed utterance on open. Reading is local and verifies each shard. */
export function FailedSpeechView({ inspection, seek }: { inspection: Inspection; seek: Seek }) {
  const [result, setResult] = useState<{ joins: SpeechJoin[] } | { error: string } | null>(null);
  useEffect(() => {
    let live = true;
    joinAllSpeech(inspection).then(
      (joins) => live && setResult({ joins }),
      (error) => live && setResult({ error: String(error) }),
    );
    return () => {
      live = false;
    };
  }, [inspection]);
  if (result === null) return <p role="status">Joining committed speech with its feedback…</p>;
  if ("error" in result) return <p role="alert">{result.error}</p>;
  return <SpeechJoins joins={result.joins} seek={seek} />;
}
