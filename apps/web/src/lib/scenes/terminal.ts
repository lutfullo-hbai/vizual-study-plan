export type VirtualNode =
  | { kind: "dir"; children: Record<string, VirtualNode> }
  | { kind: "file"; content: string };

export interface GitCommit {
  hash: string;
  message: string;
  files: Record<string, string>;
}

export interface GitState {
  staged: Record<string, string>;
  commits: GitCommit[];
}

export interface VirtualFs {
  root: Extract<VirtualNode, { kind: "dir" }>;
  cwd: string[];
  git?: GitState;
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
  let hasGitDir = false;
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
      const segments = cleanSegments(line);
      if (segments[0] === ".git") {
        hasGitDir = true;
      }
      ensureDir(root, segments);
    }
  }
  const fs: VirtualFs = { root, cwd: [] };
  if (hasGitDir) {
    fs.git = { staged: {}, commits: [] };
  }
  return fs;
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
  "Commands: pwd, ls [path], cd <path>, cat <file>, echo <text> [> file], clear, help",
  "Git: git init|status|add <path>|commit -m <msg>|log|diff",
];

function collectFiles(
  node: VirtualNode,
  prefix: string[],
  out: Record<string, string>,
): void {
  if (node.kind === "file") {
    out[prefix.join("/")] = node.content;
    return;
  }
  for (const [name, child] of Object.entries(node.children).sort(([a], [b]) =>
    a.localeCompare(b),
  )) {
    if (prefix.length === 0 && name === ".git") {
      continue;
    }
    collectFiles(child, [...prefix, name], out);
  }
}

function gitHash(message: string, files: Record<string, string>): string {
  const source = `${message}|${Object.entries(files)
    .map(([path, content]) => `${path}:${content}`)
    .join("|")}`;
  let hash = 5381;
  for (const char of source) {
    hash = (hash * 33 + char.charCodeAt(0)) >>> 0;
  }
  return hash.toString(16).padStart(7, "0").slice(0, 7);
}

function runGitCommand(fs: VirtualFs, args: string[]): ShellResult {
  const [subcommand, arg, ...rest] = args;
  if (subcommand === "init") {
    if (fs.git) {
      return {
        fs,
        lines: ["Reinitialized existing Git repository"],
        clear: false,
      };
    }
    return {
      fs: { ...fs, git: { staged: {}, commits: [] } },
      lines: ["Initialized empty Git repository in /.git/"],
      clear: false,
    };
  }
  if (!subcommand) {
    return {
      fs,
      lines: ["usage: git <init|status|add|commit|log|diff>"],
      clear: false,
    };
  }
  const git = fs.git;
  if (!git) {
    return { fs, lines: ["fatal: not a git repository"], clear: false };
  }

  const headFiles = git.commits[git.commits.length - 1]?.files ?? {};
  const working: Record<string, string> = {};
  collectFiles(fs.root, [], working);

  const stagedPaths = Object.keys(git.staged).filter(
    (path) => headFiles[path] !== git.staged[path],
  );
  const modifiedPaths = Object.keys(working).filter(
    (path) =>
      path in headFiles &&
      working[path] !== headFiles[path] &&
      git.staged[path] !== working[path],
  );
  const untrackedPaths = Object.keys(working).filter(
    (path) => !(path in headFiles) && !(path in git.staged),
  );

  switch (subcommand) {
    case "status": {
      if (
        !stagedPaths.length &&
        !modifiedPaths.length &&
        !untrackedPaths.length
      ) {
        return {
          fs,
          lines: ["nothing to commit, working tree clean"],
          clear: false,
        };
      }
      const lines: string[] = [];
      if (stagedPaths.length) {
        lines.push(
          "Changes to be committed:",
          ...stagedPaths.map((path) => `  ${path}`),
        );
      }
      if (modifiedPaths.length) {
        lines.push(
          "Changes not staged:",
          ...modifiedPaths.map((path) => `  ${path}`),
        );
      }
      if (untrackedPaths.length) {
        lines.push(
          "Untracked files:",
          ...untrackedPaths.map((path) => `  ${path}`),
        );
      }
      return { fs, lines, clear: false };
    }
    case "add": {
      if (!arg) {
        return { fs, lines: ["usage: git add <path>"], clear: false };
      }
      const segments = resolvePath(fs, arg);
      const node = getNode(fs, segments);
      if (!node) {
        return {
          fs,
          lines: [`fatal: pathspec '${arg}' did not match any files`],
          clear: false,
        };
      }
      const staged = { ...git.staged };
      if (node.kind === "file") {
        staged[segments.join("/")] = node.content;
      } else {
        const prefix = segments.length ? `${segments.join("/")}/` : "";
        for (const [path, content] of Object.entries(working)) {
          if (path.startsWith(prefix)) {
            staged[path] = content;
          }
        }
      }
      return {
        fs: { ...fs, git: { ...git, staged } },
        lines: [],
        clear: false,
      };
    }
    case "commit": {
      const message = rest.join(" ").trim();
      if (arg !== "-m" || !message) {
        return { fs, lines: ["usage: git commit -m <message>"], clear: false };
      }
      if (!stagedPaths.length) {
        return { fs, lines: ["nothing to commit"], clear: false };
      }
      const files = { ...headFiles, ...git.staged };
      const commit: GitCommit = {
        hash: gitHash(message, files),
        message,
        files,
      };
      return {
        fs: {
          ...fs,
          git: { staged: {}, commits: [...git.commits, commit] },
        },
        lines: [`[main ${commit.hash}] ${message}`],
        clear: false,
      };
    }
    case "log": {
      if (!git.commits.length) {
        return {
          fs,
          lines: [
            "fatal: your current branch 'main' does not have any commits yet",
          ],
          clear: false,
        };
      }
      return {
        fs,
        lines: [...git.commits]
          .reverse()
          .map((commit) => `${commit.hash} ${commit.message}`),
        clear: false,
      };
    }
    case "diff":
      return {
        fs,
        lines: modifiedPaths.map((path) => `modified: ${path}`),
        clear: false,
      };
    default:
      return {
        fs,
        lines: [`git: '${subcommand}' is not a git command`],
        clear: false,
      };
  }
}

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
      const redirectIndex = args.findIndex(
        (item) => item === ">" || item === ">>",
      );
      if (redirectIndex >= 0) {
        const text = args
          .slice(0, redirectIndex)
          .join(" ")
          .replace(/["']/g, "");
        const target = args[redirectIndex + 1];
        if (!target) {
          return { fs, lines: ["echo: missing redirect target"], clear: false };
        }
        const segments = resolvePath(fs, target);
        const existing = getNode(fs, segments);
        const base =
          args[redirectIndex] === ">>" && existing?.kind === "file"
            ? existing.content
            : "";
        setFile(fs.root, segments, `${base}${text}\n`);
        return { fs: { ...fs }, lines: [], clear: false };
      }
      const text = input.slice("echo".length).trim().replace(/["']/g, "");
      return { fs, lines: [text], clear: false };
    }
    case "git":
      return runGitCommand(fs, args);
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
