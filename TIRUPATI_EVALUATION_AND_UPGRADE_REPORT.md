# Tirupati (TTD) Crowd Management Benchmark, Retrofit Plan & Technology Upgrade Report

*Prepared for team review & implementation discussion*

---

## 1. How Tirupati (TTD) Manages Crowds Today

The **Tirumala Tirupati Devasthanams (TTD)** handles **50,000 to 100,000+ pilgrims daily** using a two-layer model:

1. **Physical Compartment Buffering (Vaikuntam Queue Complex — VQC-1 & VQC-2)**
   - Instead of one continuous outdoor line, pilgrims are routed into large interconnected holding halls (**compartments**) and outdoor overflow **blocks** (Narayangiri sheds).
   - One compartment fills to capacity → its gate closes → incoming pilgrims divert to the next compartment → compartments are released sequentially toward the main shrine.
   - **Core principle**: *Buffer & meter inflow in discrete batches so downstream corridors never compress.* (This is the exact same physical principle our **CPR** project automates at the gate level.)

2. **Modern Tech Layer (Recently Deployed by TTD)**
   - **AI-Integrated Command & Control Centre (ICCC)** at VQC-1 connected to **6,000+ AI CCTV cameras** across Tirumala and the Alipiri footpath.
   - **3D Digital Twin Maps**: Flags high-density zones (e.g., >500 people in a section) in red for security staff dispatch.
   - **Facial Recognition (FRT)** for missing persons (children/elderly) and **Slotted Sarva Darshan (SSD)** digital time-slot tokens to flatten arrival spikes.

---

## 2. Where Existing Infrastructure Still Has Gaps (Why CPR Fits)

Even in modernized complexes—and especially in **hundreds of Tier-2/Tier-3 temples, railway foot-overbridges, and festival pandals** that still use manual steel barricades *without* a ₹100Cr+ camera network—four operational gaps remain:

| Gap in Existing Systems | How CPR Addresses It |
| :--- | :--- |
| **1. Passive Dashboards vs. Active Gate Metering** | ICCC flags red zones on a screen, relying on human guards to run and close gates. CPR automates **90° → 45° → 0°** inflow pacing in **257 ms**. |
| **2. Smoke, Fog & Darkness Blind Spots** | Optical AI cameras + FRT fail in dense incense/camphor smoke, low light, or monsoon fog. **mmWave Radar** works regardless of visibility. |
| **3. Occlusion in Dense Queues** | Eye-level/angled CCTV loses headcounts when bodies overlap at 3.5+ p/m². |
| **4. High Cost of Full-Campus AI CCTV** | Mid-sized temples and stations cannot afford 6,000 GPU-backed cameras; they need low-cost, modular **edge pods** at choke points. |

---

## 3. How to Evaluate & Implement CPR in Existing Infrastructure (e.g., Tirupati VQC / Regional Temples)

To deploy CPR into an existing venue **without tearing down steel barricades or disrupting daily pilgrims**, follow a 3-phase retrofit pipeline:

### Phase 1: Shadow Evaluation (14–30 Days, Zero Actuation)
- **Where to mount**: Clamp non-invasive CPR sensor pods onto existing **compartment entry/exit steel arches**, **staircase landings**, and **narrow corridor bends**.
- **What it does**: Logs density, dwell time, and throughput alongside existing CCTV/guard logs—**without controlling any physical gates**.
- **Success metric**: Measure false-alarm rate, detection latency during smoke/peak hours, and lead time (minutes of warning before manual guards noticed congestion).

### Phase 2: Operator-Assisted Integration (ICCC / Marshal Alerts)
- Feed CPR's **WebSocket / REST telemetry** into the existing Command Centre (or standalone `MasterRemote` tablet/phone).
- Trigger automated **AMBER / RED** alerts via **WhatsApp / Telegram / PA chime** to gate marshals *before* opening the next VQC compartment, preventing downstream release shockwaves.

### Phase 3: Fail-Open Semi-Automated Barriers
- Replace/retrofit manual swing gates with **fail-open electromagnetic latches or motorized drop-arms** wired to fire-alarm **E-Stop relays** (mandatory life-safety requirement: total power loss must release the gate open, never trap people).

---

## 4. Why the Current Prototype Doesn't Give Full Crowd Counts (Limitations)

Right now, our benchtop prototype **cannot accurately count 20–50+ people in a room or compartment** because of three hardware limits:

1. **24 GHz Presence Radar (`HLK-LD2410C`)**: Only detects presence, motion energy, and single-target distance—it **cannot** separate 3 people from 30 people in an open hall.
2. **Doorway-Only ToF/IR (`VL53L0X` + IR Beam)**: Only counts single-file crossings (<1.2 m range). When 2–3 people walk abreast or pause in the doorway, counts drift.
3. **Monocular Webcam `YOLO11n`**: Suffers severe body-on-body **occlusion** in dense crowds and fails in smoke/darkness.
4. **SG90 Servo & Wi-Fi ESP32**: Hobby servo has no holding torque for real crowds, and Wi-Fi drops packets in 10,000+ phone RF environments.

---

## 5. New Technologies to Add for High Accuracy & Scale

To turn CPR into a production-grade system capable of counting **20–50+ people per room/compartment** and **1,000+ across a venue**, add these 5 upgrades:

| Upgrade | Specific Technology | Why It Solves Accuracy & Efficiency |
| :--- | :--- | :--- |
| **1. Multi-Target 3D Radar** | **60 GHz MIMO FMCW Radar** (e.g., *TI IWR6843ISK* / *IWR6843AOPEVM*) | Generates a **3D point cloud + Doppler velocity**; DBSCAN clustering + Kalman tracking counts **20–40+ stationary & moving people simultaneously** through smoke and darkness with zero privacy risk. |
| **2. Overhead Depth Vision** | **Stereo Depth / 3D ToF Camera** (*Luxonis OAK-D* / *Intel RealSense*) + **Jetson Orin Nano / Hailo-8L NPU** | Ceiling/top-down mounting eliminates body occlusion, giving **97–99% headcount accuracy** and directional flow vectors in dense queues. |
| **3. Barricade Force Sensors** | **Load-Cell / Piezo Pressure Strips** on steel railings | Directly measures **physical Newtonian compressive force** against barricades—moving beyond visual/radar proxies. |
| **4. Industrial Edge Networking** | **PoE Ethernet + LoRaWAN / LTE-M failover** + **MQTT (EMQX) + TimescaleDB** | Eliminates Wi-Fi packet drops in congested festival RF environments and scales from 1 gate to 100+ compartments. |
| **5. Predictive Surge AI** | **Optical-Flow Turbulence + Outflow Forecasting** | Predicts compartment bottlenecks **5–10 minutes ahead** so upstream gates meter *before* a crush wave forms. |
