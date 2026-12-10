import * as THREE from "three";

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
    size: number("qx-shadow-size") ?? 2048,
    tight: query.get("qx-shadow-fit") === "tight",
    filter: filters[query.get("qx-shadow-filter") as keyof typeof filters] ?? THREE.PCFShadowMap,
    radius: number("qx-shadow-radius") ?? 2.4,
  },
} as const;
