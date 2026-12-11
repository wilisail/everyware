/* Read public build metadata only. Browser code never receives QNX credentials. */
(function () {
  "use strict";
  var workflow = "https://github.com/wilisail/everyware/actions/workflows/qnx-build.yml";
  var endpoint = "https://api.github.com/repos/wilisail/everyware/actions/workflows/qnx-build.yml/runs?branch=main&event=workflow_dispatch&per_page=1";

  function describeRecordedBuild(reason) {
    // Reviewed project evidence, not a replacement for live workflow metadata.
    // See docs/evidence/qnx-2026-12-11/README.md and its original JSON reports.
    return {
      label: "Recorded QNX build: passed (11 Dec 2026)",
      detail: "Live lookup unavailable: " + reason +
        " Saved run #1 compiled source 4c02bcefa5c6 for QNX 8 x86-64 and passed its evidence checks. " +
        "This is a recorded result; the latest workflow status and QNX OS execution are not established here.",
      url: "https://github.com/wilisail/everyware/actions/runs/48762054325"
    };
  }

  function describeRun(payload) {
    if (!payload || !Array.isArray(payload.workflow_runs)) {
      throw new Error("Unexpected build-status response.");
    }
    if (!payload.workflow_runs.length) {
      return {label: "Remote build: not run", detail: "Set up build access, then run the QNX controller build on main.", url: workflow};
    }
    var run = payload.workflow_runs[0];
    if (!run || !Number.isSafeInteger(run.id) || run.id <= 0 ||
        run.head_branch !== "main" || run.event !== "workflow_dispatch" ||
        run.path !== ".github/workflows/qnx-build.yml" ||
        !/^[a-f0-9]{40}$/.test(run.head_sha || "")) {
      throw new Error("Build metadata did not match the expected workflow.");
    }
    var label;
    if (run.status === "completed") {
      label = run.conclusion === "success" ? "Remote workflow: succeeded" :
        "Remote workflow: " + (["failure", "cancelled", "timed_out", "skipped", "action_required", "neutral", "stale"].indexOf(run.conclusion) >= 0 ? run.conclusion : "not verified");
    } else if (["queued", "in_progress", "waiting", "requested", "pending"].indexOf(run.status) >= 0) {
      label = "Remote workflow: " + run.status.replace(/_/g, " ");
    } else {
      throw new Error("Unknown build status.");
    }
    return {label: label,
      detail: "Source commit " + run.head_sha.slice(0, 12) + ". Open the result for compiler and artifact checks. QNX OS execution is not validated here.",
      url: "https://github.com/wilisail/everyware/actions/runs/" + run.id};
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {describeRun: describeRun, describeRecordedBuild: describeRecordedBuild};
  }
  if (typeof document === "undefined") return;
  var button = document.getElementById("qnxRemoteRefresh");
  if (!button) return;
  var status = document.getElementById("qnxRemoteStatus");
  var detail = document.getElementById("qnxRemoteDetail");
  var result = document.getElementById("qnxRemoteResult");

  async function refresh() {
    if (button.disabled) return;
    button.disabled = true;
    status.textContent = "Remote build: checking…";
    var controller = new AbortController();
    var timer = setTimeout(function () { controller.abort(); }, 8000);
    try {
      var response = await fetch(endpoint, {
        headers: {Accept: "application/vnd.github+json"},
        credentials: "omit", signal: controller.signal
      });
      if (!response.ok) {
        var reason = "GitHub returned HTTP " + response.status + ".";
        try {
          var failure = await response.json();
          if (failure && typeof failure.message === "string") {
            reason += " " + failure.message.slice(0, 180);
          }
        } catch (ignored) { /* Some denied responses have no JSON body. */ }
        throw new Error(reason);
      }
      var view = describeRun(await response.json());
      status.textContent = view.label;
      detail.textContent = view.detail;
      result.href = view.url;
      result.hidden = false;
    } catch (error) {
      var reason = error.name === "AbortError" ? "GitHub status lookup timed out." : error.message;
      var saved = describeRecordedBuild(reason);
      status.textContent = saved.label;
      detail.textContent = saved.detail;
      result.href = saved.url;
      result.hidden = false;
    } finally {
      clearTimeout(timer);
      button.disabled = false;
    }
  }
  button.addEventListener("click", refresh);
  refresh();  // One read on load, separate from the conveyor's polling loop.
})();
