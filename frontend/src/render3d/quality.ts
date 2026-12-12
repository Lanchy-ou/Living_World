import * as THREE from "three";
import { study } from "./study.ts";

/**
 * QX-01 study switches (docs/tasks/post-p3.5/QX-01.md). Each is a `qx-` query parameter of
 * the page, read once. With none set, every value here is what Watch draws on main.
 *
 *   qx-gpu=high            ask the browser for the high-performance GPU
 *   qx-ratio=<n>|device    drawing-buffer pixels per CSS pixel: a number, or the device's
 *                          own ratio without the 1.5 cap
 *   qx-shadow-size=<n>     side of the sun's shadow map in texels
 *   qx-shadow-fit=tight    fit the shadow camera to the box the frame can show, in place of
 *                          a square around the frame's circle
 *   qx-shadow-filter=vsm|basic
 *   qx-shadow-radius=<n>   blur radius of the shadow filter in texels
 *   qx-casters=drawn       scatter casts its shadow from the copy that is drawn, not `_map`
 *   qx-msaa=<n>            samples of the lens target (Mid and Close; Island uses the canvas)
 *   qx-ao=<strength>       GTAO ambient occlusion (1 is three's default blend)
 *   qx-ao-radius=<tiles>   reach of the occlusion, default 0.5
 *   qx-ao-res=<n>          occlusion buffers as a share of the frame's side, default 1
 *   qx-aa=fxaa|smaa        a smoothing pass; the lens target then has no MSAA unless qx-msaa
 *   qx-focus=<n>           depth of field in place of the band blur: pixels of blur per tile
 *                          of distance from the plane in focus
 *   qx-focus-range=<tiles> half depth of the sharp zone, default 2
 *   qx-detail=finer        one level finer at each stop: Island draws `_mid`, Mid the sculpts
 *   qx-grain=<n>           strength of the clay relief and tone, times n
 *   qx-grain-scale=<n>     size of one stamp repeat, times n
 *   qx-stamp=<n>           side of the clay stamp texture in texels, default 512
 *   qx-aniso=<n>           anisotropic filtering of the stamps, default 4
 *   qx-shore=16           ground cells a tile side along the waterline, default 8
 *   qx-water=<n>           texels per tile of the sea's depth field, default 4
 *   qx-water-filter=cubic  read the depth field through a bicubic filter
 */
const query = new URLSearchParams((globalThis as { location?: Location }).location?.search);
const number = (name: string) => query.has(name) ? Number(query.get(name)) : undefined;

const filters = { vsm: THREE.VSMShadowMap, basic: THREE.BasicShadowMap } as const;

export const quality = {
  gpu: query.get("qx-gpu") === "high" ? "high-performance" : "low-power",
  /** Drawing-buffer pixels per CSS pixel on a display of `device` pixels per CSS pixel. */
  ratio(device: number) {
    const asked = query.get("qx-ratio");
    return asked === null ? Math.min(1.5, device) : asked === "device" ? device : Number(asked);
  },
  shadow: {
    size: number("qx-shadow-size") ?? (study.finish ? 4096 : study.economy ? 1024 : 2048),
    tight: study.finish || study.light || query.get("qx-shadow-fit") === "tight",
    filter: filters[query.get("qx-shadow-filter") as keyof typeof filters] ?? THREE.PCFShadowMap,
    radius: number("qx-shadow-radius") ?? (study.economy ? 1.7 : study.light ? (study.finish ? 6 : 3.4) : 2.4),
    /** Scatter casts from the drawn copy. */
    drawn: query.get("qx-casters") === "drawn",
  },
  post: {
    samples: number("qx-msaa") ?? (study.smaa || query.has("qx-aa") ? 0 : study.finish ? 4 : 2),
    occlusion: study.ao ? { strength: 0.85, radius: 0.55, scale: 0.5 }
      : query.has("qx-ao") ? { strength: Number(query.get("qx-ao")), radius: number("qx-ao-radius") ?? 0.5,
      scale: number("qx-ao-res") ?? 1 } : undefined,
    smoothing: study.smaa ? "smaa" : query.get("qx-aa") as "fxaa" | "smaa" | null,
    focus: study.focus ? { strength: 1.4, range: 1.7 }
      : query.has("qx-focus") ? { strength: Number(query.get("qx-focus")), range: number("qx-focus-range") ?? 2 } : undefined,
  },
  /** The copy of a sculpt drawn at each stop. */
  levels: query.get("qx-detail") === "finer" ? { Island: "_mid", Mid: "", Close: "" } as const
    : { Island: "_map", Mid: "_mid", Close: "" } as const,
  grain: {
    strength: number("qx-grain") ?? 1,
    scale: number("qx-grain-scale") ?? 1,
    size: number("qx-stamp") ?? 512,
    anisotropy: number("qx-aniso") ?? (study.economy ? 1 : 4),
  },
  shore: number("qx-shore") ?? (study.finish ? 16 : 8),
  water: { texels: number("qx-water") ?? 4, cubic: query.get("qx-water-filter") === "cubic" },
} as const;
