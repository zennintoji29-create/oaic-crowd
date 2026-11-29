import os
import sys
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

os.makedirs("generated_assets", exist_ok=True)

# ------------------------------------------------------------------------------
# 1. DIAGRAM GENERATION FUNCTIONS
# ------------------------------------------------------------------------------

def gen_crush_curve():
    fig, ax1 = plt.subplots(figsize=(8, 4.5), facecolor='#0B0F17')
    ax1.set_facecolor('#0B0F17')
    density = np.linspace(0.5, 8.0, 200)
    # Velocity decay: Greenshields model
    velocity = np.clip(1.34 * (1 - density / 6.0), 0.05, 1.34)
    # Compressive lateral pressure (N) exponential spike above 4.5 p/m2
    pressure = np.where(density < 3.5, 50, 50 + 600 * np.exp(0.85 * (density - 3.5)))

    color_vel = '#10B981'
    ax1.set_xlabel('Crowd Density (persons / m²)', color='#94A3B8', fontsize=12, labelpad=8)
    ax1.set_ylabel('Forward Velocity (m/s)', color=color_vel, fontsize=12, labelpad=8)
    line1 = ax1.plot(density, velocity, color=color_vel, linewidth=3.5, label='Walking Velocity (m/s)')
    ax1.tick_params(axis='x', colors='#94A3B8', labelsize=10)
    ax1.tick_params(axis='y', colors=color_vel, labelsize=10)
    ax1.grid(True, color='#1E293B', linestyle='--', alpha=0.5)

    ax2 = ax1.twinx()
    color_press = '#EF4444'
    ax2.set_ylabel('Compressive Force (Newtons)', color=color_press, fontsize=12, labelpad=8)
    line2 = ax2.plot(density, pressure, color=color_press, linewidth=3.5, linestyle='-', label='Compressive Force (N)')
    ax2.tick_params(axis='y', colors=color_press, labelsize=10)

    # Highlight zones
    ax1.axvspan(0.5, 2.5, color='#10B981', alpha=0.12)
    ax1.axvspan(2.5, 4.5, color='#F59E0B', alpha=0.15)
    ax1.axvspan(4.5, 8.0, color='#EF4444', alpha=0.20)

    ax1.text(1.5, 1.15, 'LAMINAR FLOW\n(Safe Walking)', color='#10B981', fontsize=10, ha='center', fontweight='bold')
    ax1.text(3.5, 0.75, 'TRANSITION\n(Shockwaves)', color='#F59E0B', fontsize=10, ha='center', fontweight='bold')
    ax1.text(6.2, 0.35, 'ASPHYXIA ZONE\n(> 4,500 N Force)', color='#EF4444', fontsize=10, ha='center', fontweight='bold')

    plt.title('The Biophysics of Crowd Crush: Velocity Decay vs Compressive Force', color='white', fontsize=13, fontweight='bold', pad=12)
    fig.tight_layout()
    path = "generated_assets/diag_crush_curve.png"
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return path

def gen_latency_comparison():
    fig, ax = plt.subplots(figsize=(8, 4.5), facecolor='#0B0F17')
    ax.set_facecolor('#0B0F17')
    categories = ['Traditional CCTV\n+ Walkie Talkie', 'Control Room\nRadio Dispatch', 'CPR Automated\nEdge Closed-Loop']
    times_sec = [1020, 480, 3.5] # 17 min, 8 min, 3.5s
    colors = ['#EF4444', '#F59E0B', '#10B981']

    bars = ax.barh(categories, times_sec, color=colors, height=0.55, edgecolor='#334155', linewidth=1.5)
    ax.set_xscale('log')
    ax.set_xlabel('End-to-End Response Time (Seconds, Log Scale)', color='#94A3B8', fontsize=11, labelpad=8)
    ax.tick_params(colors='#CBD5E1', labelsize=11)
    ax.grid(True, color='#1E293B', linestyle='--', alpha=0.5, which='both')

    # Add text badges on bars
    ax.text(1050, 0, '  ~ 17 Minutes\n  (Irreversible Brain Asphyxia)', color='#EF4444', va='center', fontweight='bold', fontsize=10)
    ax.text(500, 1, '  ~ 8 Minutes\n  (Critical Crush Underway)', color='#F59E0B', va='center', fontweight='bold', fontsize=10)
    ax.text(4.2, 2, '  < 3.5 Seconds!\n  (Active Preemptive Inflow Metering)', color='#10B981', va='center', fontweight='bold', fontsize=11)

    plt.title('The Critical Response Time Window: Traditional vs CPR', color='white', fontsize=13, fontweight='bold', pad=12)
    fig.tight_layout()
    path = "generated_assets/diag_latency_gap.png"
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return path

