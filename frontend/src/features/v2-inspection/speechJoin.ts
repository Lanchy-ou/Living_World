// Failed speech for Debug (frontend-design-v0.2 §5.4 and §5.5; display-envelope-v0.2
// "Publication and optional inspection"). A committed submission with an utterance at boundary
// t is joined with the same speaker's packet at boundary t+1. The speech failed when that
// packet's `last_utterance_feedback` carries a failure code and a null utterance ID. Any missing
// or contradictory evidence leaves the join unresolved; nothing is inferred.
import { deliveryId } from "../../p3/encoding.ts";
import type { Inspection } from "./import.ts";
import type { BoundaryDelivery, InspectionShard, TurnSubmission, Utterance } from "./generated/shard.ts";

type Family<F extends InspectionShard["family"]> = Extract<InspectionShard, { family: F }>;

interface JoinBase {
  speaker: string;
  /** Boundary of the submission. The feedback belongs to boundary + 1. */
  boundary: number;
}

export type SpeechJoin =
  | (JoinBase & {
      status: "failed";
      turnId: string;
      utterance: Utterance;
      failureCode: string;
    })
  | (JoinBase & {
      status: "unresolved";
      /** The committed turn, or null when only the feedback side is recorded. */
      turnId: string | null;
      utterance: Utterance | null;
      /** Recorded failure code on the feedback side, if any. */
      failureCode: string | null;
      reason: string;
    })
  | (JoinBase & {
      status: "spoken";
      turnId: string;
      utteranceId: string;
    });

type Feedback = BoundaryDelivery["perception"]["last_utterance_feedback"];

/** A submission that carries an utterance, joined with the packet one boundary later. */
export function joinSubmission(
  submission: TurnSubmission & { utterance: Utterance },
  next: BoundaryDelivery | null,
  missing = "No packet for the speaker one boundary later in this inspection.",
): SpeechJoin {
  const base = { speaker: submission.actor_id, boundary: submission.observed_tick, turnId: submission.turn_id };
  const unresolved = (reason: string, failureCode: string | null = null): SpeechJoin => ({
    ...base, status: "unresolved", utterance: submission.utterance, failureCode, reason,
  });
  if (next === null) return unresolved(missing);
  const feedback: Feedback = next.perception.last_utterance_feedback;
  if (feedback === null) return unresolved("The packet one boundary later records no utterance feedback.");
  if (feedback.utterance_id !== null) return { ...base, status: "spoken", utteranceId: feedback.utterance_id };
  if (feedback.failure_code === null)
    return unresolved("The feedback has neither an utterance ID nor a failure code.");
  return { ...base, status: "failed", utterance: submission.utterance, failureCode: feedback.failure_code };
}

/**
 * The join seen from one packet. Returns null when the packet's feedback is not a failure
 * (no feedback, or a non-null utterance ID): that is not failed speech.
 */
export function joinFeedback(packet: BoundaryDelivery, submissions: readonly TurnSubmission[]): SpeechJoin | null {
  const feedback: Feedback = packet.perception.last_utterance_feedback;
  if (feedback === null || feedback.utterance_id !== null) return null;
  const boundary = packet.observed_tick - 1;
  const submission = submissions.find((s) => s.actor_id === packet.actor_id && s.observed_tick === boundary);
  if (submission === undefined || submission.utterance === null) {
    return {
      status: "unresolved", speaker: packet.actor_id, boundary, turnId: submission?.turn_id ?? null,
      utterance: null, failureCode: feedback.failure_code,
      reason: submission === undefined
        ? "No committed submission by the speaker one boundary earlier."
        : "The committed submission one boundary earlier carries no utterance.",
    };
  }
  return joinSubmission({ ...submission, utterance: submission.utterance }, packet);
}

/**
 * Every committed submission with an utterance, joined with its feedback packet. Reads the
 * attempts shard and one packet per utterance; a shard that fails verification leaves its join
 * unresolved with the reason.
 */
export async function joinAllSpeech(inspection: Inspection): Promise<SpeechJoin[]> {
  const { index } = inspection;
  // Import checked each index reference's family, and reading checks the shard's family.
  const attempts = (await inspection.read(index.attempts)) as Family<"attempts">;
  const refs = new Map(index.deliveries.map((r) => [r.id, r]));
  const joins: SpeechJoin[] = [];
  for (const s of attempts.submissions) {
    if (s.utterance === null) continue;
    const spoken = { ...s, utterance: s.utterance };
    const ref = refs.get(deliveryId(index.run_id, s.actor_id, s.observed_tick + 1));
    if (ref === undefined) {
      joins.push(joinSubmission(spoken, null));
      continue;
    }
    try {
      const shard = (await inspection.read(ref)) as Family<"deliveries">;
      joins.push(joinSubmission(spoken, shard.packet));
    } catch (error) {
      joins.push(joinSubmission(spoken, null, "The packet one boundary later failed verification: " + String(error)));
    }
  }
  return joins;
}
