# PolyGuru Weather 🌾🌦️

> **Agricultural Field GIS Polygon Management & WeatherNext 2 BigQuery AI Forecast Integration**

[![Google Cloud Run](https://img.shields.io/badge/Google%20Cloud-Cloud%20Run-4285F4?logo=googlecloud)](https://polyguru-557450838719.europe-west3.run.app)
[![BigQuery](https://img.shields.io/badge/Database-Google%20BigQuery-34A853?logo=googlecloud)](https://cloud.google.com/bigquery)
[![License: MIT](https://img.shields.io/badge/License-MIT-FBBC04.svg)](LICENSE)

---

## 📌 Overview

**PolyGuru Weather** is a high-performance web application designed for precision agriculture parcel management. It pairs real-time GIS polygon vertex editing with 15-day AI weather forecast analytics powered by **Google Cloud BigQuery** and **WeatherNext 2** models.

* **Live Demo**: [https://polyguru-557450838719.europe-west3.run.app](https://polyguru-557450838719.europe-west3.run.app)
* **Design Document**: View [design_doc.html](design_doc.html) for full system architecture.

---

## ✨ Features

- 🛰️ **Interactive Satellite Field Map**: High-resolution Google Satellite view displaying field boundaries for agricultural parcels around Baasdorf, Germany.
- 📐 **Real-Time Geodesic Surface Calculation ($ha$)**: Instant recalculation of hectare sizes upon drawing or modifying polygon vertices.
- 🌦️ **WeatherNext 2 15-Day AI Forecasts**: 64-member ensemble confidence bands ($P_{10}$ to $P_{90}$), precipitation risk meters, and wind vector analytics.
- ⚡ **Live BigQuery Integration**: Automatic synchronization with dataset `aosterloh-cs-muc.weathernext_demo.fields` in location `EU`.
- 🔒 **Standalone Password Protection Gate**: Zero-cache authentication overlay protecting application views (`APP_PASSWORD`).

---

## 🚀 Quick Start (Local Setup)

```bash
# 1. Clone repository
git clone https://github.com/aosterloh/polyguru.git
cd polyguru

# 2. Set environment variables (optional)
export APP_PASSWORD="poly2026"
export PORT=8080

# 3. Run server
python3 server.py
```

Access the app at `http://localhost:8080`.

---

## ☁️ Deploying to Google Cloud Run

```bash
gcloud run deploy polyguru \
  --source . \
  --project aosterloh-cs-muc \
  --region europe-west3 \
  --allow-unauthenticated
```

---

## 📄 Documentation

For full details on system architecture, data models, and BigQuery spatial SQL queries, open [design_doc.html](design_doc.html).