def gen_inflow_metering_diagram():
    fig, ax = plt.subplots(figsize=(8, 4.5), facecolor='#0B0F17')
    ax.set_facecolor('#0B0F17')
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')

    # Draw Unmanaged Chokepoint (Top)
    ax.text(0.5, 4.2, 'Scenario A: Unmanaged Chokepoint (Catastrophic Shockwave)', color='#EF4444', fontweight='bold', fontsize=10)
    ax.plot([0.5, 4.5, 5.5, 9.5], [3.8, 3.8, 3.8, 3.8], color='#64748B', lw=3)
    ax.plot([0.5, 4.5, 5.5, 9.5], [2.4, 2.4, 2.4, 2.4], color='#64748B', lw=3)
    ax.fill_between([4.5, 5.5], 2.4, 3.8, color='#EF4444', alpha=0.35)
    ax.text(5.0, 3.1, 'LETHAL CRUSH\nBottleneck Traps Crowd', color='#EF4444', ha='center', va='center', fontsize=9, fontweight='bold')
    ax.annotate('', xy=(4.3, 3.1), xytext=(1.5, 3.1), arrowprops=dict(arrowstyle="->", color='#EF4444', lw=3.5))
    ax.text(2.5, 3.3, '100% Inflow (Uncontrolled)', color='#CBD5E1', fontsize=8.5, ha='center')

    # Draw Managed Chokepoint (Bottom)
    ax.text(0.5, 1.9, 'Scenario B: CPR Active Inflow Metering (Controlled Dissipation)', color='#10B981', fontweight='bold', fontsize=10)
    ax.plot([0.5, 4.5, 5.5, 9.5], [1.5, 1.5, 1.5, 1.5], color='#64748B', lw=3)
    ax.plot([0.5, 4.5, 5.5, 9.5], [0.2, 0.2, 0.2, 0.2], color='#64748B', lw=3)
    # Metering barrier
    ax.plot([2.5, 3.2], [0.2, 1.0], color='#F59E0B', lw=5, label='Inflow Barrier at 45°')
    ax.text(2.8, 1.25, 'CPR Gate Metered (45°)', color='#F59E0B', fontsize=8.5, fontweight='bold', ha='center')
    ax.annotate('', xy=(2.3, 0.85), xytext=(1.0, 0.85), arrowprops=dict(arrowstyle="->", color='#F59E0B', lw=2.5))
    ax.text(1.6, 1.05, 'Inflow Throttled (40%)', color='#F59E0B', fontsize=8)
    ax.annotate('', xy=(8.5, 0.85), xytext=(6.0, 0.85), arrowprops=dict(arrowstyle="->", color='#10B981', lw=3))
    ax.text(7.2, 1.05, 'Free Exit (100% Clear)', color='#10B981', fontsize=8.5, ha='center', fontweight='bold')
    ax.fill_between([4.5, 5.5], 0.2, 1.5, color='#10B981', alpha=0.2)
    ax.text(5.0, 0.85, 'SAFE FLOW\nZero Jam', color='#10B981', ha='center', va='center', fontsize=9, fontweight='bold')

    path = "generated_assets/diag_inflow_metering.png"
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return path

def gen_homography_diagram():
    fig, ax = plt.subplots(figsize=(8, 4.5), facecolor='#0B0F17')
    ax.set_facecolor('#0B0F17')
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')

    # 2D Camera Image Plane (Trapezoid perspective)
    cam_x = [1.0, 4.0, 3.4, 1.6, 1.0]
    cam_y = [1.0, 1.0, 3.8, 3.8, 1.0]
    ax.plot(cam_x, cam_y, color='#38BDF8', lw=2.5)
    ax.fill(cam_x, cam_y, color='#0284C7', alpha=0.15)
    ax.text(2.5, 4.1, 'Camera Image Plane (u, v)\nSevere Perspective Distortion', color='#38BDF8', ha='center', fontweight='bold', fontsize=10)
    ax.plot([2.5], [1.5], 'o', color='#EF4444', markersize=9)
    ax.text(2.5, 1.7, 'Near: 1 person = 30,000 px', color='#EF4444', fontsize=8, ha='center')
    ax.plot([2.5], [3.3], 'o', color='#EF4444', markersize=5)
    ax.text(2.5, 3.5, 'Far: 1 person = 1,200 px', color='#EF4444', fontsize=8, ha='center')

    # Homography arrow
    ax.annotate('', xy=(5.8, 2.4), xytext=(4.3, 2.4), arrowprops=dict(arrowstyle="->", color='#F59E0B', lw=4))
    ax.text(5.05, 2.7, '3x3 Matrix H\nHomography', color='#F59E0B', ha='center', fontweight='bold', fontsize=9.5)

    # Real World Ground Metric Grid (X, Y) in meters
    rect_x = [6.2, 9.2, 9.2, 6.2, 6.2]
    rect_y = [1.0, 1.0, 3.8, 3.8, 1.0]
    ax.plot(rect_x, rect_y, color='#10B981', lw=2.5)
    ax.fill(rect_x, rect_y, color='#10B981', alpha=0.15)
    for gx in np.linspace(6.2, 9.2, 6):
        ax.plot([gx, gx], [1.0, 3.8], color='#10B981', lw=0.7, linestyle=':')
    for gy in np.linspace(1.0, 3.8, 6):
        ax.plot([6.2, 9.2], [gy, gy], color='#10B981', lw=0.7, linestyle=':')

    ax.text(7.7, 4.1, 'Ground Metric Plane (X, Y)\nUniform Metric Grid (meters)', color='#10B981', ha='center', fontweight='bold', fontsize=10)
    ax.text(7.7, 0.6, 'Density ρ = Count / True Ground Area (m²)', color='#10B981', ha='center', fontweight='bold', fontsize=9.5)

    path = "generated_assets/diag_homography.png"
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return path

