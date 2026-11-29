import os
import sys
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

OUTPUT_DIR = "C:/Users/subha/Downloads/crowd-pressure-radar/mega_assets"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Colors for Matplotlib
BG_DARK = '#0B0F17'
PANEL_BG = '#161E2E'
BORDER_COLOR = '#334155'
GREEN = '#10B981'
AMBER = '#F59E0B'
RED = '#EF4444'
CYAN = '#06B6D4'
PURPLE = '#8B5CF6'
BLUE = '#3B82F6'
TEXT_LIGHT = '#F8FAFC'
TEXT_MUTED = '#94A3B8'

# Colors for PPTX
RGB_DARK_BG = RGBColor(11, 15, 23)
RGB_EMERALD = RGBColor(16, 185, 129)
RGB_AMBER   = RGBColor(245, 158, 11)
RGB_RED     = RGBColor(239, 68, 68)
RGB_CYAN    = RGBColor(6, 182, 212)
RGB_PURPLE  = RGBColor(139, 92, 246)
RGB_BLUE    = RGBColor(59, 130, 246)
RGB_WHITE   = RGBColor(255, 255, 255)
RGB_GREEN   = RGBColor(16, 185, 129)

def save_fig(fig, filename):
    path = os.path.join(OUTPUT_DIR, filename)
    plt.savefig(path, dpi=220, bbox_inches='tight', facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    return path

# ------------------------------------------------------------------------------
# 1. HARDWARE WIRING & PIN SCHEMATIC DIAGRAMS
# ------------------------------------------------------------------------------

def gen_lora_wiring_schematic():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    # ESP32 Box (Left)
    rect1 = patches.FancyBboxPatch((0.8, 0.8), 2.8, 4.0, boxstyle="round,pad=0.2", facecolor=PANEL_BG, edgecolor=CYAN, lw=2.5)
    ax.add_patch(rect1)
    ax.text(2.2, 4.4, 'ESP32 DEV MODULE\n(Xtensa 240MHz)', color=TEXT_LIGHT, ha='center', fontweight='bold', fontsize=11)

    # Ra-02 LoRa Box (Right)
    rect2 = patches.FancyBboxPatch((6.4, 0.8), 2.8, 4.0, boxstyle="round,pad=0.2", facecolor=PANEL_BG, edgecolor=GREEN, lw=2.5)
    ax.add_patch(rect2)
    ax.text(7.8, 4.4, 'Ra-02 LoRa SX1278\n(433MHz Transceiver)', color=TEXT_LIGHT, ha='center', fontweight='bold', fontsize=11)

    pins = [
        ('3V3 (Power)', 'VCC (3.3V)', RED, 3.8),
        ('GND (Common)', 'GND', '#64748B', 3.4),
        ('GPIO 18', 'SCK (VSPI Clock)', CYAN, 3.0),
        ('GPIO 19', 'MISO (Data In)', BLUE, 2.6),
        ('GPIO 23', 'MOSI (Data Out)', PURPLE, 2.2),
        ('GPIO 13', 'NSS / CS (Chip Select)', AMBER, 1.8),
        ('GPIO 27', 'RST (Reset)', '#EC4899', 1.4),
        ('GPIO 26', 'DIO0 (RX/TX IRQ)', GREEN, 1.0)
    ]

    for p_esp, p_lora, col, y in pins:
        ax.text(3.4, y, p_esp, color=col, ha='right', va='center', fontsize=9, fontweight='bold')
        ax.plot([3.5, 6.5], [y, y], color=col, lw=2.5)
        ax.plot([6.5], [y], 'o', color=col, markersize=6)
        ax.plot([3.5], [y], 'o', color=col, markersize=6)
        ax.text(6.6, y, p_lora, color=col, ha='left', va='center', fontsize=9, fontweight='bold')

    plt.title('HARDWARE SCHEMATIC: ESP32 to Ra-02 LoRa SX1278 (Dedicated VSPI Bus)', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'sch_lora_wiring.png')

def gen_sensor_bus_schematic():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    # Central ESP32
    rect = patches.FancyBboxPatch((3.6, 1.0), 2.8, 3.8, boxstyle="round,pad=0.2", facecolor=PANEL_BG, edgecolor=CYAN, lw=2.5)
    ax.add_patch(rect)
    ax.text(5.0, 4.4, 'ESP32 #1 TRANSMITTER\n(Master Sensor Hub)', color=TEXT_LIGHT, ha='center', fontweight='bold', fontsize=11)

    # Sensors around
    sensors = [
        ('VL53L0X Laser ToF\n(I2C: 0x29)', 0.5, 3.6, 2.2, 1.2, GREEN, 'SDA: GPIO 21\nSCL: GPIO 22\n(3.3V)'),
        ('SSD1306 OLED 0.96"\n(I2C: 0x3C)', 0.5, 1.2, 2.2, 1.2, BLUE, 'SDA: GPIO 21\nSCL: GPIO 22\n(Shared Bus)'),
        ('HLK-LD2410C 24GHz Radar\n(mmWave Sensor)', 7.3, 3.6, 2.2, 1.2, RED, 'OUT: GPIO 32\nTX: GPIO 16 (RX2)\nRX: GPIO 17 (TX2) [5V]'),
        ('LDR Light Sensor\n(Ambient Lux ADC)', 7.3, 1.2, 2.2, 1.2, AMBER, 'AO: GPIO 34\n(ADC1 Input Only)\nVCC: 3.3V')
    ]

    for title, x, y, w, h, col, pin_txt in sensors:
        s_box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=col, lw=2)
        ax.add_patch(s_box)
        ax.text(x + w/2, y + h - 0.35, title, color=TEXT_LIGHT, ha='center', va='center', fontsize=9, fontweight='bold')
        ax.text(x + w/2, y + 0.35, pin_txt, color=col, ha='center', va='center', fontsize=8)

        # Connection wires to ESP32
        if x < 3.0:
            ax.plot([x + w, 3.6], [y + h/2, y + h/2], color=col, lw=2.5)
            ax.plot([x + w], [y + h/2], 'o', color=col, markersize=5)
            ax.plot([3.6], [y + h/2], 'o', color=col, markersize=5)
        else:
            ax.plot([6.4, x], [y + h/2, y + h/2], color=col, lw=2.5)
            ax.plot([6.4], [y + h/2], 'o', color=col, markersize=5)
            ax.plot([x], [y + h/2], 'o', color=col, markersize=5)

    plt.title('SENSOR WIRING SCHEMATIC: Shared I2C Bus & Dedicated Radar GPIOs', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'sch_sensor_bus.png')

