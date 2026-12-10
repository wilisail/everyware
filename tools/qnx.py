"""QNX compiler adapter and evidence checks. No SDK download, login or target boot."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import struct
import subprocess
import tempfile

VARIANTS = {"gcc_ntox86_64": (62, "x86_64"), "gcc_ntoaarch64le": (183, "aarch64")}
PROBE = """#if !defined(__QNX__) || __QNX__ < 800 || __QNX__ >= 900
#error Everyware requires a genuine QNX 8 target compiler
#endif
EVERYWARE_QNX_VERSION __QNX__
"""


def redact(text):
    # Never dump the environment. Mask known secret values if a compiler echoes one.
    for name, value in os.environ.items():
        if len(value) >= 6 and any(word in name.upper() for word in ("PASSWORD", "TOKEN", "SECRET", "LICENSE_KEY")):
            text = text.replace(value, "[redacted]")
    return text[-12000:]


def capture(command, *, input_text=None, cwd=None, timeout=10):
    try:
        result = subprocess.run(command, input=input_text, cwd=cwd, capture_output=True,
                                text=True, timeout=timeout)
        return {"command": list(map(str, command)), "exit_code": result.returncode,
                "output": redact(result.stdout + result.stderr)}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"command": list(map(str, command)), "exit_code": None, "error": redact(str(exc))}


def host_info():
    try:
        release = platform.freedesktop_os_release()
    except OSError:
        release = {}
    system, arch = platform.system(), platform.machine()
    distro, version = release.get("ID", ""), release.get("VERSION_ID", "")
    listed = arch.lower() in ("x86_64", "amd64") and (
        (system == "Linux" and ((distro == "ubuntu" and version in ("22.04", "24.04"))
                                or (distro == "rhel" and version.split(".")[0] == "9")))
        or (system == "Windows" and platform.release() == "11"))
    return {"system": system, "architecture": arch, "distro": distro, "version": version,
            "listed_os_family": listed,
            "support_note": ("OS family appears in SDP 8.0.6 host list; container/edition support remains unverified."
                             if listed else "This OS/architecture is not in the SDP 8.0.6 published host list."),
            "reference": "https://www.qnx.com/developers/docs/relnotes8.0/com.qnx.doc.release_notes/topic/8.0.6_prod_release_notes/8.0.6_rn.html"}


def find_compiler():
    found = shutil.which("qcc")
    if found:
        return found
    if os.environ.get("QNX_HOST"):
        path = Path(os.environ["QNX_HOST"]) / "usr/bin/qcc"
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    return None


def readiness(variant=None):
    variant = variant or os.environ.get("QNX_VARIANT", "gcc_ntox86_64")
    compiler = find_compiler()
    result = {"schema": 1, "timestamp": datetime.now(timezone.utc).isoformat(),
              "host": host_info(), "compiler": compiler, "variant": variant,
              "environment": {name + "_set": bool(os.environ.get(name)) for name in ("QNX_HOST", "QNX_TARGET")},
              "ready_for_compile_attempt": False, "qnx_version_macro": None,
              "licence": "Not inspected; a licensed compiler/link attempt is still required.",
              "runtime_validated": False}
    if variant not in VARIANTS:
        result.update(status="blocked", reason="Choose gcc_ntox86_64 or gcc_ntoaarch64le; no default-target substitution.")
        return result
    if not compiler:
        result.update(status="blocked", reason="QNX qcc is unavailable. Activate the privately installed SDK environment first.")
        return result
    result["compiler_version"] = capture([compiler, "--version"])
    result["available_targets"] = capture([compiler, "-V"])
    with tempfile.TemporaryDirectory(prefix="everyware-qnx-probe-") as directory:
        source = Path(directory) / "target-probe.c"
        source.write_text(PROBE)
        probe = capture([compiler, "-V" + variant, "-E", str(source)])
    probe["source"] = PROBE
    result["target_probe"] = probe
    match = re.search(r"^EVERYWARE_QNX_VERSION\s+(\d+)\s*$", probe.get("output", ""), re.MULTILINE)
    if result["compiler_version"]["exit_code"] != 0 or probe["exit_code"] != 0 or not match or not 800 <= int(match[1]) < 900:
        result.update(status="blocked", reason="Compiler/version or selected QNX 8 preprocessor probe failed. No host fallback was used.")
        return result
    result.update(ready_for_compile_attempt=True, qnx_version_macro=int(match[1]), status="probe passed",
                  reason="QNX target macro observed; compilation, linking and runtime remain separate checks.")
    return result


def elf_info(path):
    with Path(path).open("rb") as stream:
        header = stream.read(64)
    if len(header) < 64 or header[:4] != b"\x7fELF" or header[4:6] != b"\x02\x01":
        raise ValueError("Expected a 64-bit little-endian ELF artifact")
    return {"class": 64, "endianness": "little", "machine": struct.unpack_from("<H", header, 18)[0],
            "type": struct.unpack_from("<H", header, 16)[0],
            "scope": "Header/architecture inspection; ELF alone does not prove a QNX origin or runtime."}


def build_qnx(root, source_sha256, variant=None):
    out = root / "build/qnx"
    out.mkdir(parents=True, exist_ok=True)
    details = readiness(variant)
    variant = details["variant"]
    report = {"schema": 2, "target": "QNX 8.0 " + VARIANTS.get(variant, (None, variant))[1],
              "variant": variant, "timestamp": datetime.now(timezone.utc).isoformat(),
              "source_sha256": source_sha256, "compiler": details["compiler"], "toolchain": details,
              "build_succeeded": False, "runtime_validated": False, "status": "blocked",
              "sdp_patch_release": "Not inferred from compiler/GCC version; record installed SDP release separately."}
    if not details["ready_for_compile_attempt"]:
        report["reason"] = details["reason"]
    else:
        # A fresh attempt cannot accidentally reuse an old binary after a failed/no-output compile.
        with tempfile.TemporaryDirectory(prefix="attempt-", dir=out) as directory:
            candidate = Path(directory) / "conveyor-controller"
            command = [details["compiler"], "-V" + variant, "-DEVERYWARE_QNX_BUILD=1",
                       "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-I", str(root / "src"),
                       str(root / "src/controller.c"), str(root / "src/runner.c"), "-o", str(candidate)]
            attempt = capture(command, cwd=root, timeout=60)
            report.update(attempt, status="failed")
            try:
                if attempt["exit_code"] != 0:
                    raise ValueError("QNX compiler/link step failed; inspect its output privately.")
                artifact = elf_info(candidate)
                if artifact["machine"] != VARIANTS[variant][0] or artifact["type"] not in (2, 3):
                    raise ValueError("ELF target architecture/type does not match the selected variant")
                binary = out / "conveyor-controller"
                candidate.replace(binary)
                report.update(status="built", build_succeeded=True, binary=str(binary), artifact=artifact,
                              binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest())
            except (OSError, ValueError) as exc:
                report["reason"] = redact(str(exc))
    (out / "build-report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def evidence(root, source_sha256):
    """Recheck report/bytes without compiling, starting services or executing the artifact."""
    result = {"schema": 1, "qnx_build_current": False, "qnx_runtime_validated": False,
              "runtime_status": "No target execution evidence has been established by this tool.",
              "scope": "Local report/hash consistency, not independent certification or signature verification."}
    try:
        report = json.loads((root / "build/qnx/build-report.json").read_text())
        variant = report.get("variant")
        details = report.get("toolchain", {})
        checks = {"successful_report": report.get("schema") == 2 and report.get("build_succeeded") is True and report.get("exit_code") == 0,
                  "source_matches": report.get("source_sha256") == source_sha256,
                  "qnx8_probe": details.get("ready_for_compile_attempt") is True
                  and type(details.get("qnx_version_macro")) is int and 800 <= details["qnx_version_macro"] < 900,
                  "variant_matches": variant in VARIANTS and details.get("variant") == variant,
                  "target_matches": variant in VARIANTS and report.get("target") == "QNX 8.0 " + VARIANTS[variant][1]}
        binary = root / "build/qnx/conveyor-controller"
        if checks["successful_report"]:
            checks["binary_matches"] = report.get("binary_sha256") == hashlib.sha256(binary.read_bytes()).hexdigest()
            artifact = elf_info(binary)
            checks["architecture_matches"] = variant in VARIANTS and artifact["machine"] == VARIANTS[variant][0] and artifact["type"] in (2, 3)
        result.update(checks=checks, qnx_build_current=all(checks.values()), build_status=report.get("status"),
                      build_reason=report.get("reason"), variant=variant)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        result["reason"] = "Evidence is missing or unreadable: " + redact(str(exc))
    return result