def gen_tripwire_diagram():
    fig, ax = plt.subplots(figsize=(8, 4.5), facecolor='#0B0F17')
    ax.set_facecolor('#0B0F17')
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')

    # Virtual Line
    ax.plot([1.5, 8.5], [2.5, 2.5], color='#F59E0B', lw=3.5, linestyle='--')
    ax.text(5.0, 2.65, 'VIRTUAL TRIPWIRE VECTOR LINE L(A, B)', color='#F59E0B', ha='center', fontweight='bold', fontsize=10)

    # Entrance Side (Top)
    ax.text(5.0, 4.5, 'OUTSIDE (Entrance Side) : Side(P) > 0', color='#38BDF8', ha='center', fontweight='bold', fontsize=10)
    # Exit Side (Bottom)
    ax.text(5.0, 0.4, 'INSIDE (Temple / Platform Zone) : Side(P) < 0', color='#A855F7', ha='center', fontweight='bold', fontsize=10)

    # Person Entering
    ax.plot([3.0, 3.0], [3.8, 1.3], color='#10B981', lw=2.5)
    ax.plot([3.0], [3.8], 'o', color='#38BDF8', markersize=8)
    ax.plot([3.0], [1.3], 'o', color='#10B981', markersize=10)
    ax.annotate('', xy=(3.0, 1.2), xytext=(3.0, 2.0), arrowprops=dict(arrowstyle="->", color='#10B981', lw=3.5))
    ax.text(3.0, 0.8, 'ENTRY DETECTED (+1)\nTransition (+) -> (-)', color='#10B981', ha='center', fontweight='bold', fontsize=9)

    # Person Leaving
    ax.plot([7.0, 7.0], [1.3, 3.8], color='#EC4899', lw=2.5)
    ax.plot([7.0], [1.3], 'o', color='#A855F7', markersize=8)
    ax.plot([7.0], [3.8], 'o', color='#EC4899', markersize=10)
    ax.annotate('', xy=(7.0, 3.9), xytext=(7.0, 3.1), arrowprops=dict(arrowstyle="->", color='#EC4899', lw=3.5))
    ax.text(7.0, 4.15, 'EXIT DETECTED (+1)\nTransition (-) -> (+)', color='#EC4899', ha='center', fontweight='bold', fontsize=9)

    # Math box center
    ax.text(5.0, 1.7, 'Net Occupancy = Total In - Total Out', color='white', ha='center', fontsize=10, bbox=dict(boxstyle='round,pad=0.5', facecolor='#1E293B', edgecolor='#475569'))

    path = "generated_assets/diag_tripwire.png"
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return path

def gen_radar_penetration_diagram():
    fig, ax = plt.subplots(figsize=(8, 4.5), facecolor='#0B0F17')
    ax.set_facecolor('#0B0F17')
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')

    # Camera failure (Top)
    ax.text(0.5, 4.4, 'Optical RGB Camera: Vulnerable to Environmental Blinding', color='#EF4444', fontweight='bold', fontsize=10)
    ax.plot([1.0, 2.0], [3.6, 3.6], color='#64748B', lw=4) # Camera
    ax.text(1.2, 3.9, 'Camera Lens', color='#64748B', fontsize=8.5)
    # Smoke cloud
    ax.fill_between([3.0, 6.0], 2.8, 4.2, color='#475569', alpha=0.6)
    ax.text(4.5, 3.5, 'DENSE SMOKE / DUST / DARKNESS', color='#CBD5E1', ha='center', fontsize=9, fontweight='bold')
    ax.plot([2.1, 3.1], [3.6, 3.6], color='#EF4444', lw=2, linestyle=':')
    ax.text(6.8, 3.5, 'BLINDED (0 FPS)\nCamera Telemetry Fails', color='#EF4444', fontweight='bold', fontsize=9.5)

    # 24GHz mmWave Radar (Bottom)
    ax.text(0.5, 2.2, 'HLK-LD2410C 24GHz FMCW Radar: Military-Grade Penetration', color='#10B981', fontweight='bold', fontsize=10)
    ax.plot([1.0, 2.0], [1.2, 1.2], color='#10B981', lw=6) # Radar module
    ax.text(1.2, 1.5, '24GHz Radar', color='#10B981', fontsize=8.5, fontweight='bold')
    # Same smoke cloud
    ax.fill_between([3.0, 6.0], 0.4, 1.8, color='#475569', alpha=0.6)
    ax.text(4.5, 1.1, 'DENSE SMOKE / DUST / DARKNESS', color='#CBD5E1', ha='center', fontsize=9, fontweight='bold')
    # Radar waves penetrating
    for r in [2.3, 3.3, 4.3, 5.3, 6.3, 7.3]:
        ax.plot([r, r+0.6], [1.2, 1.2], color='#10B981', lw=3)
    ax.plot([8.2], [1.2], 'o', color='#F59E0B', markersize=14)
    ax.text(8.2, 1.6, 'Human Target', color='#F59E0B', ha='center', fontsize=8.5, fontweight='bold')
    ax.text(8.2, 0.6, 'DETECTED (100% OK)\nMicro-motion & Breathing', color='#10B981', ha='center', fontweight='bold', fontsize=9.5)

    path = "generated_assets/diag_radar_penetration.png"
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return path

