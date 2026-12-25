"""
Modul Visualisasi Grafik Sistem Fuzzy Mamdani
=============================================
Menghasilkan grafik Matplotlib yang jelas dan siap dipakai di:
  - Aplikasi Web Streamlit
  - Google Colab / Jupyter Notebook
  - Dokumen Laporan (Word/PDF) dan Slide Presentasi
"""

from __future__ import annotations
from typing import Dict, Optional
import numpy as np
import matplotlib.pyplot as plt

from src.fuzzy_mamdani import (
    FRP_PARAMS,
    CONF_PARAMS,
    RISIKO_PARAMS,
    _eval_mf,
)


WARNA_LABEL = {
    "Rendah": "#16A34A",
    "Sedang": "#F59E0B",
    "Tinggi": "#DC2626",
}


def plot_semua_fungsi_keanggotaan(
    frp_val: Optional[float] = None,
    conf_val: Optional[float] = None,
    skor_val: Optional[float] = None,
) -> plt.Figure:
    """
    Membuat gambar 3 panel berdampingan:
      1. Fungsi Keanggotaan Input FRP (0 - 100 MW)
      2. Fungsi Keanggotaan Input Confidence (0 - 100%)
      3. Fungsi Keanggotaan Output Tingkat Risiko (0 - 100)
    """
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2), dpi=140)
    fig.patch.set_facecolor("white")

    # Panel 1: FRP
    x_frp = np.linspace(0, 100, 300)
    for label, (jenis, params) in FRP_PARAMS.items():
        y = _eval_mf(x_frp, jenis, params)
        axes[0].plot(x_frp, y, label=label, color=WARNA_LABEL[label], linewidth=2.2)
    if frp_val is not None:
        frp_plot = min(frp_val, 100.0)
        axes[0].axvline(frp_plot, color="#1D4ED8", linestyle="--", linewidth=1.8, label=f"Input ({frp_val:.1f} MW)")
    axes[0].set_title("Input 1: FRP (Fire Radiative Power)", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("FRP (MW)")
    axes[0].set_ylabel("Derajat Keanggotaan (μ)")
    axes[0].set_ylim(-0.05, 1.12)
    axes[0].grid(True, linestyle=":", alpha=0.6)
    axes[0].legend(loc="best", fontsize=8.5)

    # Panel 2: Confidence
    x_conf = np.linspace(0, 100, 300)
    for label, (jenis, params) in CONF_PARAMS.items():
        y = _eval_mf(x_conf, jenis, params)
        axes[1].plot(x_conf, y, label=label, color=WARNA_LABEL[label], linewidth=2.2)
    if conf_val is not None:
        axes[1].axvline(conf_val, color="#1D4ED8", linestyle="--", linewidth=1.8, label=f"Input ({conf_val:.1f}%)")
    axes[1].set_title("Input 2: Confidence (Kepercayaan)", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("Confidence (%)")
    axes[1].set_ylabel("Derajat Keanggotaan (μ)")
    axes[1].set_ylim(-0.05, 1.12)
    axes[1].grid(True, linestyle=":", alpha=0.6)
    axes[1].legend(loc="best", fontsize=8.5)

    # Panel 3: Output Tingkat Risiko
    x_out = np.linspace(0, 100, 300)
    for label, (jenis, params) in RISIKO_PARAMS.items():
        y = _eval_mf(x_out, jenis, params)
        axes[2].plot(x_out, y, label=label, color=WARNA_LABEL[label], linewidth=2.2)
    if skor_val is not None:
        axes[2].axvline(skor_val, color="#7C3AED", linestyle="--", linewidth=2.0, label=f"Centroid ({skor_val:.2f})")
    axes[2].set_title("Output: Tingkat Risiko Kebakaran", fontsize=11, fontweight="bold")
    axes[2].set_xlabel("Skor Risiko (0 - 100)")
    axes[2].set_ylabel("Derajat Keanggotaan (μ)")
    axes[2].set_ylim(-0.05, 1.12)
    axes[2].grid(True, linestyle=":", alpha=0.6)
    axes[2].legend(loc="best", fontsize=8.5)

    plt.tight_layout()
    return fig


def plot_defuzzifikasi_mamdani(hasil: Dict) -> plt.Figure:
    """
    Memvisualisasikan kurva output asli, hasil pemotongan (clipping) tiap kategori,
    area agregasi gabungan (arsiran abu-abu/biru), dan garis vertikal titik Centroid.
    """
    x_grid = hasil["x_grid"]
    mu_agregasi = hasil["mu_agregasi"]
    alpha_output = hasil["alpha_output"]
    skor = hasil["skor_risiko"]
    kategori = hasil["kategori"]

    fig, ax = plt.subplots(figsize=(8.8, 4.3), dpi=140)
    fig.patch.set_facecolor("white")

    # Garis kurva output penuh (putus-putus halus)
    for label, (jenis, params) in RISIKO_PARAMS.items():
        mu_asli = _eval_mf(x_grid, jenis, params)
        ax.plot(
            x_grid,
            mu_asli,
            color=WARNA_LABEL[label],
            linestyle="--",
            linewidth=1.5,
            alpha=0.75,
            label=f"MF {label} (α = {alpha_output[label]:.2f})",
        )

    # Area arsiran hasil agregasi Mamdani (OR = max)
    ax.fill_between(
        x_grid,
        0,
        mu_agregasi,
        color="#2563EB",
        alpha=0.28,
        label="Area Agregasi (Clipping + OR)",
    )
    ax.plot(x_grid, mu_agregasi, color="#1E3A8A", linewidth=2.3)

    # Garis titik Centroid (Center of Gravity)
    ax.axvline(
        skor,
        color="#DC2626",
        linestyle="-",
        linewidth=2.4,
        label=f"Centroid = {skor:.2f} (Risiko {kategori})",
    )
    ax.scatter([skor], [0.02], color="#DC2626", s=70, zorder=5)

    ax.set_title(
        f"Agregasi & Defuzzifikasi Centroid Mamdani | FRP={hasil['frp']:.1f} MW, Confidence={hasil['confidence']:.1f}%",
        fontsize=11,
        fontweight="bold",
    )
    ax.set_xlabel("Skor Tingkat Risiko (0 - 100)")
    ax.set_ylabel("Derajat Keanggotaan (μ)")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1.12)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="upper right", fontsize=8.5, framealpha=0.92)

    plt.tight_layout()
    return fig
