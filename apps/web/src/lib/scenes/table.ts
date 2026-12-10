export interface ParsedTable {
  title: string;
  headers: string[];
  rows: string[][];
}

/**
 * Table actor labels encode a table as pipe-delimited text:
 * line 1 = title, line 2 = headers, remaining lines = data rows.
 */
export function parseTable(label: string): ParsedTable {
  const lines = label.split("\n").filter((line) => line.length > 0);
  const [title = "", headerLine = "", ...rowLines] = lines;
  const headers = headerLine.split("|").map((cell) => cell.trim());
  const rows = rowLines.map((line) => {
    const cells = line.split("|").map((cell) => cell.trim());
    while (cells.length < headers.length) {
      cells.push("");
    }
    return cells.slice(0, Math.max(headers.length, 1));
  });
  return { title, headers, rows };
}