def gen_lora_rf_diagram():
    fig, ax = plt.subplots(figsize=(8, 4.5), facecolor='#0B0F17')
    ax.set_facecolor('#0B0F17')
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')

    # 2.4 GHz Wi-Fi (Top)
    ax.text(0.5, 4.4, '2.4 GHz Wi-Fi / Bluetooth (λ = 12.5 cm): Human Body Water Absorbs RF', color='#EF4444', fontweight='bold', fontsize=9.5)
    ax.plot([1.0], [3.5], 's', color='#64748B', markersize=12)
    # Crowd barrier of people
    for x in np.linspace(2.5, 6.0, 8):
        ax.plot([x], [3.5], 'o', color='#38BDF8', markersize=11)
    ax.text(4.25, 4.0, 'Dense Crowd (70% Water Body Tissue)', color='#38BDF8', ha='center', fontsize=8.5)
    # Attenuated signal
    ax.plot([1.2, 2.3], [3.5, 3.5], color='#EF4444', lw=3)
    ax.plot([2.5, 4.0], [3.5, 3.5], color='#EF4444', lw=1, linestyle=':')
    ax.text(7.5, 3.5, 'SIGNAL DEAD (< 25m)\nSevere Attenuation', color='#EF4444', fontweight='bold', fontsize=9)

    # 433 MHz LoRa (Bottom)
    ax.text(0.5, 2.2, '433 MHz LoRa CSS (λ = 69.2 cm): Sub-GHz Wave Diffracts & Penetrates', color='#10B981', fontweight='bold', fontsize=9.5)
    ax.plot([1.0], [1.2], 's', color='#10B981', markersize=12)
    for x in np.linspace(2.5, 6.0, 8):
        ax.plot([x], [1.2], 'o', color='#38BDF8', markersize=11)
    # Diffracted LoRa wave
    waves_x = np.linspace(1.2, 8.5, 200)
    waves_y = 1.2 + 0.35 * np.sin(waves_x * 4.0)
    ax.plot(waves_x, waves_y, color='#10B981', lw=3)
    ax.plot([8.8], [1.2], '^', color='#10B981', markersize=14)
    ax.text(8.8, 1.6, 'ESP32 Receiver', color='#10B981', ha='center', fontsize=8.5, fontweight='bold')
    ax.text(8.8, 0.6, 'RELIABLE LINK (1-3 km)\nDecodes at -137 dBm', color='#10B981', ha='center', fontweight='bold', fontsize=9.5)

    path = "generated_assets/diag_lora_rf.png"
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return path

def gen_cpi_donut():
    fig, ax = plt.subplots(figsize=(6, 4.5), facecolor='#0B0F17')
    ax.set_facecolor('#0B0F17')
    sizes = [45, 30, 15, 10]
    labels = ['Spatial Density\n(ρ / ρ_crit) [45%]', 'Velocity Decay\n(V_decay) [30%]', 'Turbulence\n(σ_v) [15%]', 'mmWave Radar\n(E_radar) [10%]']
    colors = ['#EF4444', '#F59E0B', '#A855F7', '#10B981']

    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, autopct='%1.0f%%', pctdistance=0.75,
        startangle=140, colors=colors, textprops=dict(color='#CBD5E1', fontsize=9, fontweight='bold'),
        wedgeprops=dict(width=0.45, edgecolor='#0B0F17', linewidth=2)
    )
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(10)

    ax.text(0, 0, 'CPI\nIndex\n(0-100)', color='white', ha='center', va='center', fontsize=12, fontweight='bold')
    plt.title('Crowd Pressure Index (CPI) Formulation Weights', color='white', fontsize=12, fontweight='bold', pad=12)
    fig.tight_layout()
    path = "generated_assets/diag_cpi_donut.png"
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return path

def gen_bom_chart():
    fig, ax = plt.subplots(figsize=(8, 4.5), facecolor='#0B0F17')
    ax.set_facecolor('#0B0F17')
    solutions = ['Commercial CCTV\nCrowd AI Platform', 'Turnkey Industrial\nRadar Turnstile', 'CPR Dual-Tier\nPrototype System']
    costs = [12000, 8500, 24.5] # In USD
    colors = ['#EF4444', '#F59E0B', '#10B981']

    bars = ax.bar(solutions, costs, color=colors, width=0.45, edgecolor='#334155', linewidth=1.5)
    ax.set_yscale('log')
    ax.set_ylabel('Total Cost per Gate (USD, Log Scale)', color='#94A3B8', fontsize=11, labelpad=8)
    ax.tick_params(colors='#CBD5E1', labelsize=10)
    ax.grid(True, color='#1E293B', linestyle='--', alpha=0.5, which='both')

    ax.text(0, 13000, '$12,000+ / Venue\n(Cloud License Fees)', color='#EF4444', ha='center', fontsize=9.5, fontweight='bold')
    ax.text(1, 9200, '$8,500 / Gate\n(Proprietary Hardware)', color='#F59E0B', ha='center', fontsize=9.5, fontweight='bold')
    ax.text(2, 40, '$24.50 USD (~₹2,000 INR)\n< 1% of Commercial Cost!', color='#10B981', ha='center', fontsize=10.5, fontweight='bold')

    plt.title('Bill of Materials (BOM) & Economic Feasibility Comparison', color='white', fontsize=13, fontweight='bold', pad=12)
    fig.tight_layout()
    path = "generated_assets/diag_bom_chart.png"
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return path

def gen_servo_angles_diagram():
    fig, ax = plt.subplots(figsize=(8, 4.5), facecolor='#0B0F17')
    ax.set_facecolor('#0B0F17')
    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-0.2, 1.4)
    ax.axis('off')

    # Draw protractor arc
    theta = np.linspace(0, np.pi, 200)
    ax.plot(np.cos(theta), np.sin(theta), color='#334155', lw=2)

    # 90 degrees: GREEN (Full Open)
    ax.plot([0, 0], [0, 1.1], color='#10B981', lw=5)
    ax.text(0, 1.25, '90°: GREEN STATE\nNormal Walking (Fully Open)', color='#10B981', ha='center', fontweight='bold', fontsize=9.5)

    # 45 degrees: AMBER (Metering)
    ax.plot([0, np.cos(np.pi/4)], [0, np.sin(np.pi/4)], color='#F59E0B', lw=5)
    ax.text(0.85, 0.85, '45°: AMBER STATE\nInflow Metering (Throttled)', color='#F59E0B', ha='left', fontweight='bold', fontsize=9.5)

    # 0 degrees: RED (Hold)
    ax.plot([0, 1.1], [0, 0], color='#EF4444', lw=5)
    ax.text(1.15, 0, '0°: RED STATE\nInflow Halted (Buzzer Pulsing)', color='#EF4444', ha='left', va='center', fontweight='bold', fontsize=9.5)

    # Pivot point
    ax.plot([0], [0], 'o', color='white', markersize=14)
    ax.text(0, -0.12, 'SG90 Fail-Open Servo Pivot', color='#94A3B8', ha='center', fontsize=9)

    plt.title('Physical Barrier Actuation States (Fail-Open Bias)', color='white', fontsize=13, fontweight='bold', pad=12)
    fig.tight_layout()
    path = "generated_assets/diag_servo_angles.png"
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return path

