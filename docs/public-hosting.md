# Public access: reviewer page and interactive workbench

The permanent reviewer page and the interactive workbench have different jobs.

- GitHub Pages serves the overview, screenshot walkthrough, source and reviewed QNX evidence. It does not run the C/Python backend or the MQTT/Modbus services.
- The public Docker deployment runs the same Linux C controller, Python HMI/gateway and real loopback protocols as Codespaces. Only HTTP is exposed publicly.
- The QNX SDK remains on the separate private build runner. The public host contains no SDK, myQNX password or licence key.

## Live workbench

[Open the public Everyware workbench](https://everyware-production.up.railway.app/). Service health was verified over public HTTPS on 11 December 2026: native C worker alive, Modbus connected, and broker/publisher/subscriber connected with fresh MQTT status. The Railway service uses port 8080; that is valid because the container reads the supplied PORT. The browser uses normal HTTPS.

## Deploy the interactive workbench without a payment card

Render's account verification requested a payment card during the user's setup. That route is paused. The already-tested Dockerfile is portable; no controller or protocol rewrite is needed.

Use [Railway](https://railway.com/new) with its Free plan or no-card introductory trial:

1. Continue with GitHub. Choose **Deploy from GitHub repo**, authorize only `wilisail/everyware`, and select that repository on `main`. If using a public-repository URL field, enter the full `https://github.com/wilisail/everyware` URL. An Agent chat containing only an owner/repository name does not itself attach a service.
2. Keep the repository root as the source. Railway detects the root `Dockerfile`; leave build/start command overrides empty.
3. Keep Railway's supplied `PORT` (the deployed service uses `8080`), or set one explicitly. This is a public port setting, not a secret.
4. Click the staged changes banner's **Deploy** button and wait for a successful deployment. In the **everyware service** Settings / Networking, generate a public domain targeting that same port. **Project Settings / Visibility** controls dashboard visibility and can remain Private.
5. Open the returned HTTPS domain and `/api/health`. Record the actual domain only after the workbench responds.

Railway's current pricing and Free-plan documentation, checked 11 December 2026, explicitly state that Free needs no card. The live pages list $5 monthly resource usage and sleeping/waking services; older cached docs can show $1. Check the actual allowance in the account dashboard. New accounts receive a separate one-time $5 trial grant valid for up to 30 days. The trial may require switching to Free and redeploying when it ends. Stay on Free/Trial, with one service and no added database, disk or paid resources.

Resource allowance is bounded: services stop when the free credit is exhausted. An account's verification state can restrict networking. If deployment asks for a card or paid upgrade, stop; this project does not depend on completing that verification. [Current Free plan](https://docs.railway.com/pricing/free-plan), [pricing](https://railway.com/pricing), [Docker detection](https://docs.railway.com/builds/dockerfiles).

The Docker image installs the pinned protocol libraries and builds the project C executable. It uses the host's PORT setting. Modbus stays on 127.0.0.1:1502 and MQTT on 127.0.0.1:1883 inside the same service. No QNX installation is involved. Counts, alarms and lesson progress reset when the process restarts. This is one shared simulated line; simultaneous visitors affect the same run.

For a session-only fallback, run the existing Codespace preview and set only port 8000's visibility to Public. Share the exact URL shown in Ports. It works while that Codespace and server run, uses the Codespaces allowance, and is not permanent hosting. Keep ports 1502 and 1883 private.

The existing `render.yaml` remains an optional deployment recipe; it is not the selected host and does not bypass Render's account checks.

## Validation

The public-host check workflow builds the actual Docker image, starts it with only HTTP mapped, and drives mixed-sort, MQTT-loss and Modbus-loss lessons through the HTTP API. It fails unless every observed checkpoint passes. This checks the Linux host deployment, not QNX OS execution.

Locally, with the preview already running, the same destructive test is:

    python3 tools/check_public_host.py --base http://127.0.0.1:8000

It resets/runs scenarios on that instance; use a disposable session.

## Enable the permanent reviewer page

In repository Settings → Pages, choose Deploy from a branch, main and /docs, then Save. The prepared docs/index.html and docs/assets files are the static page. Confirm the actual published URL in Pages settings before putting it in Devpost.

GitHub's repository connection cannot change the Pages account setting. No extra token or QNX credentials should be added for this step. [GitHub Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages).

The verified public HTTPS URL is recorded in docs/site-config.json as live_demo_url. The page enables its Launch interactive workbench link from that value. A missing URL is shown as pending, rather than inventing a live deployment.

For the final Devpost video, retain the Linux-operation / verified-QNX-cross-compilation distinction. QNX OS execution is not demonstrated.
