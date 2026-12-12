import { useRef } from "react";
import { messages, type Language } from "../i18n/watch.ts";
import { craftExampleFile, exampleAsFile } from "../replay/loader.ts";
import { Icon } from "./icons.tsx";

interface Props {
  onFile: (file: File) => void;
  onExample: () => void;
  onMountain?: () => void;
  fileName: string | null;
  language: Language;
}

export function LoadControls({ onFile, onExample, onMountain, fileName, language }: Props) {
  const input = useRef<HTMLInputElement>(null);
  const copy = messages[language];
  return (
    <section className="load" aria-label={copy.loadReplay}>
      {fileName !== null && (
        <span className="file-name" title={fileName}>
          {fileName}
        </span>
      )}
      <input
        ref={input}
        hidden
        type="file"
        accept=".json,application/json"
        aria-label={copy.replayFile}
        tabIndex={-1}
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) onFile(file);
          e.target.value = "";
        }}
      />
      <button type="button" className="text-button" onClick={() => input.current?.click()}>
        <Icon name="folder" /> {copy.openReplay}
      </button>
      <button type="button" className="text-button" onClick={onExample} title={copy.exampleTitle}>
        {copy.example}
      </button>
      <button
        type="button"
        className="text-button"
        onClick={() => onFile(exampleAsFile(craftExampleFile))}
        title={copy.craftExampleTitle}
      >
        {copy.craftExample}
      </button>
      {onMountain && (
        <button type="button" className="text-button" onClick={onMountain} title={copy.mountainExampleTitle}>
          {copy.mountainExample}
        </button>
      )}
    </section>
  );
}