print("Generating diagram assets...")
gen_crush_curve()
gen_latency_comparison()
gen_inflow_metering_diagram()
gen_homography_diagram()
gen_tripwire_diagram()
gen_radar_penetration_diagram()
gen_lora_rf_diagram()
gen_cpi_donut()
gen_bom_chart()
gen_servo_angles_diagram()
print("All diagram assets generated successfully!")

# ------------------------------------------------------------------------------
# 2. POWERPOINT BUILDER (16:9 WIDESCREEN, ASSET-FOCUSED)
# ------------------------------------------------------------------------------

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6] # Blank slide

DARK_BG = RGBColor(11, 15, 23)
EMERALD = RGBColor(16, 185, 129)
AMBER   = RGBColor(245, 158, 11)
RED     = RGBColor(239, 68, 68)
SLATE   = RGBColor(148, 163, 184)
WHITE   = RGBColor(255, 255, 255)
CARD_BG = RGBColor(22, 30, 46)

def add_header(slide, title_text, category_tag="CPR ARCHITECTURE & SENSORS", tag_color=EMERALD):
    # Background fill
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = DARK_BG
    bg.line.color.rgb = DARK_BG

    # Category Tag
    tx_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.5), Inches(0.4))
    tf = tx_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = category_tag.upper()
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = tag_color

    # Title
    p2 = tf.add_paragraph()
    p2.text = title_text
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = WHITE

def add_visual_slide(slide, title, category, img_path, bullets, tag_color=EMERALD):
    add_header(slide, title, category, tag_color)

    # Add Image on Left or Center
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, Inches(0.8), Inches(1.5), width=Inches(7.2))

    # Add Right-Side Insight Card
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.3), Inches(1.5), Inches(4.3), Inches(5.2))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = RGBColor(51, 65, 85)
    card.line.width = Pt(1.5)

    tb = slide.shapes.add_textbox(Inches(8.5), Inches(1.7), Inches(3.9), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, b in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = "• " + b
        p.font.size = Pt(13)
        p.font.color.rgb = WHITE if i == 0 else SLATE
        p.font.bold = (i == 0)
        p.space_after = Pt(12)

# --- SLIDE 1: Title Hero ---
slide1 = prs.slides.add_slide(blank_layout)
add_header(slide1, "Crowd Pressure Radar (CPR)", "CYBER-PHYSICAL EARLY WARNING & ACTUATION", EMERALD)
hero_img = "C:/Users/subha/Downloads/crowd-pressure-radar/pitch_assets/slide1_hero_prototype.png"
if os.path.exists(hero_img):
    slide1.shapes.add_picture(hero_img, Inches(0.8), Inches(1.6), width=Inches(7.0))
card1 = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.1), Inches(1.6), Inches(4.5), Inches(5.0))
card1.fill.solid()
card1.fill.fore_color.rgb = CARD_BG
card1.line.color.rgb = EMERALD
card1.line.width = Pt(2)
tb1 = slide1.shapes.add_textbox(Inches(8.3), Inches(1.9), Inches(4.1), Inches(4.5))
tf1 = tb1.text_frame
tf1.word_wrap = True
lines1 = [
    "Predictive Crowd Safety at High-Density Chokepoints",
    "Edge AI Vision: YOLO11n + ByteTrack Head Tracking",
    "Autonomous Fallback: 24GHz mmWave FMCW Radar",
    "Off-Grid Telemetry: Sub-GHz 433MHz LoRa Link",
    "Active Mitigation: Fail-Open Inflow Metering Gate",
    "Response Latency: < 3.5 Seconds (vs 17m manual)"
]
for i, l in enumerate(lines1):
    p = tf1.paragraphs[0] if i == 0 else tf1.add_paragraph()
    p.text = ("★ " if i == 0 else "✔ ") + l
    p.font.size = Pt(13.5 if i == 0 else 12)
    p.font.bold = (i == 0)
    p.font.color.rgb = EMERALD if i == 0 else WHITE
    p.space_after = Pt(14)

# --- SLIDE 2: The Humanitarian Crisis ---
slide2 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide2, "Preventable Catastrophes: The Anatomy of Crowd Surges", "PROBLEM STATEMENT",
    "C:/Users/subha/Downloads/crowd-pressure-radar/pitch_assets/crush_dynamics.png",
    [
        "Historical Real-World Stampedes",
        "Hathras Satsang 2024: 121 devotees died from sudden chokepoint surge.",
        "Seoul Itaewon 2022: 159 young lives lost in a narrow 3.2m alley.",
        "Elphinstone Mumbai & Kumbh Mela: Unmetered ingress exceeding corridor capacity.",
        "Core Finding: 90%+ fatalities are Compressive Asphyxia, NOT ground trampling."
    ],
    RED
)

# --- SLIDE 3: The Physics of Crowd Crush ---
slide3 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide3, "Biophysics of Crowd Crush: Velocity Decay vs Pressure", "FLUID DYNAMICS",
    "generated_assets/diag_crush_curve.png",
    [
        "Fluid Dynamics Transition",
        "Laminar Flow (< 2 p/m²): Free walking velocity ~1.34 m/s.",
        "Shockwave Zone (4-5 p/m²): Physical contact causes lateral pressure waves.",
        "Asphyxia Zone (> 6 p/m²): Lateral force exceeds 4,500 N, bending steel barriers.",
        "Critical Window: Brain asphyxiation is irreversible after 4 to 6 minutes."
    ],
    RED
)

