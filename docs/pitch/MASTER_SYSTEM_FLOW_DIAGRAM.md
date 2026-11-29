# Crowd Pressure Radar (CPR) — Master System Flow Diagram
**Odisha AI Hackathon 2026 | Technical Flow & Architectural State Diagram**

This diagram illustrates the full lifecycle of the Crowd Pressure Radar (CPR) platform: from cold-start calibration, primary optical tracking with Dirk Helbing fluid pressure analysis, to sub-second autonomous failover to the 24 GHz millimeter-wave radar edge tier and mechanical fail-open safety interlocks.

```mermaid
flowchart TD
    subgraph PHASE0["Phase 0: System Initialization & Calibration"]
        A["Corridor Setup & Cold Start"] --> B["Camera 4-Point Homography Calibration\n(Pixel u,v to Real-World Floor X,Y meters)"]
        B --> C["Radar FMCW Noise Floor Profiling\n(Calibrate Gates 1-8 Background Energy)"]
        C --> D["Rolling Baseline Initialized\n(Sliding 10-min FIFO Queue Throughput)"]
    end

    subgraph PHASE1["Phase 1: Normal Operations — Primary Vision Tier"]
        D --> E["Overhead Monocular Camera\n(30 FPS RTSP / USB Stream)"]
        E --> F["Edge YOLO11n Vision Engine\n(Person Detection & Bounding Boxes)"]
        F --> G["Optical Velocity & Density Matrix\n(Calculate Mean Speed & Direction Variance)"]
        G --> H{"Composite Risk Score R\nR = 0.40(D) + 0.30(V) + 0.20(Var) + 0.10(C)"}
        H -->|"R < 0.35 (Fruin LoS A-C)"| I["GREEN STATE: Free Flow\nGate Arm at 0° (Flush/Open)\nThroughput Baseline Updates"]
    end

    subgraph PHASE2["Phase 2: Fluid Surge & Congestion Mitigation"]
        H -->|"0.35 <= R < 0.70 (Fruin LoS D-E)"| J["AMBER STATE: Metered Inflow\nGate sweeps to 45° Pulsed Duty-Cycle\n(5s Open / 3s Closed = 50% Throttle)"]
        H -->|"R >= 0.70 or Density >= 3.5 p/m²"| K["RED STATE: Critical Lockout\nGate locks to 90° Barrier Position\nInflow Blocked | Outflow Stays Open"]
    end

    subgraph PHASE3["Phase 3: The Disaster Trigger — Vision / Network Failure"]
        E -.->|"Blinded by Smoke / Dust / Darkness\nor Network Packet Loss"| L["Camera Health Diagnostic Check\n(Laplacian Blur < 60 or Luma < 25)"]
        L --> M{"Heartbeat Timeout?\nDelta t >= 1.50 seconds"}
        M -->|"Yes: First-Bad-Frame Logged"| N["DEGRADED MODE TRIGGERED\nSmoothly hand over authority to Edge ESP32"]
    end

    subgraph PHASE4["Phase 4: Degraded Autonomous Edge Tier (Zero Internet)"]
        N --> O["ESP32 DevKit V4 Edge Controller\n(FreeRTOS Real-Time Tasks on Core 0 & Core 1)"]
        O --> P["24 GHz FMCW Radar (HLK-LD2410C)\n(Profiles Chest Vibration & Dwell on Gates 1-3)"]
        O --> Q["Laser Time-of-Flight (VL53L0X)\n(Measures Front-Queue Distance < 150 mm)"]
        O --> R["Dual IR Break-Beams (Staggered A/B)\n(Tracks Net Throughput: Inflow vs Outflow)"]
        P & Q & R --> S{"Autonomous Congestion Evaluation\n(Freeze Baseline Updates)"}
        S -->|"Dwell > 8s & Throughput < 35% Baseline"| T["Autonomous AMBER Metering (45°)"]
        S -->|"Dwell > 15s & ToF < 150mm"| U["Autonomous RED Lockout (90°)"]
    end

    subgraph PHASE5["Phase 5: Life Safety Interlocks — Fail-Open Guarantee"]
        V["Hardware WDT Timeout / Firmware Crash"] --> W["De-energize Actuator Holding Relay"]
        X["Total Power Blackout"] --> W
        Y["Manual Emergency E-Stop Pressed"] --> W
        W --> Z["FAIL-OPEN STATE: Gate drops to 0°\nGravity / Spring Arm Clears Corridor Completely"]
    end

    I --> E
    J --> E
    K --> E
    T --> O
    U --> O
```
