
import time

from datetime import datetime

from typing import List

import httpx

from fastapi import FastAPI, Form

from fastapi.responses import HTMLResponse, RedirectResponse

from pydantic import BaseModel



app = FastAPI(title="PulseGuard — API Uptime & Latency Monitor")



# In-memory store pre-seeded with real endpoints to test immediately

TARGETS = [

    {"name": "GitHub API", "url": "https://www.githubstatus.com/api/v2/status.json", "history": []},

    {"name": "Google Search", "url": "https://www.google.com", "history": []},

    {"name": "HTTPBin Delay Test", "url": "https://httpbin.org/status/200", "history": []},

]



async def check_endpoint(target: dict):

    start = time.perf_counter()

    status_code = 0

    healthy = False

    error_msg = ""

    try:

        async with httpx.AsyncClient(timeout=5.0, follow_redirects=True) as client:

            resp = await client.get(target["url"])

            status_code = resp.status_code

            healthy = 200 <= status_code < 400

    except Exception as exc:

        error_msg = type(exc).__name__



    latency_ms = round((time.perf_counter() - start) * 1000, 1)

    # Flag latency spike > 800ms as degraded

    state = "DOWN" if not healthy else ("DEGRADED" if latency_ms > 800 else "HEALTHY")



    record = {

        "timestamp": datetime.utcnow().strftime("%H:%M:%S UTC"),

        "status_code": status_code,

        "latency_ms": latency_ms,

        "state": state,

        "error": error_msg,

    }

    target["history"].insert(0, record)

    target["history"] = target["history"][:20]  # Keep last 20 checks

    return record



@app.get("/api/pulse")

async def run_pulse_checks():

    results = []

    for t in TARGETS:

        latest = await check_endpoint(t)

        up_count = sum(1 for h in t["history"] if h["state"] != "DOWN")

        uptime_pct = round((up_count / len(t["history"])) * 100, 1)

        avg_latency = round(sum(h["latency_ms"] for h in t["history"]) / len(t["history"]), 1)

        results.append({

            "name": t["name"],

            "url": t["url"],

            "latest": latest,

            "uptime_pct": uptime_pct,

            "avg_latency_ms": avg_latency,

            "checks": len(t["history"]),

        })

    return {"service": "PulseGuard", "targets": results}



@app.post("/add")

async def add_target(name: str = Form(...), url: str = Form(...)):

    if not url.startswith(("http://", "https://")):

        url = "https://" + url

    TARGETS.append({"name": name.strip(), "url": url.strip(), "history": []})

    return RedirectResponse(url="/", status_code=303)



@app.get("/", response_class=HTMLResponse)

async def dashboard():

    return """

    <!DOCTYPE html>

    <html lang="en">

    <head>

      <meta charset="UTF-8" />

      <meta name="viewport" content="width=device-width, initial-scale=1.0" />

      <title>PulseGuard — Real-Time Uptime & Latency Guard</title>

      <script src="https://cdn.tailwindcss.com"></script>

    </head>

    <body class="bg-slate-950 text-slate-100 min-h-screen p-6 font-sans">

      <div class="max-w-5xl mx-auto">

        <header class="flex flex-col sm:flex-row sm:items-center sm:justify-between border-b border-slate-800 pb-5 mb-6">

          <div>

            <h1 class="text-3xl font-bold tracking-tight text-emerald-400">PulseGuard</h1>

            <p class="text-slate-400 text-sm mt-1">Real-Time Service Health, Latency & Anomaly Monitor</p>

          </div>

          <button onclick="runChecks()" class="mt-4 sm:mt-0 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold px-4 py-2 rounded-lg transition">

            Run Pulse Check Now

          </button>

        </header>



        <form action="/add" method="post" class="grid grid-cols-1 sm:grid-cols-3 gap-3 bg-slate-900 p-4 rounded-xl border border-slate-800 mb-6">

          <input name="name" required placeholder="Service Name (e.g. GitHub Status)" class="bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm" />

          <input name="url" required placeholder="https://www.githubstatus.com" class="bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm" />

          <button type="submit" class="bg-indigo-600 hover:bg-indigo-500 font-medium rounded-lg px-4 py-2 text-sm transition">+ Add Endpoint</button>

        </form>



        <div id="grid" class="grid grid-cols-1 md:grid-cols-3 gap-4"></div>

      </div>



      <script>

        async function runChecks() {

          const res = await fetch('/api/pulse');

          const data = await res.json();

          const grid = document.getElementById('grid');

          grid.innerHTML = data.targets.map(t => {

            const color = t.latest.state === 'HEALTHY' ? 'text-emerald-400 border-emerald-500/40' :

                          t.latest.state === 'DEGRADED' ? 'text-amber-400 border-amber-500/40' :

                          'text-rose-400 border-rose-500/40';

            return `

              <div class="bg-slate-900 border ${color} rounded-xl p-5 shadow-lg">

                <div class="flex justify-between items-start">

                  <div>

                    <h2 class="font-bold text-lg text-white">${t.name}</h2>

                    <p class="text-xs text-slate-400 truncate max-w-[200px]">${t.url}</p>

                  </div>

                  <span class="text-xs font-bold px-2.5 py-1 rounded-full bg-slate-950 ${color}">${t.latest.state}</span>

                </div>

                <div class="mt-5 grid grid-cols-2 gap-3 text-sm">

                  <div class="bg-slate-950 p-3 rounded-lg">

                    <p class="text-slate-400 text-xs">Latency</p>

                    <p class="text-xl font-semibold text-white">${t.latest.latency_ms} ms</p>

                  </div>

                  <div class="bg-slate-950 p-3 rounded-lg">

                    <p class="text-slate-400 text-xs">Uptime (${t.checks} checks)</p>

                    <p class="text-xl font-semibold text-white">${t.uptime_pct}%</p>

                  </div>

                </div>

                <p class="text-xs text-slate-500 mt-4">HTTP ${t.latest.status_code || 'ERR'} • Avg ${t.avg_latency_ms} ms • ${t.latest.timestamp}</p>

              </div>

            `;

          }).join('');

        }

        runChecks();

        setInterval(runChecks, 15000);

      </script>

    </body>

    </html>

    """