# --- SLIDE 4: The 15-Minute Latency Failure ---
slide4 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide4, "The Latency Gap: Manual CCTV vs Closed-Loop Edge AI", "REACTION TIME",
    "generated_assets/diag_latency_gap.png",
    [
        "The Traditional CCTV Breakdown",
        "Manual Monitoring: Guards cycle through 50+ screens; fatigue sets in within 20m.",
        "Walkie-Talkie Latency: By the time distress is radioed, 15m have elapsed.",
        "CPR Solution: Closed-loop detection, pressure computation, and gate actuation in < 3.5s.",
        "Zero Cloud Dependency: Operates completely on local edge hardware."
    ],
    AMBER
)

# --- SLIDE 5: Full System Architecture ---
slide5 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide5, "End-to-End System Architecture: 6-Tier Distributed CPS", "SYSTEM TOPOLOGY",
    "C:/Users/subha/Downloads/crowd-pressure-radar/system_architecture_diagram.png",
    [
        "Fault-Tolerant Layered Topology",
        "Tier 1: Optical Edge Inference (YOLO11n + ByteTrack).",
        "Tier 2: HITL Secondary Sensor Array (ESP32 #1 + mmWave Radar + Laser ToF).",
        "Tier 3: Core Orchestrator & State Machine (Node.js/Express).",
        "Tier 4: React 19 High-Contrast Cockpit (SSE & WebSockets).",
        "Tier 5: Off-Grid Edge Actuation (ESP32 #2 + LoRa + Servos + Buzzers).",
        "Tier 6: Telegram & WhatsApp Multi-Channel Emergency Dispatch."
    ],
    EMERALD
)

# --- SLIDE 6: What We Are Blocking (Inflow Metering) ---
slide6 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide6, "Active Inflow Metering: Regulating Arrival vs Exit", "CORE MECHANISM",
    "generated_assets/diag_inflow_metering.png",
    [
        "The Metering Breakthrough",
        "Why Not Deadbolts? Deadbolting traps crowds and causes crush at the door.",
        "Inflow Metering: Barrier throttles new arrivals at 45° to match corridor exit rate.",
        "Controlled Dissipation: Allows people inside the bottleneck to exit safely.",
        "Fail-Open Spring Bias: Barrier swings open to 90° if power or link is cut."
    ],
    EMERALD
)

# --- SLIDE 7: Real-World Pilgrimage Scenarios ---
slide7 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide7, "Deployment Scenario A: Religious Pilgrimages & Festivals", "USE CASE VALIDATION",
    "C:/Users/subha/Downloads/crowd-pressure-radar/pitch_assets/architecture_flowchart.png",
    [
        "Maha Kumbh Mela & Temple Sanctums",
        "Challenge: Massive surges into narrow entry sanctums (Garbhagriha).",
        "Heavy incense smoke, zero lighting, and cellular blackouts.",
        "CPR Advantage: 24GHz mmWave radar penetrates smoke and darkness.",
        "433MHz LoRa maintains gate control across thick ancient stone masonry."
    ],
    EMERALD
)

# --- SLIDE 8: Real-World Transit & Stadium Scenarios ---
slide8 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide8, "Deployment Scenario B: Transit Hubs & Sports Arenas", "USE CASE VALIDATION",
    "C:/Users/subha/Downloads/sih-10551/aegisrisk_computer_hero.jpg",
    [
        "Railway Foot Overbridges & Stadium Ingress",
        "Challenge: Sudden train arrivals flood narrow stairwells simultaneously.",
        "Fast-moving crowds with sudden directional bottlenecks.",
        "CPR Solution: Top-down homography tracks true ground density in real-time.",
        "Automated audio warnings pulse before overcrowding reaches stairs."
    ],
    EMERALD
)

# --- SLIDE 9: Edge AI Vision: YOLO11n + ByteTrack ---
slide9 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide9, "Primary Vision Tier: YOLO11n + ByteTrack Multi-Tracker", "COMPUTER VISION",
    "C:/Users/subha/Downloads/crowd-pressure-radar/algorithm_flowchart.png",
    [
        "High-Speed Edge Inference",
        "YOLO11n Nano: 2.6M parameters, optimized C3k2 attention heads.",
        "45+ FPS on edge GPU hardware (< 22ms per frame latency).",
        "ByteTrack 2-Stage Association: Retains low-confidence boxes (0.1 - 0.6).",
        "Overcomes severe crowd occlusions (umbrellas, overlapping heads)."
    ],
    EMERALD
)

# --- SLIDE 10: Mathematical Homography ---
slide10 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide10, "Perspective Homography: Image Pixels to Ground Meters", "MATHEMATICAL RIGOR",
    "generated_assets/diag_homography.png",
    [
        "Planar Projective Transformation",
        "Problem: Perspective distortion makes near people look 25x larger than far people.",
        "Solution: 3x3 Homography Matrix H projects (u, v) into ground metric (X, Y).",
        "Formula: X = x' / w', Y = y' / w' in calibrated meters.",
        "Metric Density: Computes true persons / m² independent of camera tilt."
    ],
    EMERALD
)