def gen_receiver_actuator_schematic():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    # ESP32 #2 Box (Center Left)
    rect = patches.FancyBboxPatch((1.0, 1.0), 3.0, 3.8, boxstyle="round,pad=0.2", facecolor=PANEL_BG, edgecolor=PURPLE, lw=2.5)
    ax.add_patch(rect)
    ax.text(2.5, 4.4, 'ESP32 #2 RECEIVER\n(Autonomous Actuator)', color=TEXT_LIGHT, ha='center', fontweight='bold', fontsize=11)

    actuators = [
        ('Active Alarm Buzzer', 6.5, 4.0, RED, 'GPIO 22 -> 250ms Pulsed Tone on RED'),
        ('RED Indicator LED', 6.5, 3.2, RED, 'GPIO 21 -> 220Ω Resistor -> Ground'),
        ('YELLOW Warning LED', 6.5, 2.4, AMBER, 'GPIO 14 -> 220Ω Resistor (AVOIDS GPIO 23 MOSI!)'),
        ('GREEN Normal LED', 6.5, 1.6, GREEN, 'GPIO 25 -> 220Ω Resistor -> Ground'),
        ('SG90 Inflow Servo', 6.5, 0.8, CYAN, 'GPIO 13 (PWM) -> 90° Open / 45° Meter / 0° Halt')
    ]

    for title, x, y, col, desc in actuators:
        a_box = patches.FancyBboxPatch((x, y-0.25), 3.0, 0.55, boxstyle="round,pad=0.1", facecolor=PANEL_BG, edgecolor=col, lw=1.8)
        ax.add_patch(a_box)
        ax.text(x + 0.15, y, title, color=col, va='center', fontweight='bold', fontsize=9)
        ax.plot([4.0, x], [y, y], color=col, lw=2.2)
        ax.plot([4.0], [y], 'o', color=col, markersize=5)
        ax.plot([x], [y], 'o', color=col, markersize=5)
        ax.text(x + 1.6, y, desc.split('->')[0], color=TEXT_MUTED, va='center', fontsize=7.5)

    plt.title('RECEIVER ACTUATOR SCHEMATIC: Conflict-Free Pinout & Fail-Open Servo Control', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'sch_receiver_actuators.png')

# ------------------------------------------------------------------------------
# 2. SIGNAL TRANSFORMATION & DATA PROCESSING PIPELINES
# ------------------------------------------------------------------------------

def gen_camera_to_density_pipeline():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    stages = [
        ("Step 1: Raw 1080p RTSP Feed", "30 FPS Optical Video Stream\n(Uncompressed local RAM buffer)", 0.6, 2.4, BLUE),
        ("Step 2: YOLO11n CNN Inference", "C3k2 & SPPF Backbone\nOutputs Head Bounding Boxes", 3.0, 2.4, CYAN),
        ("Step 3: ByteTrack Association", "8-Dim Kalman Motion State\nIoU 2-Stage Hungarian Matching", 5.4, 2.4, AMBER),
        ("Step 4: Homography Transform", "3x3 Planar Matrix H\nProjects Pixels -> Ground Meters", 7.8, 2.4, GREEN)
    ]

    for title, desc, x, y, col in stages:
        box = patches.FancyBboxPatch((x, y-0.8), 1.9, 1.8, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=col, lw=2.2)
        ax.add_patch(box)
        ax.text(x + 0.95, y + 0.6, title, color=col, ha='center', va='center', fontsize=8.5, fontweight='bold')
        ax.text(x + 0.95, y - 0.1, desc, color=TEXT_MUTED, ha='center', va='center', fontsize=8)

        if x < 7.0:
            ax.annotate('', xy=(x + 2.05, y), xytext=(x + 1.85, y), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=3))

    # Bottom output block
    out_box = patches.FancyBboxPatch((2.0, 0.4), 6.0, 0.8, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=GREEN, lw=2)
    ax.add_patch(out_box)
    ax.text(5.0, 0.8, 'FINAL TELEMETRY: Persons/m² Density (ρ) + Velocity Stagnation Vector (V_decay)', color=GREEN, ha='center', va='center', fontsize=10, fontweight='bold')

    plt.title('TRANSFORMATION PIPELINE: Raw Camera Stream to Ground Density Matrix', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'pipe_camera_to_density.png')

def gen_radar_signal_processing():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    stages = [
        ("1. FMCW Linear Chirp", "24.00 to 24.25 GHz Sawtooth Sweep\nTransmitted through air & smoke", 0.5, 3.2, RED),
        ("2. Mixer & Beat Frequency", "Multiplies Transmit & Reflected Signal\nYields Low-Frequency Beat Δf", 3.7, 3.2, AMBER),
        ("3. Range-FFT Binning", "Separates target into 16 Range Gates\n(0.75m distance slices up to 6m)", 6.9, 3.2, CYAN),
        ("4. Micro-Doppler FFT", "Detects Phase Velocity Shifts\nExtracts Chest Expansion (Breathing)", 2.1, 1.0, PURPLE),
        ("5. Binary Presence & Energy", "Presence Bit (GPIO 32) + Energy Score\nImmune to total darkness and dust", 5.3, 1.0, GREEN)
    ]

    for title, desc, x, y, col in stages:
        box = patches.FancyBboxPatch((x, y-0.7), 2.6, 1.5, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=col, lw=2.2)
        ax.add_patch(box)
        ax.text(x + 1.3, y + 0.45, title, color=col, ha='center', va='center', fontsize=9, fontweight='bold')
        ax.text(x + 1.3, y - 0.15, desc, color=TEXT_MUTED, ha='center', va='center', fontsize=8)

    # Connecting arrows
    ax.annotate('', xy=(3.6, 3.2), xytext=(3.15, 3.2), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(6.8, 3.2), xytext=(6.35, 3.2), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(3.4, 1.8), xytext=(7.5, 2.4), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(5.2, 1.0), xytext=(4.75, 1.0), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))

    plt.title('RADAR SIGNAL PROCESSING: 24GHz FMCW Chirp to Micro-Motion Detection', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'pipe_radar_signal.png')

def gen_tof_photon_pipeline():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    stages = [
        ("1. 940nm VCSEL Emitter", "Emits invisible pulsed infrared photons\nLaser cone angle: 25°", 0.5, 2.8, RED),
        ("2. Target Reflection", "Photons bounce off human body/clothes\nReflectance-independent time flight", 3.7, 2.8, AMBER),
        ("3. SPAD Photon Array", "Single Photon Avalanche Diodes\nDetects single returning photons", 6.9, 2.8, CYAN),
        ("4. Time-to-Digital Converter", "Measures time flight: t = 2d / c\nConverts picoseconds to distance (mm)", 3.7, 0.8, GREEN)
    ]

    for title, desc, x, y, col in stages:
        box = patches.FancyBboxPatch((x, y-0.7), 2.6, 1.5, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=col, lw=2.2)
        ax.add_patch(box)
        ax.text(x + 1.3, y + 0.45, title, color=col, ha='center', va='center', fontsize=9, fontweight='bold')
        ax.text(x + 1.3, y - 0.15, desc, color=TEXT_MUTED, ha='center', va='center', fontsize=8)

    ax.annotate('', xy=(3.6, 2.8), xytext=(3.15, 2.8), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(6.8, 2.8), xytext=(6.35, 2.8), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(5.0, 1.65), xytext=(7.5, 2.0), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))

    plt.title('LASER TIME-OF-FLIGHT PIPELINE: Photonic Speed-of-Light Ranging (VL53L0X)', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'pipe_tof_photon.png')

