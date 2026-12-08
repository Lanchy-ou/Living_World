import { useEffect, useRef } from "react";
import type { WatchScene } from "../render3d/watch.ts";
import { shirt, type Person } from "./people.ts";

/** The letter tile that names a resident on the map, the roster and every record. */
export function Letter({ person }: { person: Person }) {
  return <span className="letter" style={shirt(person)} aria-hidden="true">{person.design.letter}</span>;
}

/**
 * A resident portrait from the isolated portrait scene, painted into a 2D canvas. It
 * shows only this resident, wearing the expression cell it is given (0 calm, 1 happy,
 * 2 hungry, 3 tired, 4 worried). Until the scene is open it stays blank paper.
 */
export function Portrait({ scene, person, expression, grey, tight, width, height }: {
  scene: WatchScene | undefined; person: Person; expression: number; grey: boolean; tight: boolean;
  width: number; height: number;
}) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const { index } = person;
  useEffect(() => {
    scene?.portrait(index, expression, grey, tight, canvas.current!, width, height);
  }, [scene, index, expression, grey, tight, width, height]);
  return <canvas ref={canvas} className="likeness" style={{ width, height }} aria-hidden="true"
    data-expression={expression} data-grey={grey} />;
}