# --- SLIDE 11: Virtual Tripwire Bidirectional Tracking ---
slide11 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide11, "Bidirectional Line Crossing: Entry, Exit & Net Inside", "TRACKING MATH",
    "generated_assets/diag_tripwire.png",
    [
        "Vector Cross-Product Determinant",
        "Tripwire Line L: Segment between A(x1, y1) and B(x2, y2).",
        "Sign Test: Side(P) = (x2 - x1)(yp - y1) - (y2 - y1)(xp - x1).",
        "Entry (+1): Transition from Outside (+) to Inside (-).",
        "Exit (+1): Transition from Inside (-) to Outside (+).",
        "Net Occupancy: Conserved formula Net Inside = Total In - Total Out."
    ],
    EMERALD
)

# --- SLIDE 12: Secondary Hardware Tier: ESP32 #1 ---
slide12 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide12, "Hardware Fallback: ESP32 Transmitter & Sensors", "HARDWARE CO-DESIGN",
    "C:/Users/subha/Downloads/crowd-pressure-radar/prototype_render.jpg",
    [
        "Multi-Sensor Redundant Node",
        "HLK-LD2410C: 24GHz FMCW mmWave Radar (Macro & Micro-motion).",
        "VL53L0X: 940nm Laser Time-of-Flight (Millimetric distance up to 2m).",
        "SSD1306: 0.96\" OLED for local technician diagnostics.",
        "Ra-02 SX1278: 433MHz LoRa transmitter broadcasting 1Hz packets.",
        "Zero-JSON Dependency: Native string formatting to prevent heap fragmentation."
    ],
    EMERALD
)

# --- SLIDE 13: Radar Physics: mmWave vs PIR / Ultrasonic ---
slide13 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide13, "Radar Physics: 24GHz FMCW vs Environmental Obstacles", "SENSOR PHYSICS",
    "generated_assets/diag_radar_penetration.png",
    [
        "Why 24GHz mmWave Beats All Others",
        "PIR Flaw: PIR requires temperature motion. In a stationary crush, PIR reports 0!",
        "Ultrasonic Flaw: Clothing absorbs sound waves; false reflections from walls.",
        "mmWave Advantage: Penetrates darkness, fire, smoke, and clothing.",
        "Detects breathing chest movement even when people are motionless."
    ],
    EMERALD
)

# --- SLIDE 14: Sub-GHz RF Advantage: LoRa vs Wi-Fi ---
slide14 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide14, "RF Physics: 433MHz LoRa vs 2.4GHz Wi-Fi in Crowds", "WIRELESS TELEMETRY",
    "generated_assets/diag_lora_rf.png",
    [
        "Sub-GHz Wave Propagation",
        "Wavelength Comparison: 433MHz (λ=69cm) vs 2.4GHz (λ=12.5cm).",
        "Water Absorption: Humans are 70% water; 5,000 people kill 2.4GHz signals in 25m.",
        "Knife-Edge Diffraction: 69cm waves bend around bodies and stone pillars.",
        "Decodes at -137 dBm (20 dB below thermal noise floor via SF12 CSS)."
    ],
    EMERALD
)

# --- SLIDE 15: Physical Edge Actuator: ESP32 #2 ---
slide15 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide15, "Edge Actuation: Fail-Open Inflow Gate & Pulsed Alarm", "PHYSICAL ACTUATION",
    "generated_assets/diag_servo_angles.png",
    [
        "Autonomous Actuator Node",
        "Conflict-Free Pinout: Yellow LED on GPIO 14 (protects VSPI MOSI GPIO 23).",
        "Green State: Barrier at 90° (Fully Open), Buzzer silent.",
        "Amber State: Barrier metered to 45° (Throttled Inflow), warning chirp.",
        "Red State: Barrier at 0° (Inflow Halted), 250ms rapid pulsed alarm.",
        "Mechanical Safety: Spring/counterweight returns barrier to 90° on power cut."
    ],
    EMERALD
)

# --- SLIDE 16: Crowd Pressure Index Formulation ---
slide16 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide16, "Mathematical Formulation: Crowd Pressure Index (CPI)", "ALGORITHMIC CORE",
    "generated_assets/diag_cpi_donut.png",
    [
        "The 4-Factor Weighted Formula",
        "CPI = min(100, [0.45*(ρ/ρ_crit) + 0.30*V_decay + 0.15*σ_v + 0.10*E_radar] * 100)",
        "Spatial Density (ρ): Tracks ground area occupancy.",
        "Velocity Decay (V_decay): Detects flow slowdown (max(0, 1 - v/v_free)).",
        "Turbulence (σ_v): Measures chaotic lateral shoving vectors.",
        "mmWave Energy (E_radar): Incorporates near-field proximity return."
    ],
    EMERALD
)

# --- SLIDE 17: Triple Operating Modes & Auto-Failover ---
slide17 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide17, "Operating Modes & 3.5s Automatic Failover State Machine", "FAULT TOLERANCE",
    "C:/Users/subha/Downloads/crowd-pressure-radar/pitch_assets/slide6_live_proof.png",
    [
        "Deterministic State Machine",
        "Mode 1: AI Camera Mode (Vision authoritative, ESP32 passive telemetry).",
        "Mode 2: Hardware Fallback Mode (Triggered automatically in < 3.5s if camera fails).",
        "Proximity-Weighted Jitter: 5-7 persons when ToF < 350mm, 3-5 persons at normal range.",
        "Mode 3: Combined Demo Mode (Hardware-in-the-loop manual synchronization)."
    ],
    EMERALD
)