def gen_lora_packet_pipeline():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    stages = [
        ("Step 1: Telemetry String", "'CPR,21,310,274,1,GREEN'\n(Seq, LDR, ToF mm, Radar, Alert)", 0.5, 3.2, BLUE),
        ("Step 2: SX1278 FIFO Buffer", "Loaded via SPI bus at 10 MHz\nCRC error-check byte appended", 3.7, 3.2, CYAN),
        ("Step 3: Chirp Spread Spectrum", "Modulated into 125kHz Linear Chirps\nSpreading Factor 7 (or SF12 in clutter)", 6.9, 3.2, PURPLE),
        ("Step 4: 433MHz RF Wavefront", "Diffracts around obstacles\nPenetrates crowd & thick stone walls", 6.9, 1.0, AMBER),
        ("Step 5: Receiver Actuation", "De-chirped at -137 dBm sensitivity\nTriggers Green/Amber/Red Outputs", 2.1, 1.0, GREEN)
    ]

    for title, desc, x, y, col in stages:
        box = patches.FancyBboxPatch((x, y-0.7), 2.6, 1.5, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=col, lw=2.2)
        ax.add_patch(box)
        ax.text(x + 1.3, y + 0.45, title, color=col, ha='center', va='center', fontsize=9, fontweight='bold')
        ax.text(x + 1.3, y - 0.15, desc, color=TEXT_MUTED, ha='center', va='center', fontsize=8)

    ax.annotate('', xy=(3.6, 3.2), xytext=(3.15, 3.2), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(6.8, 3.2), xytext=(6.35, 3.2), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(8.2, 1.8), xytext=(8.2, 2.4), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(4.8, 1.0), xytext=(6.8, 1.0), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))

    plt.title('LORA CSS PIPELINE: Serial String to Autonomous Radio Modulation & Trigger', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'pipe_lora_modulation.png')

def gen_bytetrack_matching_pipeline():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    # Tree flow
    ax.text(5.0, 5.1, 'NEW YOLO DETECTIONS IN FRAME t', color=TEXT_LIGHT, ha='center', fontweight='bold', fontsize=11)

    # Split into 2
    b1 = patches.FancyBboxPatch((1.0, 3.2), 3.5, 1.3, boxstyle="round,pad=0.1", facecolor=PANEL_BG, edgecolor=GREEN, lw=2)
    ax.add_patch(b1)
    ax.text(2.75, 4.0, 'HIGH SCORE: Conf >= 0.6', color=GREEN, ha='center', fontweight='bold', fontsize=9.5)
    ax.text(2.75, 3.5, '1st Pass Hungarian IoU Match\nwith Kalman Predicted Tracks', color=TEXT_MUTED, ha='center', fontsize=8)

    b2 = patches.FancyBboxPatch((5.5, 3.2), 3.5, 1.3, boxstyle="round,pad=0.1", facecolor=PANEL_BG, edgecolor=AMBER, lw=2)
    ax.add_patch(b2)
    ax.text(7.25, 4.0, 'LOW SCORE: 0.1 <= Conf < 0.6', color=AMBER, ha='center', fontweight='bold', fontsize=9.5)
    ax.text(7.25, 3.5, '2nd Pass Rescue Match\n(Occluded / Turning People)', color=TEXT_MUTED, ha='center', fontsize=8)

    # Bottom results
    res_b = patches.FancyBboxPatch((2.5, 0.8), 5.0, 1.4, boxstyle="round,pad=0.1", facecolor=PANEL_BG, edgecolor=CYAN, lw=2.2)
    ax.add_patch(res_b)
    ax.text(5.0, 1.8, 'BYTETRACK RESULT: ZERO ID SWITCHES', color=CYAN, ha='center', fontweight='bold', fontsize=10)
    ax.text(5.0, 1.2, 'Tracks survive heavy crowd overlap, umbrellas & cross-walking\nKalman filter predicts velocity vector v_x, v_y', color=TEXT_MUTED, ha='center', fontsize=8.5)

    ax.plot([5.0, 2.75], [4.9, 4.5], color=TEXT_LIGHT, lw=2)
    ax.plot([5.0, 7.25], [4.9, 4.5], color=TEXT_LIGHT, lw=2)
    ax.plot([2.75, 4.0], [3.2, 2.2], color=GREEN, lw=2)
    ax.plot([7.25, 6.0], [3.2, 2.2], color=AMBER, lw=2)

    plt.title('BYTETRACK 2-STAGE MATCHING: Why Low-Confidence Detections Are Rescued', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'pipe_bytetrack_matching.png')

# ------------------------------------------------------------------------------
# 3. ARCHITECTURAL BLUEPRINTS & DEPLOYMENT SCENARIOS
# ------------------------------------------------------------------------------

def gen_temple_gate_blueprint():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    # Draw Corridor Walls
    ax.plot([1.0, 9.0], [4.4, 4.4], color='#64748B', lw=4)
    ax.plot([1.0, 9.0], [1.2, 1.2], color='#64748B', lw=4)
    ax.text(5.0, 4.7, 'TEMPLE ENTRY CORRIDOR (Width: 3.5 meters)', color='#64748B', ha='center', fontweight='bold', fontsize=10)

    # Inflow Arrow
    ax.annotate('', xy=(2.5, 2.8), xytext=(1.2, 2.8), arrowprops=dict(arrowstyle="->", color=CYAN, lw=3))
    ax.text(1.2, 3.2, 'Devotee Inflow', color=CYAN, fontsize=8.5, fontweight='bold')

    # Entrance Arch: Camera & ESP32 #1 Transmitter
    c_box = patches.FancyBboxPatch((2.6, 2.0), 1.8, 1.6, boxstyle="round,pad=0.1", facecolor=PANEL_BG, edgecolor=GREEN, lw=2)
    ax.add_patch(c_box)
    ax.text(3.5, 3.1, 'ZONE SENSOR ARCH', color=GREEN, ha='center', fontweight='bold', fontsize=8.5)
    ax.text(3.5, 2.7, '• 1080p AI Camera (4.5m)\n• ESP32 Transmitter\n• 24GHz mmWave Radar\n• Laser ToF Queue Sensor', color=TEXT_MUTED, ha='center', fontsize=7.5)

    # LoRa Link
    ax.annotate('', xy=(7.2, 2.8), xytext=(4.5, 2.8), arrowprops=dict(arrowstyle="->", color=PURPLE, lw=2.5, linestyle='--'))
    ax.text(5.85, 3.1, '433MHz LoRa Link (200m)\nNo Wires / No Cell Network', color=PURPLE, ha='center', fontsize=8, fontweight='bold')

    # Sanctum Chokepoint: ESP32 #2 Receiver & Metering Gate
    g_box = patches.FancyBboxPatch((7.3, 1.8), 2.0, 2.0, boxstyle="round,pad=0.1", facecolor=PANEL_BG, edgecolor=RED, lw=2)
    ax.add_patch(g_box)
    ax.text(8.3, 3.3, 'SANCTUM CHOKEPOINT', color=RED, ha='center', fontweight='bold', fontsize=8.5)
    ax.text(8.3, 2.6, '• ESP32 #2 Receiver\n• SG90 Metering Gate\n• Red/Amber/Green LEDs\n• Pulsed Piezo Buzzer\n• Fail-Open Spring', color=TEXT_MUTED, ha='center', fontsize=7.5)

    # Barrier line
    ax.plot([7.3, 7.3], [1.2, 3.8], color=AMBER, lw=4, linestyle=':')

    plt.title('TEMPLE DEPLOYMENT BLUEPRINT: Zero-Wire Sub-GHz Control Across Ancient Corridors', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'bp_temple_gate.png')

