import { useRef } from "react";

export function InspectionImport({ onFiles }: { onFiles: (files: File[]) => void }) {
  const input = useRef<HTMLInputElement>(null);
  return (
    <>
      <input
        ref={input} type="file" multiple hidden accept=".json,application/json"
        aria-label="Inspection files" tabIndex={-1}
        onChange={(event) => {
          const files = Array.from(event.currentTarget.files ?? []);
          event.currentTarget.value = "";
          if (files.length > 0) onFiles(files);
        }}
      />
      <button
        type="button" className="text-button"
        title="Select index.json and every numbered inspection part for this replay"
        onClick={() => input.current?.click()}
      >
        Open inspection…
      </button>
    </>
  );
}

/** The refusal of the latest inspection import, shown in Debug until dismissed. */
export function InspectionNotice({ message, onDismiss }: { message: string; onDismiss: () => void }) {
  return (
    <div className="p3-notice p3-notice-error" role="alert">
      <div><strong>No inspection loaded</strong><p>The inspection import was refused: {message}</p></div>
      <button type="button" className="text-button" onClick={onDismiss}>Dismiss</button>
    </div>
  );
}
