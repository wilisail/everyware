#!/usr/bin/env python3
"""Prepare an official, private SDK on an owner-triggered GitHub Actions runner.

No SDK, cookie, password or licence file is published or put in an Actions cache.
This helper does not certify a build: the existing qcc adapter and evidence check
must subsequently succeed.
"""
from __future__ import annotations

from collections import deque
import codecs
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import http.cookiejar
import json
import os
from pathlib import Path
import re
import selectors
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, HTTPCookieProcessor, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
INSTALLER_URL = "https://www.qnx.com/download/download/79441/qnx-setup-2.0.4-202501021438-linux.run"
INSTALLER_MD5 = "bca161a97ab3e14189cf8e7c8227fb7d"
INSTALLER_BYTES = 104701288
REQUIRED = ("QNX_USER", "QNX_PASSWORD", "QNX_LICENSE_KEY")


class SetupError(RuntimeError):
    pass


def redacted(text, credentials):
    """Protect complete lines before they enter stdout or the public report."""
    for value in sorted(credentials.values(), key=len, reverse=True):
        if value:
            text = text.replace(value, "[redacted]")
    user = credentials.get("QNX_USER", "")
    if user:
        text = text.replace(re.sub(r"[^A-Za-z0-9]", "_", user), "[account]")
    return re.sub(r"\b[A-Z0-9]{4}(?:-[A-Z0-9]{4}){4}\b", "[licence]", text)


def credentials_from(env):
    missing = [name for name in REQUIRED if not env.get(name)]
    if missing:
        raise SetupError("Missing repository secrets: " + ", ".join(missing))
    credentials = {name: env[name] for name in REQUIRED}
    if any(any(char in value for char in "\r\n\0") for value in credentials.values()):
        raise SetupError("Credentials must each be a single line.")
    return credentials


class QnxRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urlsplit(newurl)
        host = (parsed.hostname or "").lower()
        if parsed.scheme != "https" or not (host == "qnx.com" or host.endswith(".qnx.com")):
            raise SetupError("Installer redirect did not stay on an HTTPS QNX host.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def endpoint_status(host):
    """A 301/403 still proves HTTPS responded; do not call it download permission."""
    opener = build_opener(NoRedirect())
    try:
        with opener.open(Request("https://" + host + "/", method="HEAD"), timeout=12) as response:
            return {"host": host, "https_responded": True, "http_status": response.status}
    except HTTPError as exc:
        return {"host": host, "https_responded": True, "http_status": exc.code}
    except OSError as exc:
        return {"host": host, "https_responded": False, "error": type(exc).__name__}


@contextmanager
def options_file(directory, credentials):
    """QNX recommends @options-file to keep passwords out of its argument log."""
    fd, name = tempfile.mkstemp(prefix="myqnx-", suffix=".opts", dir=directory)
    path = Path(name)
    try:
        with os.fdopen(fd, "w") as stream:
            stream.write("\n".join(("-myqnx.user", credentials["QNX_USER"],
                                    "-myqnx.password", credentials["QNX_PASSWORD"],
                                    "-addLicenseKey", credentials["QNX_LICENSE_KEY"])) + "\n")
        yield path
    finally:
        path.unlink(missing_ok=True)


def download_installer(directory, credentials):
    """Use the vendor's login/download flow, TLS and published size/checksum."""
    cookies = http.cookiejar.CookieJar()
    opener = build_opener(HTTPCookieProcessor(cookies), QnxRedirects())
    data = urlencode({"userlogin": credentials["QNX_USER"],
                      "password": credentials["QNX_PASSWORD"]}).encode()
    with opener.open(Request("https://www.qnx.com/account/login.html", data=data), timeout=30) as response:
        response.read(65536)  # Discard the account page; never log its contents.
    destination = directory / "qnx-setup.run"
    digest = hashlib.md5(usedforsecurity=False)  # Vendor-published integrity value.
    received = 0
    started = time.monotonic()
    try:
        with opener.open(INSTALLER_URL, timeout=30) as response, destination.open("wb") as stream:
            while True:
                if time.monotonic() - started > 180:
                    raise SetupError("Software Center download exceeded three minutes.")
                block = response.read(1024 * 1024)
                if not block:
                    break
                received += len(block)
                if received > INSTALLER_BYTES:
                    raise SetupError("Downloaded installer exceeds the pinned vendor size.")
                digest.update(block)
                stream.write(block)
        if received != INSTALLER_BYTES or digest.hexdigest() != INSTALLER_MD5:
            raise SetupError("Installer size/checksum mismatch; authentication or download failed.")
        destination.chmod(0o700)
        return destination
    except Exception:
        destination.unlink(missing_ok=True)
        raise


def stop_group(process):
    """Stop only this helper's child process group, including the SDK's Java child."""
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass
    # A wrapper can exit before its Java child. The isolated group is still ours.
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait(timeout=5)


def run_command(command, *, stage, credentials, timeout, cwd, heartbeat=15):
    print(stage + ": starting", flush=True)
    process = subprocess.Popen(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               start_new_session=True)
    started = last_notice = time.monotonic()
    buffer = ""
    decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
    recent = deque(maxlen=6)
    selector = selectors.DefaultSelector()
    selector.register(process.stdout, selectors.EVENT_READ)
    try:
        while selector.get_map():
            now = time.monotonic()
            if now - started > timeout:
                raise SetupError(stage + " exceeded " + str(timeout) + " seconds; stopped its process group.")
            if now - last_notice >= heartbeat:
                free = shutil.disk_usage(cwd).free / (1024 ** 3)
                print(stage + ": waiting, " + str(int(now - started)) +
                      "s elapsed; " + format(free, ".1f") + " GiB free", flush=True)
                last_notice = now
            for key, _ in selector.select(timeout=0.5):
                block = os.read(key.fileobj.fileno(), 4096)
                if not block:
                    buffer += decoder.decode(b"", final=True)
                    selector.unregister(key.fileobj)
                    continue
                buffer += decoder.decode(block)
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    safe = redacted(line, credentials)
                    print(safe, flush=True)
                    recent.append(safe)
                if len(buffer) > 65536:
                    raise SetupError(stage + " produced an unexpectedly long log line.")
        if buffer:
            safe = redacted(buffer, credentials)
            print(safe, flush=True)
            recent.append(safe)
        try:
            code = process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            raise SetupError(stage + " closed its output without exiting.")
        if code:
            raise SetupError(stage + " failed (exit " + str(code) + "). " + " | ".join(recent))
    except BaseException:
        stop_group(process)
        raise
    finally:
        selector.close()
        process.stdout.close()


def main():
    output = ROOT / "build/qnx"
    output.mkdir(parents=True, exist_ok=True)
    report_path = output / "remote-setup.json"
    env_path = output / "remote-sdk-env.path"
    env_path.unlink(missing_ok=True)
    report = {"schema": 1, "timestamp": datetime.now(timezone.utc).isoformat(),
              "status": "blocked", "stage": "configuration",
              "qnx_build_validated": False, "qnx_runtime_validated": False,
              "installer_url": INSTALLER_URL, "installer_md5": INSTALLER_MD5,
              "commit": os.environ.get("GITHUB_SHA", "")}
    credentials = {}
    try:
        if os.environ.get("GITHUB_ACTIONS") != "true":
            raise SetupError("Run this installer through the owner-triggered QNX build workflow.")
        credentials = credentials_from(os.environ)
        report["stage"] = "connectivity"
        report["endpoints"] = [endpoint_status(host) for host in ("www.qnx.com", "support7.qnx.com")]
        for result in report["endpoints"]:
            print(result["host"] + ": " + ("HTTPS responded (HTTP " + str(result["http_status"]) + ")"
                  if result["https_responded"] else "HTTPS connection failed"), flush=True)
        if not all(result["https_responded"] for result in report["endpoints"]):
            raise SetupError("QNX download endpoint unreachable from this runner. No SDK download attempted.")
        private = Path(tempfile.mkdtemp(prefix="everyware-qnx-", dir=os.environ.get("RUNNER_TEMP")))
        report["stage"] = "software-center-download"
        print("Downloading pinned official Software Center installer…", flush=True)
        installer = download_installer(private, credentials)
        report["installer_verified"] = True
        report["stage"] = "software-center-install"
        run_command([str(installer), "force-override", "disable-auto-start", "agree-to-license-terms",
                     str(private / "qsc")], stage="Software Center installation",
                    credentials=credentials, timeout=120, cwd=private)
        client = private / "qsc/qnxsoftwarecenter/qnxsoftwarecenter_clt"
        sdk = private / "qnx800"
        with options_file(private, credentials) as auth:
            report["stage"] = "licence"
            run_command([str(client), "@" + str(auth)], stage="QNX licence activation",
                        credentials=credentials, timeout=90, cwd=private)
            auth.write_text("\n".join(("-myqnx.user", credentials["QNX_USER"],
                                       "-myqnx.password", credentials["QNX_PASSWORD"])) + "\n")
            report["stage"] = "sdk-install"
            run_command([str(client), "@" + str(auth), "-destination", str(sdk),
                         "-mirrorBaseline", "qnx800", "-setDebugSymbolsEnabled=false",
                         "-setPolicy=conservative", "-installBaseline", "com.qnx.qnx800"],
                        stage="QNX SDK installation", credentials=credentials, timeout=600, cwd=private)
        sdk_env = sdk / "qnxsdp-env.sh"
        if not sdk_env.is_file():
            raise SetupError("Installer returned without an SDK environment script.")
        env_path.write_text(str(sdk_env) + "\n")
        report.update(status="installed", stage="sdk-installed",
                      next="Run the genuine qcc build and evidence check; installation alone is not a build.")
        return 0
    except (SetupError, OSError, ValueError) as exc:
        report.update(status="failed", reason=redacted(str(exc), credentials))
        print("QNX remote setup stopped: " + report["reason"], file=sys.stderr, flush=True)
        return 2
    finally:
        report_path.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
