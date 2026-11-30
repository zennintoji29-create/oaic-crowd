import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

OUTPUT_PPTX = "C:/Users/subha/Downloads/CPR_Master_Presentation_Deck.pptx"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

DARK_BG = RGBColor(11, 15, 23)
EMERALD = RGBColor(16, 185, 129)
AMBER   = RGBColor(245, 158, 11)
RED     = RGBColor(239, 68, 68)
CYAN    = RGBColor(6, 182, 212)
BLUE    = RGBColor(59, 130, 246)
PURPLE  = RGBColor(139, 92, 246)
WHITE   = RGBColor(255, 255, 255)
MUTED   = RGBColor(148, 163, 184)

# Manifest of 25 Rich, Photorealistic AI Concept & Architecture Slides
# Every single path is verified to exist and be a real high-res image
slides_data = [
    # 1. Hero
    {
        "category": "CROWD PRESSURE RADAR (CPR)",
        "title": "Smart Crowd Early Warning & Autonomous Chokepoint Inflow Control",
        "color": EMERALD,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\slide1_hero_prototype.png"
    },
    # 2. Real-World Crisis: Room Full of People / Bottleneck
    {
        "category": "THE HUMANITARIAN CRISIS",
        "title": "Severe Crowd Compression & Surge in Narrow Heritage Corridors",
        "color": RED,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\ai_generated\crowd_crush_dense_chokepoint.jpg"
    },
    # 3. Crowd Crush Dynamics
    {
        "category": "THE BIOPHYSICS OF COMPRESSION",
        "title": "Fluid Dynamics: Velocity Decay vs Compressive Asphyxia (>4,500 N Force)",
        "color": RED,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\crush_dynamics.png"
    },
    # 4. Camera Failing in Smoke vs 24GHz Radar Penetration (Direct User Request)
    {
        "category": "ENVIRONMENTAL IMMUNITY & SENSOR DUALITY",
        "title": "Optical Camera Blinded by Smoke & Darkness vs 24GHz mmWave Radar Penetration",
        "color": AMBER,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\ai_generated\camera_blinded_by_smoke_vs_radar.jpg"
    },
    # 5. LoRa Wireless RF Signaling Across Pillars & Crowds (Direct User Request)
    {
        "category": "OFF-GRID WIRELESS TELEMETRY",
        "title": "Autonomous Sub-GHz 433MHz LoRa Signaling Through Dense Crowds & Stone Walls",
        "color": CYAN,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\ai_generated\lora_wireless_rf_signaling.jpg"
    },
    # 6. Smart Metering Gates in Action (Direct User Request)
    {
        "category": "ACTIVE CROWD INFLOW MITIGATION",
        "title": "Automated Smart Metering Barrier: Throttling Inflow to Prevent Bottleneck Surges",
        "color": EMERALD,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\ai_generated\smart_metering_gate_active.jpg"
    },
    # 7. Smart Crowd Control Stanchions Clean View
    {
        "category": "PHYSICAL BARRIER ACTUATION",
        "title": "Smart Crowd Control Stanchion with Integrated Multi-Color Alert Indicators",
        "color": EMERALD,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\ai_generated\smart_stanchion_barrier.jpg"
    },
    # 8. Temple Deployment Concept 1
    {
        "category": "REAL-WORLD DEPLOYMENT BLUEPRINT",
        "title": "Temple Corridor Deployment: Real-Time Radar Inflow Monitoring",
        "color": BLUE,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\ai_generated\temple_radar_crowd_v1.jpg"
    },
    # 9. Temple Deployment Concept 2
    {
        "category": "CHOKEPOINT SPATIAL CONTAINMENT",
        "title": "Sanctum Ingress Surveillance: Dynamic Pedestrian Flow Regulation",
        "color": BLUE,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\ai_generated\temple_radar_crowd_v2.jpg"
    },
    # 10. Temple Deployment Concept 3
    {
        "category": "PILGRIMAGE CROWD ARCHITECTURE",
        "title": "High-Density Bottleneck Geometry & Preemptive Inflow Throttling",
        "color": BLUE,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\ai_generated\temple_radar_crowd_v3.jpg"
    },
    # 11. Complete System Architecture Diagram
    {
        "category": "SYSTEM ARCHITECTURE TOPOLOGY",
        "title": "6-Tier Distributed Cyber-Physical Early Warning & Actuation Architecture",
        "color": EMERALD,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\system_architecture_diagram.png"
    },
    # 12. Physical Hardware Prototype 3D Render
    {
        "category": "HARDWARE-IN-THE-LOOP (HITL)",
        "title": "Physical Prototype Assembly: ESP32 + 24GHz Radar + ToF + LoRa + OLED",
        "color": EMERALD,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\prototype_render.jpg"
    },
    # 13. ESP32 to LoRa SX1278 Dedicated VSPI Wiring
    {
        "category": "HARDWARE CIRCUIT SCHEMATIC",
        "title": "Pin-to-Pin Circuit Schematic: ESP32 Dedicated VSPI Bus to Ra-02 LoRa SX1278",
        "color": CYAN,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\mega_assets\sch_lora_wiring.png"
    },
    # 14. Shared I2C Sensor Bus Wiring
    {
        "category": "HARDWARE CIRCUIT SCHEMATIC",
        "title": "Sensor Bus Schematic: Shared I2C (SDA 21 / SCL 22) + Radar UART & Analog ADC",
        "color": CYAN,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\mega_assets\sch_sensor_bus.png"
    },
    # 15. ESP32 #2 Receiver Conflict-Free Actuator Wiring
    {
        "category": "HARDWARE CIRCUIT SCHEMATIC",
        "title": "Receiver Actuator Wiring: Conflict-Free Pinout (Yellow LED GPIO 14 Avoiding MOSI)",
        "color": PURPLE,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\mega_assets\sch_receiver_actuators.png"
    },
    # 16. Computer Vision & Sensor Fusion Flowchart
    {
        "category": "AI VISION & DATA FUSION",
        "title": "YOLO11n Head Detection & Multi-Sensor Correlation Algorithm Flowchart",
        "color": BLUE,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\algorithm_flowchart.png"
    },
    # 17. End-to-End Architecture Flowchart
    {
        "category": "DATA TRANSMISSION PIPELINE",
        "title": "End-to-End Pipeline: Edge Sensor Sampling to Cloud Webhooks & Servos",
        "color": BLUE,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\architecture_flowchart.png"
    },
    # 18. Optical vs Fused Radar Technology Benchmark
    {
        "category": "TECHNOLOGY BENCHMARK",
        "title": "Performance Matrix: Optical CCTV vs 24GHz Fused mmWave Radar Across Obstacles",
        "color": AMBER,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\technology_benchmark.png"
    },
    # 19. Crowd Pressure Index (CPI) Formulation
    {
        "category": "MATHEMATICAL FORMULATION",
        "title": "Crowd Pressure Index (CPI): Calibrated Multi-Factor Mathematical Weights",
        "color": RED,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\weights_donut.png"
    },
    # 20. 3.5-Second Failover State Machine Loop
    {
        "category": "FAULT TOLERANCE & HIGH AVAILABILITY",
        "title": "3.5-Second Autonomous State Machine: Instant Camera-to-Hardware Failover",
        "color": AMBER,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\mega_assets\pipe_failover_state_machine.png"
    },
    # 21. Live Hardware-in-the-Loop Event Proof
    {
        "category": "EMPIRICAL VERIFICATION",
        "title": "Hardware Validation: Real-Time Event Acknowledgements & Failover Execution",
        "color": EMERALD,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\pitch_assets\slide6_live_proof.png"
    },
    # 22. Live React 19 Operator Cockpit
    {
        "category": "COMMAND & CONTROL INTERFACE",
        "title": "Operator Console: Sub-50ms Real-Time SSE Gauges & Dynamic Zone Reassignment",
        "color": EMERALD,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\docs\screenshots\dashboard_live.png"
    },
    # 23. Dark-Mode Dynamic Trends Dashboard
    {
        "category": "ANALYTICS & METRICS",
        "title": "Dynamic 10-Minute Crowd Pressure Trends & Inflow Metering Status",
        "color": BLUE,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\docs\screenshots\dashboard_sleek.png"
    },
    # 24. Automated Emergency Dispatch Pipeline
    {
        "category": "INCIDENT ESCALATION",
        "title": "Automated Webhooks: Sub-Second Telegram Bot & WhatsApp Alerts to Police",
        "color": RED,
        "image": r"C:\Users\subha\Downloads\crowd-pressure-radar\mega_assets\pipe_emergency_dispatch.png"
    },
    # 25. Enterprise Operational Infrastructure
    {
        "category": "ENTERPRISE DEPLOYMENT",
        "title": "Enterprise Scale: Edge Rack Servers, Distributed Gate Mesh & Central Security Hub",
        "color": CYAN,
        "image": r"C:\Users\subha\Downloads\sih-10551\aegisrisk_computer_hero.jpg"
    }
]