def gen_railway_overbridge_blueprint():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    # Foot Overbridge Bridge Deck
    ax.fill_between([1.0, 9.0], 3.2, 4.4, color='#1E293B')
    ax.text(5.0, 3.8, 'RAILWAY FOOT OVERBRIDGE (FOB) SPAN', color=TEXT_LIGHT, ha='center', fontweight='bold', fontsize=10)

    # Stairway 1 (Platform 1)
    ax.plot([2.0, 1.0], [3.2, 1.0], color='#64748B', lw=4)
    ax.plot([3.0, 2.0], [3.2, 1.0], color='#64748B', lw=4)
    ax.text(1.2, 0.7, 'Platform 1 Staircase\n(High Inflow Surge)', color=AMBER, ha='center', fontsize=8.5)

    # Stairway 2 (Platform 2)
    ax.plot([7.0, 8.0], [3.2, 1.0], color='#64748B', lw=4)
    ax.plot([8.0, 9.0], [3.2, 1.0], color='#64748B', lw=4)
    ax.text(8.8, 0.7, 'Platform 2 Staircase\n(Exit Flow)', color=GREEN, ha='center', fontsize=8.5)

    # Sensors mounted at staircase head
    s1 = patches.FancyBboxPatch((2.2, 3.4), 1.6, 0.8, boxstyle="round,pad=0.08", facecolor=PANEL_BG, edgecolor=RED, lw=2)
    ax.add_patch(s1)
    ax.text(3.0, 3.8, 'CPR Gate A\nStair Metering', color=RED, ha='center', va='center', fontsize=7.5, fontweight='bold')

    s2 = patches.FancyBboxPatch((6.2, 3.4), 1.6, 0.8, boxstyle="round,pad=0.08", facecolor=PANEL_BG, edgecolor=GREEN, lw=2)
    ax.add_patch(s2)
    ax.text(7.0, 3.8, 'CPR Gate B\nInflow Clear', color=GREEN, ha='center', va='center', fontsize=7.5, fontweight='bold')

    # Crowd vector arrows
    ax.annotate('', xy=(4.5, 3.8), xytext=(3.2, 3.8), arrowprops=dict(arrowstyle="->", color=RED, lw=3))
    ax.annotate('', xy=(6.0, 3.8), xytext=(4.8, 3.8), arrowprops=dict(arrowstyle="->", color=GREEN, lw=3))

    plt.title('TRANSIT BLUEPRINT: Railway Foot Overbridge Chokepoint & Staircase Inflow Metering', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'bp_railway_overbridge.png')

def gen_failover_state_machine_pipeline():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    # State 1: Primary AI Camera
    s1 = patches.FancyBboxPatch((0.8, 2.0), 2.5, 2.2, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=GREEN, lw=2.5)
    ax.add_patch(s1)
    ax.text(2.05, 3.7, 'STATE 1: AI CAMERA MODE\n(Primary Authoritative)', color=GREEN, ha='center', fontweight='bold', fontsize=9)
    ax.text(2.05, 2.8, '• YOLO11n @ 45 FPS\n• ByteTrack Active\n• Optical Density Matrix\n• ESP32 as Passive Telemetry', color=TEXT_MUTED, ha='center', fontsize=8)

    # State 2: Hardware Fallback
    s2 = patches.FancyBboxPatch((6.7, 2.0), 2.5, 2.2, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=AMBER, lw=2.5)
    ax.add_patch(s2)
    ax.text(7.95, 3.7, 'STATE 2: HARDWARE FALLBACK\n(Autonomous Secondary)', color=AMBER, ha='center', fontweight='bold', fontsize=9)
    ax.text(7.95, 2.8, '• HLK 24GHz Radar Active\n• VL53L0X Laser ToF Active\n• Proximity Jitter (3-7 ppl)\n• Zero Camera Dependency', color=TEXT_MUTED, ha='center', fontsize=8)

    # Center Watchdog Trigger Box
    w_box = patches.FancyBboxPatch((3.7, 2.2), 2.6, 1.8, boxstyle="round,pad=0.1", facecolor='#1E293B', edgecolor=RED, lw=2)
    ax.add_patch(w_box)
    ax.text(5.0, 3.4, '3.5s WATCHDOG TIMER', color=RED, ha='center', fontweight='bold', fontsize=9)
    ax.text(5.0, 2.7, 'If Camera FPS == 0\nOR Frames lost > 3.5s\n==> AUTO FAILOVER', color=TEXT_LIGHT, ha='center', fontsize=8)

    # Transitions
    ax.annotate('', xy=(3.6, 3.1), xytext=(3.3, 3.1), arrowprops=dict(arrowstyle="->", color=RED, lw=2.5))
    ax.annotate('', xy=(6.6, 3.1), xytext=(6.3, 3.1), arrowprops=dict(arrowstyle="->", color=RED, lw=2.5))

    # Auto-recovery arrow below
    ax.annotate('', xy=(2.05, 1.9), xytext=(7.95, 1.9), arrowprops=dict(arrowstyle="->", color=GREEN, lw=2.5, linestyle='--'))
    ax.text(5.0, 1.4, 'AUTO RECOVERY: When camera feed restores healthy 30 FPS, return to State 1', color=GREEN, ha='center', fontsize=8.5, fontweight='bold')

    plt.title('FAILOVER STATE MACHINE: 3.5-Second Autonomous Transition Loop', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'pipe_failover_state_machine.png')

