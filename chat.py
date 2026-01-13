import subprocess
import json
from pathlib import Path
from datetime import datetime

def run_cmd(cmd: list[str], timeout: int = 60 * 60) -> dict:
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, shell=False)
    return {
        "ok": p.returncode == 0,
        "code": p.returncode,
        "stdout": p.stdout,
        "stderr": p.stderr,
        "cmd": cmd,
    }

def save_json_log(payload: dict, prefix: str, base_dir: Path | None = None) -> Path:
    base = base_dir or Path.cwd()
    logs_dir = base / "logs"
    logs_dir.mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = logs_dir / f"{prefix}_{ts}.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path

def split_cmd(cmdline: str) -> list[str]:
    import shlex
    return shlex.split(cmdline, posix=False)

def scan_drivers(scan_cmdline: str, report_path: str | None = None) -> dict:
    cmd = split_cmd(scan_cmdline)
    result = run_cmd(cmd, timeout=60 * 30)

    updates = []
    rp = Path(report_path) if report_path else None
    if rp and rp.exists():
        try:
            data = json.loads(rp.read_text(encoding="utf-8"))
            updates = data.get("updates", data if isinstance(data, list) else [])
        except Exception:
            # se não for JSON, ignore (a UI pode exibir stdout/stderr)
            pass

    payload = {
        "ok": result["ok"],
        "result": result,
        "updates": updates,
        "report_path": str(rp) if rp else None,
    }
    return payload

def apply_drivers(apply_cmdline: str) -> dict:
    cmd = split_cmd(apply_cmdline)
    result = run_cmd(cmd, timeout=60 * 90)
    return {"ok": result["ok"], "result": result}
