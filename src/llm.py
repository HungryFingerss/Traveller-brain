import subprocess
import sys
import tempfile

# One place for calling the brain's model: Claude Code in print mode, run from an empty temporary folder,
# so no CLAUDE.md, project files, plugin hooks or MCP servers reach it. It only sees the prompt we send.

MODEL = "opus"
TIMEOUT_S = 600

COMMAND = [
    "claude", "-p",
    "--model", MODEL,
    "--tools", "",                     # no tools: it can't read or write any file itself
    "--no-session-persistence",        # nothing saved after the call
    "--setting-sources", "project",    # skip the user settings, so no plugin hooks run
    "--strict-mcp-config",             # no MCP servers
]


def ask(prompt):
    # Returns the reply text. Raises RuntimeError if the call fails.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as empty_folder:
        try:
            result = subprocess.run(
                COMMAND,
                input=prompt,             # the prompt goes in through stdin
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=TIMEOUT_S,
                cwd=empty_folder,         # run inside the empty folder
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"no reply after {TIMEOUT_S} seconds")
        except FileNotFoundError:
            raise RuntimeError("the claude command was not found")

    if result.returncode != 0:
        raise RuntimeError(f"claude exited with code {result.returncode}: {result.stderr.strip()}")
    return result.stdout


if __name__ == "__main__":
    # Quick test: python src/llm.py
    sys.stdout.reconfigure(encoding="utf-8")
    print(ask("Reply with only the word: ok"))