def gen_cybersecurity_handshake_pipeline():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    stages = [
        ("1. Device Attestation", "ESP32 presents pre-shared key\nx-device-key: cpr-secret-2026\nValidated against whitelist", 0.5, 3.0, CYAN),
        ("2. TLS 1.3 Encryption", "WiFiClientSecure session\nEncrypted JSON REST payload\nPrevents MITM tampering", 3.7, 3.0, BLUE),
        ("3. Anti-Replay Counter", "Monotonic sequence int (seq)\nReceiver drops old/dup packets\nThwarts SDR replay attacks", 6.9, 3.0, PURPLE),
        ("4. Ephemeral In-Memory", "YOLO analyzes video in RAM\nZero biometric/facial storage\nStrict GDPR/DPDP compliance", 2.1, 0.9, GREEN),
        ("5. Fail-Open Interlock", "Hardware spring/counterweight\nGate returns to 90° on power cut\nZero crowd entrapment risk", 5.3, 0.9, AMBER)
    ]

    for title, desc, x, y, col in stages:
        box = patches.FancyBboxPatch((x, y-0.65), 2.6, 1.45, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=col, lw=2.2)
        ax.add_patch(box)
        ax.text(x + 1.3, y + 0.45, title, color=col, ha='center', va='center', fontsize=9, fontweight='bold')
        ax.text(x + 1.3, y - 0.15, desc, color=TEXT_MUTED, ha='center', va='center', fontsize=8)

    ax.annotate('', xy=(3.6, 3.0), xytext=(3.15, 3.0), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(6.8, 3.0), xytext=(6.35, 3.0), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(3.4, 1.7), xytext=(7.5, 2.2), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(5.2, 0.9), xytext=(4.75, 0.9), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))

    plt.title('CYBERSECURITY ARCHITECTURE: Zero Trust Edge & Hardware Interlocks', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'pipe_cybersecurity.png')

def gen_mechanical_servo_barrier_action():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    # Draw Wall Post
    post = patches.Rectangle((2.0, 0.8), 1.0, 3.8, facecolor='#1E293B', edgecolor='#475569', lw=2)
    ax.add_patch(post)
    ax.text(2.5, 4.8, 'Corridor Wall / Stanchion', color=TEXT_MUTED, ha='center', fontsize=9)

    # Servo Motor Mount
    servo = patches.Rectangle((2.7, 2.5), 0.6, 0.8, facecolor=CYAN, edgecolor='white', lw=1.5)
    ax.add_patch(servo)
    ax.text(3.0, 3.5, 'SG90 Servo\n(PWM Controlled)', color=CYAN, ha='center', fontsize=8, fontweight='bold')

    # Gate Arms at different angles
    # 90 degrees (Up / Full Open)
    ax.plot([3.0, 3.0], [2.9, 5.1], color=GREEN, lw=5)
    ax.text(3.1, 5.2, 'State 1: 90° (GREEN)\nFull Laminar Open', color=GREEN, ha='left', va='center', fontweight='bold', fontsize=9)

    # 45 degrees (Metering)
    ax.plot([3.0, 4.6], [2.9, 4.5], color=AMBER, lw=5)
    ax.text(4.7, 4.6, 'State 2: 45° (AMBER)\nInflow Metering Baffle', color=AMBER, ha='left', va='center', fontweight='bold', fontsize=9)

    # 0 degrees (Closed / Halt)
    ax.plot([3.0, 5.2], [2.9, 2.9], color=RED, lw=5)
    ax.text(5.3, 2.9, 'State 3: 0° (RED)\nInflow Halted + Alarm Pulse', color=RED, ha='left', va='center', fontweight='bold', fontsize=9)

    # Fail-Open Spring Mechanism
    ax.annotate('', xy=(3.0, 4.8), xytext=(1.8, 3.5), arrowprops=dict(arrowstyle="->", color=GREEN, lw=3, connectionstyle="arc3,rad=.2"))
    ax.text(1.2, 3.0, 'FAIL-OPEN SPRING:\nForces barrier to 90°\nif electrical power cuts', color=GREEN, ha='center', fontsize=8.5, fontweight='bold')

    plt.title('MECHANICAL BARRIER ACTUATION: Dynamic Metering & Fail-Open Safety', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'mech_barrier_action.png')

def gen_emergency_dispatch_pipeline():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    stages = [
        ("1. Threshold Breach", "CPI >= 75 (Red State)\nDensity > 4.5 p/m²\nStagnation detected", 0.5, 2.8, RED),
        ("2. Rate-Limiting Engine", "60-second de-bouncing\nPrevents operator notification spam\nGenerates live gate snapshot", 3.7, 2.8, AMBER),
        ("3. Dispatch Formatter", "Assembles Rich Markdown:\n• Zone: Gate A\n• Count: 7 | Density: 1.75\n• Action: Divert to Exit C", 6.9, 2.8, CYAN),
        ("4. Telegram Webhook", "Telegram Bot API (@subhcpr_bot)\nDelivered to security command in < 1s", 2.1, 0.8, BLUE),
        ("5. WhatsApp Gateway", "CallMeBot API & Meta Cloud API\nPushes direct to officer smartphones", 5.3, 0.8, GREEN)
    ]

    for title, desc, x, y, col in stages:
        box = patches.FancyBboxPatch((x, y-0.65), 2.6, 1.45, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=col, lw=2.2)
        ax.add_patch(box)
        ax.text(x + 1.3, y + 0.45, title, color=col, ha='center', va='center', fontsize=9, fontweight='bold')
        ax.text(x + 1.3, y - 0.15, desc, color=TEXT_MUTED, ha='center', va='center', fontsize=8)

    ax.annotate('', xy=(3.6, 2.8), xytext=(3.15, 2.8), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(6.8, 2.8), xytext=(6.35, 2.8), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(3.4, 1.55), xytext=(7.5, 2.0), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(5.2, 0.8), xytext=(4.75, 0.8), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))

    plt.title('INCIDENT DISPATCH PIPELINE: Automatic Emergency Webhook Escalation', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'pipe_emergency_dispatch.png')

