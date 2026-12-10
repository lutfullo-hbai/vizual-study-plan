export type VirtualNode =
  | { kind: "dir"; children: Record<string, VirtualNode> }
  | { kind: "file"; content: string };

export interface VirtualFs {
  root: Extract<VirtualNode, { kind: "dir" }>;
  cwd: string[];
}

export interface ShellResult {
  fs: VirtualFs;
  lines: string[];
  clear: boolean;
}

function dirNode(): Extract<VirtualNode, { kind: "dir" }> {
  return { kind: "dir", children: {} };
}

function cleanSegments(path: string): string[] {
  return path
    .split("/")
    .map((part) => part.trim())
    .filter((part) => part !== "" && part !== ".");
}

function ensureDir(
  root: VirtualFs["root"],
  segments: string[],
): Extract<VirtualNode, { kind: "dir" }> {
  let current = root;
  for (const segment of segments) {
    const next: VirtualNode | undefined = current.children[segment];
    if (next?.kind === "dir") {
      current = next;
    } else {
      const created = dirNode();
      current.children[segment] = created;
      current = created;
    }
  }
  return current;
}

function setFile(
  root: VirtualFs["root"],
  segments: string[],
  content: string,
): void {
  if (segments.length === 0) {
    return;
  }
  const parent = ensureDir(root, segments.slice(0, -1));
  parent.children[segments[segments.length - 1]] = { kind: "file", content };
}

/**
 * Terminal actor labels declare the virtual filesystem, one entry per line:
 * `path/` creates a directory, `path = content` creates a file.
 */
export function buildVirtualFs(source: string): VirtualFs {
  const root = dirNode();
  for (const rawLine of source.split("\n")) {
    const line = rawLine.trimEnd();
    if (!line.trim()) {
      continue;
    }
    const separator = line.indexOf("=");
    if (separator >= 0) {
      const path = line.slice(0, separator).trim();
      const content = line.slice(separator + 1).replace(/^ /, "");
      setFile(root, cleanSegments(path), content);
    } else {
      ensureDir(root, cleanSegments(line));
    }
  }
  return { root, cwd: [] };
}

export function resolvePath(fs: VirtualFs, input?: string): string[] {
  const segments = input && input.startsWith("/") ? [] : [...fs.cwd];
  for (const part of (input ?? "").split("/")) {
    if (part === "" || part === ".") {
      continue;
    }
    if (part === "..") {
      segments.pop();
    } else {
      segments.push(part);
    }
  }
  return segments;
}

export function getNode(fs: VirtualFs, segments: string[]): VirtualNode | null {
  let current: VirtualNode = fs.root;
  for (const segment of segments) {
    if (current.kind !== "dir") {
      return null;
    }
    const next: VirtualNode | undefined = current.children[segment];
    if (!next) {
      return null;
    }
    current = next;
  }
  return current;
}

function formatCwd(fs: VirtualFs): string {
  return fs.cwd.length === 0 ? "/" : `/${fs.cwd.join("/")}`;
}

export function promptFor(fs: VirtualFs): string {
  return `${formatCwd(fs)} $ `;
}

const HELP_LINES = [
  "Commands: pwd, ls [path], cd <path>, cat <file>, echo <text>, clear, help",
];

/** Runs one shell command line against the virtual filesystem (no real I/O). */
export function runShellCommand(fs: VirtualFs, rawInput: string): ShellResult {
  const input = rawInput.trim().replace(/\s+/g, " ");
  if (input === "") {
    return { fs, lines: [], clear: false };
  }
  const [command, ...args] = input.split(" ");
  const arg = args[0];

  switch (command) {
    case "clear":
      return { fs, lines: [], clear: true };
    case "help":
      return { fs, lines: [...HELP_LINES], clear: false };
    case "pwd":
      return { fs, lines: [formatCwd(fs)], clear: false };
    case "echo": {
      const text = input.slice("echo".length).trim().replace(/["']/g, "");
      return { fs, lines: [text], clear: false };
    }
    case "ls": {
      const segments = resolvePath(fs, arg);
      const node = getNode(fs, segments);
      if (!node) {
        return {
          fs,
          lines: [`ls: ${arg}: No such file or directory`],
          clear: false,
        };
      }
      if (node.kind === "file") {
        return { fs, lines: [segments[segments.length - 1]], clear: false };
      }
      const lines = Object.entries(node.children)
        .sort(([left], [right]) => left.localeCompare(right))
        .map(([name, child]) => (child.kind === "dir" ? `${name}/` : name));
      return { fs, lines, clear: false };
    }
    case "cd": {
      if (arg === undefined) {
        return { fs: { ...fs, cwd: [] }, lines: [], clear: false };
      }
      const segments = resolvePath(fs, arg);
      const node = getNode(fs, segments);
      if (!node) {
        return {
          fs,
          lines: [`cd: ${arg}: No such file or directory`],
          clear: false,
        };
      }
      if (node.kind !== "dir") {
        return { fs, lines: [`cd: ${arg}: Not a directory`], clear: false };
      }
      return { fs: { ...fs, cwd: segments }, lines: [], clear: false };
    }
    case "cat": {
      if (arg === undefined) {
        return { fs, lines: ["cat: missing file operand"], clear: false };
      }
      const node = getNode(fs, resolvePath(fs, arg));
      if (!node) {
        return {
          fs,
          lines: [`cat: ${arg}: No such file or directory`],
          clear: false,
        };
      }
      if (node.kind === "dir") {
        return { fs, lines: [`cat: ${arg}: Is a directory`], clear: false };
      }
      return { fs, lines: node.content.split("\n"), clear: false };
    }
    default:
      return { fs, lines: [`${command}: command not found`], clear: false };
  }
}
