"use client";

import { useEffect, useRef } from "react";
import { useTranslations } from "next-intl";
import { Terminal } from "@xterm/xterm";
import { FitAddon } from "@xterm/addon-fit";
import "@xterm/xterm/css/xterm.css";
import type { SceneActor, SceneDocument } from "@/lib/scenes/types";
import {
  buildVirtualFs,
  promptFor,
  runShellCommand,
  type VirtualFs,
} from "@/lib/scenes/terminal";
import type { ActorStates } from "@/lib/scenes/player";

function TerminalSession({
  actor,
  onCommand,
}: {
  actor: SceneActor;
  onCommand?: (line: string) => void;
}) {
  const containerRef = useRef<HTMLDivElement>(null);
  const onCommandRef = useRef(onCommand);
  onCommandRef.current = onCommand;
  const t = useTranslations("Scene");

  useEffect(() => {
    const container = containerRef.current;
    if (!container) {
      return;
    }

    const terminal = new Terminal({
      cursorBlink: !window.matchMedia("(prefers-reduced-motion: reduce)")
        .matches,
      fontSize: 14,
      fontFamily: "ui-monospace, SFMono-Regular, Menlo, monospace",
      theme: {
        background: "#1d1b18",
        foreground: "#f4ebe0",
        cursor: "#f4ebe0",
      },
    });
    const fitAddon = new FitAddon();
    terminal.loadAddon(fitAddon);
    terminal.open(container);
    fitAddon.fit();

    let fs: VirtualFs = buildVirtualFs(actor.label);
    let line = "";
    terminal.writeln(t("terminalWelcome"));
    terminal.write(promptFor(fs));

    const disposable = terminal.onData((data) => {
      if (data === "\r") {
        terminal.write("\r\n");
        onCommandRef.current?.(line.trim());
        const result = runShellCommand(fs, line);
        fs = result.fs;
        line = "";
        if (result.clear) {
          terminal.clear();
        } else {
          for (const output of result.lines) {
            terminal.writeln(output);
          }
        }
        terminal.write(promptFor(fs));
        return;
      }
      if (data === "\x7f") {
        if (line.length > 0) {
          line = line.slice(0, -1);
          terminal.write("\b \b");
        }
        return;
      }
      if (data === "\x03") {
        terminal.write("^C\r\n");
        line = "";
        terminal.write(promptFor(fs));
        return;
      }
      if (data >= " ") {
        line += data;
        terminal.write(data);
      }
    });

    const observer = new ResizeObserver(() => fitAddon.fit());
    observer.observe(container);

    return () => {
      observer.disconnect();
      disposable.dispose();
      terminal.dispose();
    };
  }, [actor.label, t]);

  return (
    <div
      ref={containerRef}
      className="scene-terminal"
      data-actor-id={actor.id}
    />
  );
}

export function TerminalView({
  scene,
  states,
  onCommand,
}: {
  scene: SceneDocument;
  states: ActorStates;
  onCommand?: (line: string) => void;
}) {
  const visibleTerminalActors = scene.actors.filter(
    (actor) => actor.type === "terminal" && states[actor.id]?.visible,
  );
  if (visibleTerminalActors.length === 0) {
    return null;
  }

  return (
    <>
      {visibleTerminalActors.map((actor) => (
        <TerminalSession key={actor.id} actor={actor} onCommand={onCommand} />
      ))}
    </>
  );
}
