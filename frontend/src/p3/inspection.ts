/** A local file the viewer reads: a selected replay or an inspection part. */
export interface LocalInspectionFile {
  readonly name: string;
  readonly size: number;
  arrayBuffer(): Promise<ArrayBuffer>;
}