print(f"Building {len(slides_data)} pure-image presentation slides...")

for idx, item in enumerate(slides_data):
    slide = prs.slides.add_slide(blank_layout)

    # 1. Background fill
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = DARK_BG
    bg.line.color.rgb = DARK_BG

    # 2. Header text banner
    tx_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.25), Inches(12.1), Inches(0.85))
    tf = tx_box.text_frame
    tf.word_wrap = True
    
    p1 = tf.paragraphs[0]
    p1.text = f"{idx+1}. {item['category']}"
    p1.font.size = Pt(11)
    p1.font.bold = True
    p1.font.color.rgb = item['color']

    p2 = tf.add_paragraph()
    p2.text = item['title']
    p2.font.size = Pt(19)
    p2.font.bold = True
    p2.font.color.rgb = WHITE

    # 3. Add Verified Image (Centered and filling slide nicely)
    img_path = item['image']
    if os.path.exists(img_path):
        # We place it with a 1.25 inch top offset, centered horizontally
        slide.shapes.add_picture(img_path, Inches(0.8), Inches(1.2), width=Inches(11.733))
    else:
        print(f"CRITICAL ERROR: Image missing: {img_path}")

prs.save(OUTPUT_PPTX)
print(f"Presentation saved successfully to: {OUTPUT_PPTX}")
