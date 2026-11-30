// Face decals for the style slice. Each resident's head mesh stays fixed; an expression is a
// transparent canvas drawn onto the head's decal patch (UV spans x and z of ±0.16 around
// the head centre). Same features, same proportions, five moods.
import * as THREE from "three";
import type { Mood, ResidentId } from "../../shared/scenario";

const SIZE = 256;
// Head-local z (head centre = 0) to canvas y; canvas top = top of the face.
const zy = (z: number) => (0.5 - z / 0.32) * SIZE;
const xu = (x: number) => (0.5 + x / 0.32) * SIZE;

interface Look { brow: string; eye: string }
const LOOK: Record<ResidentId, Look> = {
  ella: { brow: "#3a2a23", eye: "#2a1c16" },
  mia: { brow: "#1d1613", eye: "#1c1411" },
  ryan: { brow: "#6a4630", eye: "#2c211b" },
};

const EYE_X = 0.058;
const EYE_Z = -0.012;
const BROW_Z = 0.038;
const MOUTH_Z = -0.072;

function eyes(g: CanvasRenderingContext2D, look: Look, mood: Mood): void {
  for (const s of [-1, 1]) {
    const cx = xu(s * EYE_X), cy = zy(EYE_Z);
    g.fillStyle = look.eye;
    if (mood === "happy") {
      g.strokeStyle = look.eye;
      g.lineWidth = 7;
      g.lineCap = "round";
      g.beginPath();
      g.arc(cx, cy + 6, 11, Math.PI * 1.15, Math.PI * 1.85);
      g.stroke();
      continue;
    }
    const ry = mood === "worried" ? 13 : 15;
    const lookDown = mood === "hungry" ? 4 : 0;
    g.beginPath();
    g.ellipse(cx, cy + lookDown, 8.2, ry * .84, 0, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "rgba(255,232,201,0.8)";
    g.beginPath();
    g.arc(cx + 3, cy - 5 + lookDown, 2.2, 0, Math.PI * 2);
    g.fill();
    if (mood === "tired") {
      // Heavy upper lids in skin tone, plus a soft line under each eye.
      g.clearRect(cx - 13, cy - 20, 26, 19);
      g.strokeStyle = look.eye;
      g.lineWidth = 4;
      g.beginPath();
      g.moveTo(cx - 11, cy - 1);
      g.lineTo(cx + 11, cy - 1);
      g.stroke();
      g.strokeStyle = "rgba(120,80,70,0.35)";
      g.lineWidth = 3;
      g.beginPath();
      g.arc(cx, cy + 12, 9, Math.PI * 0.15, Math.PI * 0.85);
      g.stroke();
    }
  }
}

function brows(g: CanvasRenderingContext2D, look: Look, mood: Mood): void {
  g.strokeStyle = look.brow;
  g.lineWidth = 6.5;
  g.lineCap = "round";
  for (const s of [-1, 1]) {
    const cx = xu(s * EYE_X), cy = zy(BROW_Z);
    // inner/outer heights in px: positive = up
    const [inner, outer] =
      mood === "happy" ? [6, 4] :
      mood === "worried" ? [10, -5] :
      mood === "hungry" ? [5, -1] :
      mood === "tired" ? [-3, -4] : [1, 1];
    g.beginPath();
    g.moveTo(cx - s * 11, cy - inner);
    g.lineTo(cx + s * 11, cy - outer);
    g.stroke();
  }
}

function mouth(g: CanvasRenderingContext2D, mood: Mood): void {
  const cx = xu(0), cy = zy(MOUTH_Z);
  g.strokeStyle = "#7a3a30";
  g.fillStyle = "#7a2f28";
  g.lineWidth = 5;
  g.lineCap = "round";
  g.beginPath();
  if (mood === "calm") {
    g.arc(cx, cy - 10, 12, Math.PI * 0.3, Math.PI * 0.7);
    g.stroke();
  } else if (mood === "happy") {
    g.moveTo(cx - 15, cy - 3);
    g.quadraticCurveTo(cx, cy + 20, cx + 15, cy - 3);
    g.closePath();
    g.fill();
  } else if (mood === "hungry") {
    g.ellipse(cx, cy + 1, 6, 8, 0, 0, Math.PI * 2);
    g.fill();
  } else if (mood === "tired") {
    g.moveTo(cx - 10, cy + 2);
    g.lineTo(cx + 10, cy + 3);
    g.stroke();
  } else {
    g.moveTo(cx - 13, cy + 4);
    g.quadraticCurveTo(cx - 6, cy - 3, cx, cy + 2);
    g.quadraticCurveTo(cx + 6, cy + 6, cx + 13, cy - 1);
    g.stroke();
  }
}

function extras(g: CanvasRenderingContext2D, mood: Mood): void {
  if (mood === "happy" || mood === "calm") {
    g.fillStyle = mood === "happy" ? "rgba(226,110,100,0.38)" : "rgba(226,120,110,0.2)";
    for (const s of [-1, 1]) {
      g.beginPath();
      g.ellipse(xu(s * 0.088), zy(-0.045), 13, 8, 0, 0, Math.PI * 2);
      g.fill();
    }
  }
  if (mood === "worried") {
    const x = xu(0.118), y = zy(0.03);
    g.fillStyle = "rgba(150,205,235,0.95)";
    g.beginPath();
    g.moveTo(x, y - 14);
    g.quadraticCurveTo(x + 10, y + 4, x, y + 8);
    g.quadraticCurveTo(x - 10, y + 4, x, y - 14);
    g.fill();
  }
}

export function drawFace(id: ResidentId, mood: Mood): HTMLCanvasElement {
  const c = document.createElement("canvas");
  c.width = c.height = SIZE;
  const g = c.getContext("2d") as CanvasRenderingContext2D;
  const look = LOOK[id];
  // A light lower rim and soft umber edge suggest shallow impressions in the skin.
  g.shadowColor = "rgba(255,226,193,.72)";
  g.shadowOffsetY = 1.8;
  g.shadowBlur = 1.7;
  extras(g, mood);
  eyes(g, look, mood);
  brows(g, look, mood);
  mouth(g, mood);
  return c;
}

const cache = new Map<string, THREE.CanvasTexture>();
export function faceTexture(id: ResidentId, mood: Mood): THREE.CanvasTexture {
  const key = `${id}:${mood}`;
  let tex = cache.get(key);
  if (!tex) {
    tex = new THREE.CanvasTexture(drawFace(id, mood));
    tex.flipY = false;
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 4;
    cache.set(key, tex);
  }
  return tex;
}
