// INT-01, table.css at 724ce2c. Apply these properties to the Watch and detail roots.
export const themeProperties = {
  "--ink": "#1b3032",
  "--mat": "#193438",
  "--deep": "#132b30",
  "--stock": "#f5eddb",
  "--sheet": "#fff9eb",
  "--line": "#c8bda3",
  "--muted": "#525e56",
  "--foil": "#edc784",
  "--rim": "clamp(20px, 2.4vw, 40px)",
  "--serif": 'Fraunces, "Noto Serif SC", serif',
  "--sans": 'Nunito, "Noto Sans SC", sans-serif',
  "--mono": '"Courier Prime", "Noto Serif SC", serif',
  "--hand": '"Shantell Sans", "Xiaolai SC", cursive',
  "--paper-backdrop": "linear-gradient(110deg,#ececdbf5,#f1ede2f2 54%,#e8edddf5)",
  "--body-min": "15px",
  "--speech-min": "17px",
  "--numbers": "tabular-nums",
} as const;

export const residentAccents = {
  ella: { letter: "E", shirt: "#a4543b" },
  mia: { letter: "M", shirt: "#2e6464" },
  ryan: { letter: "R", shirt: "#5f7689" },
  // Leo's mustard shirt (#c4932f in clay) is darkened here so the white tile letter reaches 4.5:1.
  leo: { letter: "L", shirt: "#ae8229" },
  hana: { letter: "H", shirt: "#6b4a6e" },
} as const;

export const textPairs = {
  paper: ["--ink", "--sheet"],
  card: ["--ink", "--stock"],
  caption: ["--muted", "--sheet"],
  cardCaption: ["--muted", "--stock"],
  controls: ["--stock", "--deep"],
  panel: ["--sheet", "--mat"],
  highlight: ["--foil", "--deep"],
  selected: ["--deep", "--foil"],
} as const satisfies Record<string, readonly [keyof typeof themeProperties, keyof typeof themeProperties]>;

// A reply contains its source line's own treatment. Failed speech is for Debug only.
export const entryTreatments = {
  verbatim: { face: "--hand", treatment: "quote" },
  template: { face: "--mono", treatment: "labelled-template" },
  actOnly: { face: "--mono", treatment: "act-and-terms" },
  terms: { face: "--mono", treatment: "lined-slip" },
  reply: { face: "inherit", treatment: "inset" },
  agreement: { face: "--mono", treatment: "stamp" },
  delivery: { face: "--mono", treatment: "perforated-receipt" },
  ownWords: { face: "--hand", treatment: "dated-words" },
  failedSpeech: { face: "--mono", treatment: "dashed-card" },
} as const;
