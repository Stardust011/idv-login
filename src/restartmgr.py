"""Restart the application after a user-requested state change."""

import logging
import os
import subprocess
import sys
import time

from envmgr import genv

logger = logging.getLogger("restartmgr")


def restart_self(reason: str = "", *, debug_mode=None):
    try:
        if reason:
            logger.info("即将重启: %s", reason)
        genv.set("last_run_state", "restart", True)
        genv.set("last_run_state_ts", int(time.time()), True)
    except Exception:
        pass

    try:
        from main import handle_exit
        handle_exit()
    except Exception:
        pass

    macos_frozen = sys.platform == "darwin" and bool(getattr(sys, "frozen", False))
    if macos_frozen:
        try:
            genv.set("last_run_state", "restart", True)
            genv.set("last_run_state_ts", int(time.time()), True)
        except Exception:
            pass

    args = genv.get("TOOL_COMMAND") + sys.argv[1:]
    if debug_mode is not None:
        args = [arg for arg in args if arg != "--debug"]
        if debug_mode:
            args.append("--debug")

    cwd = genv.get("SCRIPT_DIR") or os.getcwd()
    if macos_frozen:
        cwd = genv.get("FP_WORKDIR") or os.getcwd()
        try:
            os.chdir(cwd)
        except Exception:
            pass
        try:
            os.execv(sys.executable, args)
        except Exception:
            pass

    try:
        subprocess.Popen(args, cwd=cwd)
    except Exception:
        subprocess.Popen(args)
    os._exit(0)
