import json, os, subprocess, tempfile, time

def llm(prompt, system, model="claude-haiku-4-5", effort=None, pensar=False):
    """Una llamada a `claude -p` pelado (sin tools ni settings)."""
    cmd = ["claude", "-p", prompt, "--model", model, "--system-prompt", system, "--tools", "", "--strict-mcp-config",
           "--setting-sources", "", "--no-session-persistence", "--output-format", "json"]
    if effort: cmd += ["--effort", effort]
    env = dict(os.environ)
    if not pensar:
        env["MAX_THINKING_TOKENS"] = "0"
        cmd += ["--settings", '{"alwaysThinkingEnabled":false}']
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=tempfile.gettempdir(), env=env, timeout=180, stdin=subprocess.DEVNULL)
    try: d = json.loads(r.stdout)
    except ValueError: raise RuntimeError((r.stdout + r.stderr)[:300])
    if d.get("is_error"): raise RuntimeError(str(d.get("result"))[:300])
    u = d["usage"]
    return {"texto": d["result"], "out": u["output_tokens"], "think": u.get("output_tokens_details", {}).get("thinking_tokens", 0),
            "in": u["input_tokens"] + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0),
            "usd": d["total_cost_usd"], "api_s": d["duration_api_ms"] / 1000, "s": time.time() - t}
