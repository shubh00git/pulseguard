
# PulseGuard



Real-time API uptime, latency, and anomaly monitor built with **FastAPI**.



**Live Demo:** https://pulseguard-f26r.onrender.com  

**Repository:** https://github.com/shubh00git/pulseguard



## Features

- **Live Pulse Checks:** Trigger instant health checks across all registered endpoints.

- **Latency & Uptime Tracking:** Displays current latency, rolling average latency, HTTP status code, and uptime percentage per service.

- **Dynamic Endpoint Management:** Add new public endpoints directly from the UI to monitor them in real time.

- **Mobile-First Dark UI:** Designed to read cleanly on both desktop and mobile screens.



## Tech Stack

- **Backend:** Python, FastAPI

- **Deployment:** Render

- **Source Control:** GitHub



## Disclaimer

All monitored endpoints and metrics in this project use public services for demonstration and personal learning purposes. No proprietary or employer-related data is used.




## Architecture & Flow



```mermaid

flowchart LR

    CS["Google Cloud Shell"] -->|git push| GH["GitHub"]

    GH -->|Auto-Deploy| RN["Render (FastAPI)"]

    User["Browser"] <-->|HTTPS| RN

    RN -->|HTTP GET| T1["GitHub Status"]

    RN -->|HTTP GET| T2["Google Search"]

    RN -->|HTTP GET| T3["HTTPBin"]
eof
