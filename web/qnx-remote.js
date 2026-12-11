/* Read public build metadata only. Browser code never receives QNX credentials. */
(function () {
  "use strict";
  var workflow = "https://github.com/wilisail/everyware/actions/workflows/qnx-build.yml";
  var endpoint = "https://api.github.com/repos/wilisail/everyware/actions/workflows/qnx-build.yml/runs?branch=main&event=workflow_dispatch&per_page=1";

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
    module.exports = {describeRun: describeRun};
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
      if (!response.ok) throw new Error(response.status === 404 ?
        "The workflow is not available yet. Open the setup guide." :
        "GitHub status is unavailable (HTTP " + response.status + "). Open the build page.");
      var view = describeRun(await response.json());
      status.textContent = view.label;
      detail.textContent = view.detail;
      result.href = view.url;
      result.hidden = false;
    } catch (error) {
      status.textContent = "Remote build: status unavailable";
      detail.textContent = error.name === "AbortError" ?
        "Status lookup timed out. The conveyor is unaffected; open the build page or retry later." : error.message;
      result.href = workflow;
      result.hidden = false;
    } finally {
      clearTimeout(timer);
      button.disabled = false;
    }
  }
  button.addEventListener("click", refresh);
  refresh();  // One read on load, separate from the conveyor's polling loop.
})();
