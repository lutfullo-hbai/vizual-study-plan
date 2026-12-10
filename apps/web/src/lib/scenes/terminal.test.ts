import { describe, expect, it } from "vitest";
import {
  buildVirtualFs,
  promptFor,
  resolvePath,
  runShellCommand,
  type VirtualFs,
} from "./terminal";

function sampleFs(): VirtualFs {
  return buildVirtualFs(
    "docs/\ndocs/salom.txt = Salom, dunyo!\nreadme.txt = Boshlang",
  );
}

describe("buildVirtualFs", () => {
  it("builds directories and files from label lines", () => {
    const fs = sampleFs();

    expect(runShellCommand(fs, "ls").lines).toEqual(["docs/", "readme.txt"]);
    expect(runShellCommand(fs, "cat docs/salom.txt").lines).toEqual([
      "Salom, dunyo!",
    ]);
    expect(runShellCommand(fs, "cat readme.txt").lines).toEqual(["Boshlang"]);
  });
});

describe("resolvePath", () => {
  it("handles relative, absolute and parent segments", () => {
    const fs: VirtualFs = { ...sampleFs(), cwd: ["docs"] };

    expect(resolvePath(fs, "../readme.txt")).toEqual(["readme.txt"]);
    expect(resolvePath(fs, "/docs/salom.txt")).toEqual(["docs", "salom.txt"]);
    expect(resolvePath(fs, "./salom.txt")).toEqual(["docs", "salom.txt"]);
  });
});

describe("runShellCommand", () => {
  it("prints the working directory and changes it with cd", () => {
    const fs = sampleFs();

    expect(runShellCommand(fs, "pwd").lines).toEqual(["/"]);
    const moved = runShellCommand(fs, "cd docs");
    expect(moved.fs.cwd).toEqual(["docs"]);
    expect(runShellCommand(moved.fs, "pwd").lines).toEqual(["/docs"]);
    expect(promptFor(moved.fs)).toBe("/docs $ ");
    expect(promptFor(fs)).toBe("/ $ ");
    expect(runShellCommand(moved.fs, "cd ..").fs.cwd).toEqual([]);
  });

  it("reports cd errors without changing directory", () => {
    const fs = sampleFs();

    expect(runShellCommand(fs, "cd missing").lines).toEqual([
      "cd: missing: No such file or directory",
    ]);
    expect(runShellCommand(fs, "cd readme.txt").lines).toEqual([
      "cd: readme.txt: Not a directory",
    ]);
    expect(runShellCommand(fs, "cd missing").fs.cwd).toEqual([]);
  });

  it("echoes text and answers help/clear/unknown commands", () => {
    const fs = sampleFs();

    expect(runShellCommand(fs, 'echo "salom dunyo"').lines).toEqual([
      "salom dunyo",
    ]);
    expect(runShellCommand(fs, "help").lines[0]).toContain("pwd");
    expect(runShellCommand(fs, "clear")).toMatchObject({
      clear: true,
      lines: [],
    });
    expect(runShellCommand(fs, "frobnicate").lines).toEqual([
      "frobnicate: command not found",
    ]);
  });

  it("cats files and rejects directories", () => {
    const fs = sampleFs();

    expect(runShellCommand(fs, "cat docs").lines).toEqual([
      "cat: docs: Is a directory",
    ]);
    expect(runShellCommand(fs, "cat").lines).toEqual([
      "cat: missing file operand",
    ]);
    expect(runShellCommand(fs, "").lines).toEqual([]);
  });
});

describe("git commands", () => {
  it("requires init before other git commands", () => {
    const fs = sampleFs();

    expect(runShellCommand(fs, "git status").lines).toEqual([
      "fatal: not a git repository",
    ]);
    const inited = runShellCommand(fs, "git init");
    expect(inited.lines[0]).toContain("Initialized empty Git repository");
    expect(runShellCommand(inited.fs, "git status").lines).toContain(
      "  readme.txt",
    );
  });

  it("tracks add/commit/log flow", () => {
    let fs = runShellCommand(sampleFs(), "git init").fs;

    fs = runShellCommand(fs, "git add readme.txt").fs;
    const staged = runShellCommand(fs, "git status");
    expect(staged.lines).toContain("Changes to be committed:");
    expect(staged.lines).toContain("  readme.txt");

    fs = runShellCommand(staged.fs, "git commit -m Boshlang").fs;
    expect(runShellCommand(fs, "git status").lines).toEqual([
      "Untracked files:",
      "  docs/salom.txt",
    ]);
    const log = runShellCommand(fs, "git log").lines;
    expect(log).toHaveLength(1);
    expect(log[0]).toContain("Boshlang");
  });

  it("echo redirect writes files that git then tracks", () => {
    let fs = runShellCommand(sampleFs(), "git init").fs;

    fs = runShellCommand(fs, "echo Salom > yangi.txt").fs;
    expect(runShellCommand(fs, "cat yangi.txt").lines).toEqual(["Salom", ""]);

    fs = runShellCommand(fs, "git add yangi.txt").fs;
    fs = runShellCommand(fs, "git commit -m Yangi fayl").fs;
    expect(runShellCommand(fs, "git diff").lines).toEqual([]);

    fs = runShellCommand(fs, "echo Yangi > yangi.txt").fs;
    expect(runShellCommand(fs, "git diff").lines).toEqual([
      "modified: yangi.txt",
    ]);
  });

  it("rejects unknown git subcommands", () => {
    const fs = runShellCommand(sampleFs(), "git init").fs;

    expect(runShellCommand(fs, "git frobnicate").lines).toEqual([
      "git: 'frobnicate' is not a git command",
    ]);
  });
});