def gen_sensor_fusion_matrix():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    # Table layout
    headers = ['Scenario / Environmental Condition', 'Camera AI', '24GHz Radar', 'Laser ToF', 'System Decision']
    col_x = [0.5, 4.0, 5.5, 7.0, 8.5]
    row_y = [4.4, 3.6, 2.8, 2.0, 1.2, 0.4]

    for idx, h in enumerate(headers):
        ax.text(col_x[idx], 4.8, h, color=CYAN, fontweight='bold', fontsize=9)

    ax.plot([0.5, 9.5], [4.6, 4.6], color='#334155', lw=2)

    rows = [
        ("Normal Daylight & Walking", "OK (Clear)", "OK (Clear)", "OK (>1m)", "GREEN (Full Open)", GREEN),
        ("Dense Crowd Buildup at Gate", "Dense (p/m² > 4)", "High Energy", "Close (<350mm)", "AMBER (Inflow Meter 45°)", AMBER),
        ("Heavy Smoke / Incense / Darkness", "BLINDED (0 FPS)", "OK (Detects)", "OK (Detects)", "HARDWARE FALLBACK OK", AMBER),
        ("Sudden Chokepoint Crush", "Stagnation V->0", "High Clutter", "Lethal (<200mm)", "CRITICAL RED (Halt & Alarm)", RED),
        ("Camera Severed / Cable Cut", "OFFLINE (Timeout)", "OK (Autofailover)", "OK (Active)", "AUTO-FAILOVER TO ESP32", AMBER)
    ]

    for r_idx, (scen, cam, rad, tof_s, dec, col) in enumerate(rows):
        y = row_y[r_idx + 1]
        ax.text(col_x[0], y, scen, color=TEXT_LIGHT, fontsize=8.5, fontweight='bold')
        ax.text(col_x[1], y, cam, color=TEXT_MUTED, fontsize=8)
        ax.text(col_x[2], y, rad, color=TEXT_MUTED, fontsize=8)
        ax.text(col_x[3], y, tof_s, color=TEXT_MUTED, fontsize=8)
        ax.text(col_x[4], y, dec, color=col, fontweight='bold', fontsize=8.5)
        ax.plot([0.5, 9.5], [y - 0.25, y - 0.25], color='#1E293B', lw=1)

    plt.title('SENSOR FUSION MATRIX: Multi-Sensor Truth Table Under Real-World Failures', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'mat_sensor_fusion.png')

def gen_calibration_walkthrough():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    stages = [
        ("1. Camera ROI Selection", "Select 4 ground boundary corners\nP1(u1,v1), P2(u2,v2), P3(u3,v3), P4(u4,v4)\nDefines corridor polygon", 0.5, 2.8, CYAN),
        ("2. Physical Ground Tape", "Measure real ground distance:\nWidth = 3.5m | Length = 8.0m\nSets true metric coordinates", 3.7, 2.8, AMBER),
        ("3. OpenCV getPerspectiveTransform", "Computes 3x3 homography matrix H\nSolves linear system of 8 equations\nResidual error < 1.5%", 6.9, 2.8, GREEN),
        ("4. Real-Time Warp Perspective", "Every detected head bbox centroid (u,v)\nis multiplied by H in < 0.2ms\nYields exact (X, Y) ground meters", 3.7, 0.8, PURPLE)
    ]

    for title, desc, x, y, col in stages:
        box = patches.FancyBboxPatch((x, y-0.65), 2.6, 1.45, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=col, lw=2.2)
        ax.add_patch(box)
        ax.text(x + 1.3, y + 0.45, title, color=col, ha='center', va='center', fontsize=9, fontweight='bold')
        ax.text(x + 1.3, y - 0.15, desc, color=TEXT_MUTED, ha='center', va='center', fontsize=8)

    ax.annotate('', xy=(3.6, 2.8), xytext=(3.15, 2.8), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(6.8, 2.8), xytext=(6.35, 2.8), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(5.0, 1.55), xytext=(7.5, 2.0), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))

    plt.title('FIELD CALIBRATION PIPELINE: 4-Point Ground Truth Homography Matrix Mapping', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'pipe_calibration_walkthrough.png')

def gen_kalman_filter_pipeline():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    stages = [
        ("1. Prior State Estimation", "Predicts next position from velocity:\nx_pred = F * x_prev\nPropagates uncertainty covariance P", 0.5, 2.8, BLUE),
        ("2. Measurement Update (YOLO)", "Computes Innovation residual:\ny = z - H * x_pred\nCompares camera bbox with prediction", 3.7, 2.8, CYAN),
        ("3. Kalman Gain Computation", "Optimal gain weighting:\nK = P*H^T * (H*P*H^T + R)^-1\nBalances detector noise vs motion", 6.9, 2.8, AMBER),
        ("4. Posterior State Correction", "Corrects track trajectory:\nx_curr = x_pred + K * y\nExtracts clean velocity vector v_x, v_y", 3.7, 0.8, GREEN)
    ]

    for title, desc, x, y, col in stages:
        box = patches.FancyBboxPatch((x, y-0.65), 2.6, 1.45, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=col, lw=2.2)
        ax.add_patch(box)
        ax.text(x + 1.3, y + 0.45, title, color=col, ha='center', va='center', fontsize=9, fontweight='bold')
        ax.text(x + 1.3, y - 0.15, desc, color=TEXT_MUTED, ha='center', va='center', fontsize=8)

    ax.annotate('', xy=(3.6, 2.8), xytext=(3.15, 2.8), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(6.8, 2.8), xytext=(6.35, 2.8), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))
    ax.annotate('', xy=(5.0, 1.55), xytext=(7.5, 2.0), arrowprops=dict(arrowstyle="->", color=TEXT_LIGHT, lw=2.5))

    plt.title('KALMAN FILTER PIPELINE: 8-Dimensional Motion State Space & Velocity Vectors', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'pipe_kalman_filter.png')

def gen_campus_mesh_topology():
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    # Central Command
    hub = patches.FancyBboxPatch((3.8, 2.0), 2.4, 1.6, boxstyle="round,pad=0.15", facecolor=PANEL_BG, edgecolor=GREEN, lw=2.5)
    ax.add_patch(hub)
    ax.text(5.0, 3.1, 'CENTRAL INCIDENT HUB', color=GREEN, ha='center', fontweight='bold', fontsize=9.5)
    ax.text(5.0, 2.4, '• Node.js Core Orchestrator\n• Live Operator Dashboard\n• Telegram/WhatsApp Engine\n• LoRa Master Receiver', color=TEXT_MUTED, ha='center', fontsize=7.5)

    nodes = [
        ('GATE A (Main Entry)', 0.6, 3.6, RED, 'Camera + Radar + LoRa'),
        ('GATE B (North Corridor)', 0.6, 0.6, AMBER, 'Radar + ToF + LoRa'),
        ('GATE C (Exit Bottleneck)', 7.0, 3.6, BLUE, 'Camera + Metering Gate'),
        ('GATE D (Perimeter)', 7.0, 0.6, CYAN, 'ESP32 LoRa Relay Node')
    ]

    for title, x, y, col, desc in nodes:
        n_box = patches.FancyBboxPatch((x, y), 2.4, 1.3, boxstyle="round,pad=0.1", facecolor=PANEL_BG, edgecolor=col, lw=2)
        ax.add_patch(n_box)
        ax.text(x + 1.2, y + 0.9, title, color=col, ha='center', fontweight='bold', fontsize=8.5)
        ax.text(x + 1.2, y + 0.4, desc, color=TEXT_MUTED, ha='center', fontsize=7.5)

        # Connect to central hub with RF wave style lines
        if x < 3.0:
            ax.plot([x + 2.4, 3.8], [y + 0.65, 2.8], color=col, lw=2, linestyle='--')
        else:
            ax.plot([6.2, x], [2.8, y + 0.65], color=col, lw=2, linestyle='--')

    plt.title('CAMPUS-WIDE CLUSTER TOPOLOGY: Distributed Multi-Gate LoRa Mesh & Incident Core', color=TEXT_LIGHT, fontsize=13, fontweight='bold', pad=14)
    return save_fig(fig, 'pipe_campus_mesh.png')

