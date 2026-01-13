import os
import time
from pathlib import Path

def bytes_to_human(n: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    f = float(n)
    for u in units:
        if f < 1024:
            return f"{f:.2f} {u}"
        f /= 1024
    return f"{f:.2f} PB"

def get_user_temp_folder() -> Path:
    temp_path = os.environ.get("TEMP") or os.environ.get("TMP")
    if not temp_path:
        raise RuntimeError("Não encontrei as variáveis TEMP/TMP.")
    return Path(temp_path)

def is_safe_temp_folder(folder: Path) -> tuple[bool, str]:
    if not folder.exists() or not folder.is_dir():
        return False, "A pasta não existe ou não é uma pasta."
    resolved = folder.resolve()
    if len(resolved.parts) <= 2:
        return False, "Caminho muito amplo (ex.: C:\\). Bloqueado."
    if "temp" not in str(resolved).lower():
        return False, "Caminho não parece TEMP (segurança)."
    return True, "OK"

def preview_files(folder: Path, older_than_hours: float | None, recursive: bool, max_items: int = 5000) -> tuple[list[dict], int]:
    now = time.time()
    pattern = "**/*" if recursive else "*"
    files: list[dict] = []

    for p in folder.glob(pattern):
        if len(files) >= max_items:
            break
        try:
            if not p.is_file():
                continue

            if older_than_hours is not None:
                age_hours = (now - p.stat().st_mtime) / 3600
                if age_hours < older_than_hours:
                    continue

            size = p.stat().st_size
            files.append({"path": str(p), "bytes": size})
        except Exception:
            continue

    total = sum(x["bytes"] for x in files)
    return files, total

def delete_files(files: list[dict]) -> tuple[list[dict], list[dict], int]:
    deleted: list[dict] = []
    failed: list[dict] = []
    freed = 0

    for it in files:
        p = Path(it["path"])
        try:
            size = it.get("bytes", 0)
            p.unlink(missing_ok=True)
            deleted.append({"path": str(p), "bytes": size})
            freed += int(size or 0)
        except Exception as e:
            failed.append({"path": str(p), "error": str(e)})

    return deleted, failed, freed
