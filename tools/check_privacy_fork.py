from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def fail(message: str) -> None:
    raise SystemExit(f"Privacy fork check failed: {message}")


for relative in ("src/telemetry.py", "src/cloudSync.py", "src/hotfixmgr.py"):
    if (ROOT / relative).exists():
        fail(f"removed runtime module has reappeared: {relative}")

if not (ROOT / "src/restartmgr.py").is_file():
    fail("normal restart helper is missing")

requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8")
if "argon2-cffi" in requirements:
    fail("cloud-sync-only dependency argon2-cffi has reappeared")

local_handler = (ROOT / "src/local_handler.py").read_text(encoding="utf-8")
for route in ("/_idv-login/cloud-sync/", "/_idv-login/hotfix-"):
    if route in local_handler:
        fail(f"disabled API route has reappeared: {route}")

frontend = (ROOT / "assets/index.html").read_text(encoding="utf-8")
if "cloudSyncCard" in frontend or "/cloud-sync/" in frontend:
    fail("cloud-sync UI has reappeared")

for relative in (
    "src/channelHandler/miLogin/miChannel_windows.py",
    "src/channelHandler/miLogin/miChannel_legacy.py",
):
    source = (ROOT / relative).read_text(encoding="utf-8")
    https_checks = ('parsed.scheme == "https"', 'parsed_url.scheme == "https"')
    if "http://" in source or not any(check in source for check in https_checks):
        fail(f"Xiaomi login must use HTTPS and reject plaintext callbacks: {relative}")

print("Privacy fork checks passed")