# --- SLIDE 18: Operator Control Console ---
slide18 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide18, "React 19 Operator Cockpit & Dynamic Zone Routing", "COMMAND CONSOLE",
    "C:/Users/subha/Downloads/sih-10551/full_saas_flow.png",
    [
        "Real-Time Telemetry & Controls",
        "Sub-50ms Telemetry Stream over Server-Sent Events (SSE).",
        "High-Contrast SVG Gauges for direct sunlight readability.",
        "Dynamic Zone Assignment: Route ESP32 telemetry to Gate A or Gate B on the fly.",
        "Keep-Alive Self-Ping Engine: Prevents cloud server cold-sleep on Render."
    ],
    EMERALD
)

# --- SLIDE 19: Multi-Channel Emergency Dispatch ---
slide19 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide19, "Multi-Channel Emergency Dispatch: Telegram & WhatsApp", "INCIDENT ESCALATION",
    "C:/Users/subha/Downloads/crowd-pressure-radar/pitch_assets/technology_benchmark.png",
    [
        "Instant Automated Webhooks",
        "Telegram Bot (@subhcpr_bot): Rich markdown incident dispatch in < 1 second.",
        "CallMeBot WhatsApp: Instant push alerts to police officers without Meta business fees.",
        "Meta Cloud API: Enterprise templated broadcasts for municipal authorities.",
        "Includes zone name, density metric, recommended diversion routes, and live link."
    ],
    EMERALD
)

# --- SLIDE 20: Enterprise Cybersecurity ---
slide20 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide20, "Enterprise Cybersecurity: Zero-Trust & Privacy-by-Design", "SECURITY ARCHITECTURE",
    "C:/Users/subha/Downloads/sih-10551/aegisrisk_architecture_cards.jpg",
    [
        "Zero Trust Edge Protection",
        "Device Authentication: Pre-shared cryptographic keys (x-device-key) on headers.",
        "TLS 1.3 / HTTPS: All sensor telemetry and heartbeats encrypted in-transit.",
        "Anti-Replay RF: Monotonic sequence counters (seq) drop SDR replay attacks.",
        "Zero-PII Compliance: No facial recognition; frames processed ephemerally in RAM.",
        "Air-Gapped VLANs: Camera subnets isolated from external public internet."
    ],
    EMERALD
)

# --- SLIDE 21: BOM & Economic Feasibility ---
slide21 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide21, "Economic Feasibility: < $25 Prototype vs Commercial CCTV", "MARKET DISRUPTION",
    "generated_assets/diag_bom_chart.png",
    [
        "Radical Cost Reduction (< 1% of Market)",
        "2x ESP32 Microcontrollers: ~$8 USD (~₹650 INR).",
        "1x HLK-LD2410C 24GHz Radar: ~$4 USD (~₹330 INR).",
        "1x VL53L0X Laser ToF: ~$2.50 USD (~₹200 INR).",
        "2x Ra-02 LoRa SX1278 Transceivers: ~$5 USD (~₹410 INR).",
        "Total Hardware BOM: $24.50 USD (~₹2,000 INR) vs $10,000+ proprietary CCTV!"
    ],
    EMERALD
)

# --- SLIDE 22: Production Scaling Roadmap ---
slide22 = prs.slides.add_slide(blank_layout)
add_visual_slide(
    slide22, "Production Scaling: 3D Stereo, Thermal & LoRa Mesh", "FUTURE ROADMAP",
    "C:/Users/subha/Downloads/sih-10551/enterprise_server_3d.jpg",
    [
        "Industrial Transition Roadmap",
        "3D Stereoscopic Cameras (OAK-D / Intel RealSense): True depth point clouds.",
        "Thermal FLIR Cores: Zero-visibility tracking through heavy smoke and teargas.",
        "Meshtastic LoRaWAN Mesh: 50+ node campus-wide deployment across square kilometers.",
        "Edge TPU Acceleration (Hailo-8 / Google Coral): 60 FPS under 5 Watts power.",
        "High-Torque Hydraulic Turnstiles: 1,000 kg crowd surge mechanical resistance."
    ],
    EMERALD
)

# --- SLIDE 23: Conclusion Summary ---
slide23 = prs.slides.add_slide(blank_layout)
add_header(slide23, "Summary: Why CPR Wins in High-Stakes Public Safety", "EXECUTIVE CONCLUSION", EMERALD)
concl_card = slide23.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.0))
concl_card.fill.solid()
concl_card.fill.fore_color.rgb = CARD_BG
concl_card.line.color.rgb = EMERALD
concl_card.line.width = Pt(2)
tb_c = slide23.shapes.add_textbox(Inches(1.2), Inches(1.9), Inches(10.9), Inches(4.4))
tf_c = tb_c.text_frame
tf_c.word_wrap = True
concl_points = [
    "REAL-TIME DETERMINISM: Detects, indexes, and mitigates bottlenecks in < 3.5 seconds.",
    "TRUE ZERO-SINGLE-POINT-OF-FAILURE: Dual-tier vision + 24GHz mmWave radar fallback.",
    "DISASTER RESILIENT: Sub-GHz 433MHz LoRa acts completely off-grid during cellular blackouts.",
    "FAIL-OPEN SAFETY: Proactive 45° inflow metering with mechanical fail-open protection.",
    "RADICAL AFFORDABILITY: Built at < $25 BOM for rapid municipal and pilgrimage deployment."
]
for i, cp in enumerate(concl_points):
    p = tf_c.paragraphs[0] if i == 0 else tf_c.add_paragraph()
    p.text = "✔  " + cp
    p.font.size = Pt(14.5)
    p.font.bold = True
    p.font.color.rgb = WHITE if i > 0 else EMERALD
    p.space_after = Pt(16)

out_pptx = "C:/Users/subha/Downloads/CPR_Master_Presentation_Deck.pptx"
prs.save(out_pptx)
print(f"Presentation successfully saved to: {out_pptx}")
