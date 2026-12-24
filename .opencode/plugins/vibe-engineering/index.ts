/**
 * Vibe Coding Engineering System — OpenCode V2 Server Plugin
 * Uses official @opencode/plugin V2 API (Plugin.define + setup(ctx)).
 * Delegates policy, secret redaction, and fast incremental checks to the
 * shared Python engine bridge (engine/hooks/opencode_bridge.py).
 */
import { Plugin } from "@opencode/plugin";
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import os from "node:os";
import path from "node:path";

interface BridgeResult {
  decision?: "allow" | "ask" | "deny";
  reason?: string;
  status?: string;
  summary?: string;
}

function findBridge(dirs: Array<string | undefined>): string | null {
  for (const dir of dirs) {
    if (!dir) continue;
    let current = path.resolve(dir);
    for (let depth = 0; depth < 10; depth++) {
      const candidate = path.join(current, "engine", "hooks", "opencode_bridge.py");
      if (existsSync(candidate)) return candidate;
      const parent = path.dirname(current);
      if (parent === current) break;
      current = parent;
    }
  }
  return null;
}

export default Plugin.define({
  id: "vibe.engineering",
  async setup(ctx) {
    const cwd = ctx.location.directory;
    const projectDir = (ctx.location as { project?: { directory?: string } }).project?.directory;
    const globalEngineRoot = process.env.VIBE_ENGINE_HOME || path.join(os.homedir(), ".local", "share", "vibe-coding-engineering-system");
    const bridgePath = findBridge([cwd, projectDir, globalEngineRoot]);
    const strictSafety = ctx.options?.strictSafety !== false;
    await ctx.storage.set(
      "autoEngineeringMode",
      ctx.options?.autoEngineering !== false,
    );

    function callBridge(payload: Record<string, unknown>): BridgeResult {
      const proc = bridgePath
        ? spawnSync("python3", [bridgePath], {
            cwd,
            input: JSON.stringify({ ...payload, cwd }),
            encoding: "utf-8",
            timeout: 15_000,
          })
        : spawnSync("python3", ["-m", "engine.hooks.opencode_bridge"], {
            cwd,
            input: JSON.stringify({ ...payload, cwd }),
            encoding: "utf-8",
            timeout: 15_000,
          });
      if (proc.error || proc.status !== 0 || !proc.stdout.trim()) {
        return {
          decision: "deny",
          reason: `Vibe OpenCode bridge failed closed: ${proc.error?.message || proc.stderr || "empty output"}`,
        };
      }
      try {
        return JSON.parse(proc.stdout.trim()) as BridgeResult;
      } catch {
        return {
          decision: "deny",
          reason: "Vibe OpenCode bridge returned invalid JSON (fail-closed)",
        };
      }
    }

    // Apply shared shell policy before OpenCode resolves/requests permission.
    if (strictSafety) {
      await ctx.permission.hook("evaluate", (event) => {
        if (event.action !== "shell") return;

        for (const command of event.resources) {
          const res = callBridge({
            action: "before_tool",
            tool: "shell",
            input: { command },
          });
          if (res.decision === "deny") {
            event.effect = "deny";
            event.message =
              res.reason ||
              "Blocked by Vibe Coding Engineering System safety policy.";
            return;
          }
          if (res.decision === "ask") {
            event.effect = "ask";
            event.message =
              res.reason || "This command requires human approval.";
          }
        }
      });
    }

    // Before Tool Execution — Safety Gate (Protected files, secrets, destructive shell)
    if (strictSafety) {
      await ctx.tool.hook("execute.before", (event) => {
        const res = callBridge({
          action: "before_tool",
          tool: event.tool,
          input: event.input,
        });
        if (res.decision === "deny") {
          throw new Error(
            res.reason ||
              "Blocked by Vibe Coding Engineering System safety gate.",
          );
        }
      });
    }

    // After Tool Execution — Incremental Fast Validation on modified files
    await ctx.tool.hook("execute.after", (event) => {
      if (["write", "edit", "patch"].includes(event.tool)) {
        callBridge({
          action: "after_tool",
          tool: event.tool,
          input: event.input,
        });
      }
    });

    // Shell environment safeguard
    await ctx.shell.hook("create.before", (event) => {
      event.env.VIBE_AUTO_ENGINEERING = "1";
    });
  },
});
