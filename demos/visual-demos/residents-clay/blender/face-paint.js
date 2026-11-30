// Transparent paint in the orthographic coordinates of each resident's cheeks.
// The same eye centers, line color and mouth anchor serve all five expressions.
function faceAtlas(resident) {
  const canvas = document.createElement("canvas");
  const tile = 384;
  canvas.width = 5 * tile;
  canvas.height = tile;
  const ctx = canvas.getContext("2d");
  const face = {
    ella: { eyeY: 113, spacing: 32, mouthY: 154, eyeW: 6.1, brow: 4.6, ink: "#35241e" },
    mia:  { eyeY: 116, spacing: 33, mouthY: 150, eyeW: 7.0, brow: 6.1, ink: "#302322" },
    ryan: { eyeY: 98, spacing: 30, mouthY: 145, eyeW: 7.7, brow: 7.5, ink: "#37271f" },
  }[resident];

  function stroke(d, weight, color = face.ink) {
    ctx.strokeStyle = color;
    ctx.lineWidth = weight;
    ctx.stroke(new Path2D(d));
  }
  function fill(d, color) {
    ctx.fillStyle = color;
    ctx.fill(new Path2D(d));
  }
  function oval(x, y, rx, ry, color) {
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
  }
  const moods = ["calm", "happy", "hungry", "tired", "worried"];
  for (const [i, mood] of moods.entries()) {
    ctx.save();
    ctx.translate(i * tile + tile / 2, 0);
    ctx.scale(tile / 200, tile / 180);
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    for (const side of [-1, 1]) {
      ctx.save();
      ctx.translate(side * face.spacing, face.eyeY);
      ctx.scale(-side, 1); // Local +x is toward the nose.
      let brow = "M-13,-31 Q-2,-34 11,-32";
      if (mood === "happy") brow = "M-12,-30 Q-2,-36 10,-33";
      if (mood === "tired") brow = "M-12,-23 L11,-22";
      if (mood === "hungry") brow = "M-12,-23 Q1,-23 11,-34";
      if (mood === "worried") brow = "M-12,-29 Q0,-27 11,-40";
      stroke(brow, face.brow);
      if (mood === "happy") {
        stroke("M-12,3 Q-1,-15 11,3", 4.8);
        for (const x of [-22, -16, -10]) stroke(`M${x},19 l-3,5`, 2.8, "#CA7764");
      } else if (mood === "hungry" || mood === "tired") {
        const lid = mood === "tired" ? 2 : -3;
        fill(`M-8,${lid} Q-7,15 0,15 Q7,14 8,${lid} Z`, face.ink);
        stroke(`M-11,${lid} L10,${lid - (mood === "hungry" ? 2 : 0)}`, 3.4);
        if (mood === "tired") stroke("M-6,18 Q0,23 6,18", 2.1, "#BB8870");
      } else {
        oval(0, 0, face.eyeW, 15, face.ink);
        oval(1.1, -6.1, 2.2, 3.5, "#FFFAED");
        if (resident === "ella") stroke("M-10,-13 Q-7,-9 -4,-13 Q1,-18 5,-12", 3.4);
      }
      ctx.restore();
    }
    ctx.translate(0, face.mouthY);
    if (mood === "calm") stroke("M-11,-1 Q0,5 11,-1", 2.8);
    if (mood === "happy") {
      const smile = "M-15,-4 Q0,-3 15,-4 Q12,12 0,13 Q-12,12 -15,-4 Z";
      fill(smile, "#BA705C");
      stroke(smile, 2.5);
    }
    if (mood === "hungry") {
      oval(0, 3, 6.6, 4.7, face.ink);
      oval(1, 5.1, 3.2, 1.3, "#C98974");
    }
    if (mood === "tired") stroke("M-7,5 Q0,1 7,5", 3.6);
    if (mood === "worried") {
      stroke(resident === "ryan" ? "M-13,5 Q-10,-3 -3,0 Q1,3 5,0 Q11,-4 14,4" : "M-12,5 Q0,-8 12,5", 3.3);
      const bead = "M53,-63 Q51,-54 48,-49 Q45,-38 53,-38 Q62,-38 58,-49 Z";
      fill(bead, "#C6D9D5");
      stroke(bead, 1.7, "#685C55");
    }
    ctx.restore();
  }
  return canvas.toDataURL("image/png");
}