print("Generating 15 detailed hardware & pipeline schematics...")
gen_lora_wiring_schematic()
gen_sensor_bus_schematic()
gen_receiver_actuator_schematic()
gen_camera_to_density_pipeline()
gen_radar_signal_processing()
gen_tof_photon_pipeline()
gen_lora_packet_pipeline()
gen_bytetrack_matching_pipeline()
gen_temple_gate_blueprint()
gen_railway_overbridge_blueprint()
gen_failover_state_machine_pipeline()
gen_cybersecurity_handshake_pipeline()
gen_mechanical_servo_barrier_action()
gen_emergency_dispatch_pipeline()
gen_sensor_fusion_matrix()
gen_calibration_walkthrough()
gen_kalman_filter_pipeline()
gen_campus_mesh_topology()
print("All mega assets created successfully!")

# ------------------------------------------------------------------------------
# 4. ASSEMBLE 40+ SLIDE PURE-IMAGE POWERPOINT PRESENTATION
# ------------------------------------------------------------------------------

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

def make_full_image_slide(slide, title_text, category_text, img_path, cat_color=RGB_EMERALD):
    # Black background
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = RGB_DARK_BG
    bg.line.color.rgb = RGB_DARK_BG

    # Top Header Banner
    tx_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.2), Inches(12.1), Inches(0.8))
    tf = tx_box.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = category_text.upper()
    p1.font.size = Pt(11)
    p1.font.bold = True
    p1.font.color.rgb = cat_color

    p2 = tf.add_paragraph()
    p2.text = title_text
    p2.font.size = Pt(19)
    p2.font.bold = True
    p2.font.color.rgb = RGB_WHITE

    # Add Full-Width Image below header
    if os.path.exists(img_path):
        # Center horizontally
        slide.shapes.add_picture(img_path, Inches(0.8), Inches(1.15), width=Inches(11.7))

