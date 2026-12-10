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