# Build 40+ Pure Visual Slides
slides_manifest = [
    # Act 1: The Crisis & The Biophysics
    ("Hardware Prototype Hero View", "CPR SYSTEM OVERVIEW", "C:/Users/subha/Downloads/crowd-pressure-radar/pitch_assets/slide1_hero_prototype.png", RGB_EMERALD),
    ("Anatomy of Fatal Stampedes: Hathras & Itaewon", "THE HUMANITARIAN CRISIS", "C:/Users/subha/Downloads/crowd-pressure-radar/pitch_assets/crush_dynamics.png", RGB_RED),
    ("Biophysics: Velocity Decay vs Compressive Asphyxia (>4,500 N)", "FLUID DYNAMICS", "C:/Users/subha/Downloads/crowd-pressure-radar/generated_assets/diag_crush_curve.png", RGB_RED),
    ("The 17-Minute Human CCTV Latency Failure", "REACTION TIME GAP", "C:/Users/subha/Downloads/crowd-pressure-radar/generated_assets/diag_latency_gap.png", RGB_AMBER),

    # Act 2: What We Are Blocking & Inflow Control
    ("Catastrophic Unmanaged Chokepoint vs CPR Inflow Metering", "WHAT WE ARE BLOCKING", "C:/Users/subha/Downloads/crowd-pressure-radar/generated_assets/diag_inflow_metering.png", RGB_EMERALD),
    ("Mechanical Barrier Actuation: 90° Open vs 45° Meter vs 0° Halt", "PHYSICAL INFLOW ACTUATION", os.path.join(OUTPUT_DIR, 'mech_barrier_action.png'), RGB_AMBER),
    ("Fail-Open Mechanical Safety Spring (Zero Entrapment)", "SAFETY ENGINEERING", "C:/Users/subha/Downloads/crowd-pressure-radar/generated_assets/diag_servo_angles.png", RGB_EMERALD),

    # Act 3: System Topology & Deployment Blueprints
    ("6-Tier Distributed Cyber-Physical Architecture", "SYSTEM TOPOLOGY", "C:/Users/subha/Downloads/crowd-pressure-radar/system_architecture_diagram.png", RGB_EMERALD),
    ("Temple Deployment Blueprint: 200m Sub-GHz Link in Ancient Sanctum", "REAL-WORLD BLUEPRINT", os.path.join(OUTPUT_DIR, 'bp_temple_gate.png'), RGB_EMERALD),
    ("Transit Blueprint: Railway Foot Overbridge Staircase Metering", "REAL-WORLD BLUEPRINT", os.path.join(OUTPUT_DIR, 'bp_railway_overbridge.png'), RGB_CYAN),
    ("Campus Multi-Gate Cluster Mesh Topology & Central Incident Hub", "CAMPUS TOPOLOGY", os.path.join(OUTPUT_DIR, 'pipe_campus_mesh.png'), RGB_PURPLE),
    ("Complete Data Flow: From Camera & Radar to Cloud Webhooks", "DATA FLOW PIPELINE", "C:/Users/subha/Downloads/crowd-pressure-radar/pitch_assets/architecture_flowchart.png", RGB_BLUE),

    # Act 4: Hardware Schematics & Wiring
    ("ESP32 to Ra-02 LoRa SX1278 Dedicated VSPI Bus Wiring", "HARDWARE SCHEMATIC", os.path.join(OUTPUT_DIR, 'sch_lora_wiring.png'), RGB_CYAN),
    ("Shared I2C Bus: VL53L0X Laser ToF + SSD1306 OLED + Radar GPIOs", "HARDWARE SCHEMATIC", os.path.join(OUTPUT_DIR, 'sch_sensor_bus.png'), RGB_BLUE),
    ("ESP32 #2 Receiver Conflict-Free Actuator Wiring (LEDs, Buzzer, Servo)", "HARDWARE SCHEMATIC", os.path.join(OUTPUT_DIR, 'sch_receiver_actuators.png'), RGB_PURPLE),
    ("Physical Hardware Prototype Component Assembly", "PHYSICAL PROTOTYPE", "C:/Users/subha/Downloads/crowd-pressure-radar/prototype_render.jpg", RGB_EMERALD),

    # Act 5: Optical AI Vision & Mathematical Transformations
    ("Raw RTSP Camera Stream to Real-World Ground Density Pipeline", "TRANSFORMATION PIPELINE", os.path.join(OUTPUT_DIR, 'pipe_camera_to_density.png'), RGB_CYAN),
    ("Field 4-Point Homography Ground Calibration Walkthrough", "FIELD CALIBRATION", os.path.join(OUTPUT_DIR, 'pipe_calibration_walkthrough.png'), RGB_GREEN),
    ("Planar Projective Homography: Distorted Pixels to Metric Meters", "MATHEMATICAL RIGOR", "C:/Users/subha/Downloads/crowd-pressure-radar/generated_assets/diag_homography.png", RGB_EMERALD),
    ("8-Dimensional Kalman Filter State Space & Velocity Vectors", "KALMAN FILTER MATH", os.path.join(OUTPUT_DIR, 'pipe_kalman_filter.png'), RGB_AMBER),
    ("ByteTrack 2-Stage Association: Rescuing Low-Score Occluded People", "ALGORITHMIC DEEP DIVE", os.path.join(OUTPUT_DIR, 'pipe_bytetrack_matching.png'), RGB_AMBER),
    ("Bidirectional Vector Tripwire: Signed Cross-Product Determinant", "TRACKING MATHEMATICS", "C:/Users/subha/Downloads/crowd-pressure-radar/generated_assets/diag_tripwire.png", RGB_PURPLE),
    ("AI Algorithm & Multi-Object Detection Logic Flowchart", "AI ALGORITHM FLOW", "C:/Users/subha/Downloads/crowd-pressure-radar/algorithm_flowchart.png", RGB_BLUE),

    # Act 6: Radar & Sensor Signal Processing
    ("24GHz FMCW Radar: Sawtooth Sweep to Micro-Motion Breathing", "RADAR SIGNAL PROCESSING", os.path.join(OUTPUT_DIR, 'pipe_radar_signal.png'), RGB_RED),
    ("Radar vs Blinded Camera: Penetrating Fire, Smoke, Dust & Darkness", "SENSOR RESILIENCE", "C:/Users/subha/Downloads/crowd-pressure-radar/generated_assets/diag_radar_penetration.png", RGB_EMERALD),
    ("Laser Time-of-Flight Ranging: Speed-of-Light VCSEL Photon Pipeline", "PHOTONICS PIPELINE", os.path.join(OUTPUT_DIR, 'pipe_tof_photon.png'), RGB_CYAN),
    ("Sensor Fusion Truth Table: Real-World Failure Resilience", "SENSOR FUSION MATRIX", os.path.join(OUTPUT_DIR, 'mat_sensor_fusion.png'), RGB_AMBER),

    # Act 7: Wireless RF & Sub-GHz LoRa Physics
    ("Sub-GHz 433MHz Wave Diffraction vs 2.4GHz Wi-Fi Crowd Absorption", "RF PROPAGATION PHYSICS", "C:/Users/subha/Downloads/crowd-pressure-radar/generated_assets/diag_lora_rf.png", RGB_EMERALD),
    ("LoRa CSS Chirp Spread Spectrum Modulation & Packet Transmission", "RF TELEMETRY PIPELINE", os.path.join(OUTPUT_DIR, 'pipe_lora_modulation.png'), RGB_PURPLE),
    ("Decodability Below Noise Floor: SF12 at -137 dBm Sensitivity", "TELECOM RIGOR", "C:/Users/subha/Downloads/crowd-pressure-radar/pitch_assets/technology_benchmark.png", RGB_CYAN),

    # Act 8: State Machine & Auto-Failover
    ("3.5-Second Autonomous State Machine Failover Loop", "FAULT TOLERANCE", os.path.join(OUTPUT_DIR, 'pipe_failover_state_machine.png'), RGB_AMBER),
    ("Live Hardware-in-the-Loop Validation & Event Acks", "LIVE PROOF OF WORK", "C:/Users/subha/Downloads/crowd-pressure-radar/pitch_assets/slide6_live_proof.png", RGB_EMERALD),
    ("Crowd Pressure Index (CPI) Formulation & Weights Donut", "MATHEMATICAL FORMULATION", "C:/Users/subha/Downloads/crowd-pressure-radar/generated_assets/diag_cpi_donut.png", RGB_RED),

    # Act 9: Operator Cockpit & Emergency Dispatch
    ("React 19 Dashboard: Sub-50ms SSE Stream & Dynamic Zone Assignment", "OPERATOR CONSOLE", "C:/Users/subha/Downloads/sih-10551/full_saas_flow.png", RGB_BLUE),
    ("Automated Incident Escalation: Telegram Bot & WhatsApp Webhooks", "EMERGENCY DISPATCH", os.path.join(OUTPUT_DIR, 'pipe_emergency_dispatch.png'), RGB_EMERALD),
    ("Enterprise Operational Center & Edge Infrastructure", "ENTERPRISE DEPLOYMENT", "C:/Users/subha/Downloads/sih-10551/aegisrisk_computer_hero.jpg", RGB_CYAN),

    # Act 10: Cybersecurity, Economics & Future Roadmap
    ("Zero Trust Edge: TLS 1.3, Pre-Shared Keys & Zero-Biometric Privacy", "CYBERSECURITY ARCHITECTURE", os.path.join(OUTPUT_DIR, 'pipe_cybersecurity.png'), RGB_CYAN),
    ("Hardware Architecture Card Decomposition", "HARDWARE SPECIFICATION", "C:/Users/subha/Downloads/sih-10551/aegisrisk_architecture_cards.jpg", RGB_PURPLE),
    ("Radical Cost Disruption: < $25 BOM vs $10,000+ CCTV Software", "ECONOMIC FEASIBILITY", "C:/Users/subha/Downloads/crowd-pressure-radar/generated_assets/diag_bom_chart.png", RGB_EMERALD),
    ("Production Scaling: 3D Stereo Depth, FLIR Thermal & LoRa Mesh", "FUTURE ROADMAP", "C:/Users/subha/Downloads/sih-10551/enterprise_server_3d.jpg", RGB_AMBER),
    ("Real-Time Cyber-Physical Crowd Safety Platform", "EXECUTIVE SUMMARY", "C:/Users/subha/Downloads/sih-10551/exodus_desktop_system.jpg", RGB_EMERALD)
]

for title, cat, img, col in slides_manifest:
    slide = prs.slides.add_slide(blank_layout)
    make_full_image_slide(slide, title, cat, img, col)

out_deck = "C:/Users/subha/Downloads/CPR_Master_Presentation_Deck.pptx"
prs.save(out_deck)
print(f"Mega visual presentation successfully saved to: {out_deck}")
print(f"Total slides built: {len(slides_manifest)}")
