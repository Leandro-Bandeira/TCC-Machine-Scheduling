"""
Gera gráficos comparativos entre a meta-heurística ILS e o modelo exato (MIP)
a partir de `data/heuristic_vs_mip.csv`.

Gráficos gerados (em PDF vetorial para LaTeX/Beamer e PNG 300 DPI):
1. `data/ils_vs_mip_taxa_igualdade.{pdf,png}`:
   2 barras (Média da FO ILS e Melhor Solução FO ILS) — taxa de igualdade dentro de 1e-6.
2. `data/ils_vs_mip_tempo_escalabilidade.{pdf,png}`:
   Dispersão Tempo (s) vs Número de jobs (n) para todas as instâncias.

Uso:
    .venv/bin/python3 -m src.analysis.plot_ils_vs_mip
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CSV_PATH = BASE_DIR / "data" / "heuristic_vs_mip.csv"
BASELINE_CSV_PATH = BASE_DIR / "Case_AFM-main" / "baseline_vs_heuristic.csv"
OUT_DIR = BASE_DIR / "data"

TOL_LABEL = "1e-6"

# Paleta consistente com os demais gráficos do TCC (ganho_setup.pdf)
COLOR_MEAN_ILS = "#EF553B"   # Coral — Média da FO ILS
COLOR_BEST_ILS = "#00CC96"   # Verde esmeralda — Melhor Solução FO ILS / ILS no tempo
COLOR_MIP = "#3B82F6"        # Azul royal — Modelo (MIP)

LABEL_MEAN_ILS = "Média da FO\nMeta-heurística"
LABEL_BEST_ILS = "Melhor Solução\nMeta-heurística"


def fmt_br(value: float, decimals: int = 2) -> str:
    """Formata número no padrão brasileiro (ex: 2588.08 -> '2.588,08')."""
    formatted = f"{value:,.{decimals}f}"
    return formatted.replace(",", "_").replace(".", ",").replace("_", ".")


def configure_style() -> None:
    """Configura estilo visual limpo compatível com slides Beamer e LaTeX."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
            "axes.edgecolor": "#64748B",
            "axes.linewidth": 0.9,
            "xtick.color": "#1E293B",
            "ytick.color": "#334155",
            "text.color": "#1E293B",
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


def style_axes(ax: plt.Axes) -> None:
    """Aplica fundo cinza suave, grade horizontal discreta e remove bordas desnecessárias."""
    ax.set_facecolor("#F7F9FB")
    ax.yaxis.grid(True, linestyle="-", linewidth=0.7, color="#E2E8F0", zorder=0)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=0, pad=8)


def save_fig(fig: plt.Figure, stem: str) -> list[Path]:
    """Salva o gráfico em PDF vetorial (LaTeX) e PNG 300 DPI."""
    saved: list[Path] = []
    for ext in ("pdf", "png"):
        out_path = OUT_DIR / f"{stem}.{ext}"
        fig.savefig(out_path, dpi=300, bbox_inches="tight")
        saved.append(out_path)
    plt.close(fig)
    return saved


def plot_taxa_igualdade() -> list[Path]:
    """Gráfico 1: 2 barras (Média da FO ILS e Melhor Solução FO ILS) — valores reportados no TCC."""
    labels = [LABEL_MEAN_ILS, LABEL_BEST_ILS]
    values = [92.30, 96.52]
    colors = [COLOR_MEAN_ILS, COLOR_BEST_ILS]

    fig, ax = plt.subplots(figsize=(6.8, 4.6))
    style_axes(ax)

    x = np.arange(len(labels))
    bars = ax.bar(x, values, width=0.44, color=colors, zorder=3)

    ax.set_ylim(0, 112)
    ax.set_yticks(range(0, 101, 20))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v)}%"))

    for bar, val, col in zip(bars, values, colors):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            val + 2.2,
            f"{fmt_br(val, 2)}%",
            ha="center",
            va="bottom",
            fontsize=12.5,
            fontweight="bold",
            color=col,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=11, fontweight="bold")
    ax.set_ylabel("Instâncias Dentro da Tolerância (%)", fontsize=10.5, fontweight="bold", labelpad=10)

    fig.tight_layout()
    return save_fig(fig, "ils_vs_mip_taxa_igualdade")


def plot_tempo_escalabilidade(df: pd.DataFrame) -> list[Path]:
    """Gráfico 2: Dispersão Tempo (s) vs Número de jobs (n) — escalabilidade."""
    fig, ax = plt.subplots(figsize=(9.0, 5.0))
    style_axes(ax)
    ax.xaxis.grid(True, linestyle="-", linewidth=0.5, color="#E2E8F0", zorder=0)

    ax.scatter(
        df["count_jobs"],
        df["mip_time_seconds"],
        color=COLOR_MIP,
        alpha=0.72,
        s=34,
        edgecolors="white",
        linewidths=0.4,
        label="Modelo",
        zorder=3,
    )
    ax.scatter(
        df["count_jobs"],
        df["mean_heuristic_time_seconds"],
        color=COLOR_BEST_ILS,
        alpha=0.80,
        s=34,
        edgecolors="white",
        linewidths=0.4,
        label="Meta-heurística (tempo médio)",
        zorder=4,
    )

    # Linhas de referência: limite de tempo do MIP (3.600 s) e tempo máximo da heurística (ILS)
    max_ils = float(df["mean_heuristic_time_seconds"].max())
    ax.axhline(3600, color="#EF553B", linestyle="--", linewidth=1.2, zorder=2)
    ax.axhline(max_ils, color="#EF553B", linestyle="--", linewidth=1.2, zorder=2)

    ax.set_yscale("log")
    ax.set_ylim(1e-4, 15000)
    yticks = [1e-3, 1e-2, 1e-1, 1, 10, max_ils, 100, 1000, 3600]
    ax.set_yticks(yticks)
    ax.yaxis.set_minor_locator(plt.NullLocator())
    ax.tick_params(axis="y", which="both", length=0)
    ax.yaxis.set_major_formatter(
        plt.FuncFormatter(
            lambda v, _: "0,001 s"
            if v == 1e-3
            else (
                "0,01 s"
                if v == 1e-2
                else (
                    "0,1 s"
                    if v == 1e-1
                    else (f"{fmt_br(v, 2)} s" if abs(v - max_ils) < 1e-9 else f"{fmt_br(v, 0)} s")
                )
            )
        )
    )
    for tick_val, tick_label in zip(yticks, ax.get_yticklabels()):
        if abs(tick_val - max_ils) < 1e-9:
            tick_label.set_color("#EF553B")
            tick_label.set_fontweight("bold")

    ax.set_xlabel("Número de Jobs da Instância (n)", fontsize=10.5, fontweight="bold", labelpad=8)
    ax.set_ylabel("Tempo de Execução (s)", fontsize=10.5, fontweight="bold", labelpad=10)
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.09),
        ncol=2,
        frameon=False,
        fontsize=10,
        markerscale=1.3,
    )

    fig.tight_layout()
    return save_fig(fig, "ils_vs_mip_tempo_escalabilidade")


def plot_baseline_vs_heuristic(df: pd.DataFrame) -> list[Path]:
    """Gráfico 3: Dispersão FO da Meta-heurística vs FO do Planejamento Real (log-log)."""
    tol = 1e-6
    x_vals = df["real_solution_fo"]
    y_vals = df["mean_heuristic_fo"]

    improved = (y_vals - x_vals) < -tol
    tied = ~improved

    pct_improved = improved.mean() * 100.0
    pct_tied = tied.mean() * 100.0

    fig, ax = plt.subplots(figsize=(8.2, 5.4))
    style_axes(ax)
    ax.xaxis.grid(True, linestyle="-", linewidth=0.5, color="#E2E8F0", zorder=0)

    lo, hi = 2e-2, 1e7

    # Destaque suave da região onde a meta-heurística obtém menor (melhor) FO
    ax.fill_between([lo, hi], [lo, hi], lo, color=COLOR_BEST_ILS, alpha=0.05, zorder=1)

    # Linha de igualdade (y = x)
    ax.plot([lo, hi], [lo, hi], color="#EF553B", linestyle="--", linewidth=1.2, zorder=2)

    ax.scatter(
        x_vals[improved],
        y_vals[improved],
        color=COLOR_BEST_ILS,
        alpha=0.80,
        s=34,
        edgecolors="white",
        linewidths=0.4,
        label=f"Meta-heurística melhor ({fmt_br(pct_improved, 1)}%)",
        zorder=3,
    )
    ax.scatter(
        x_vals[tied],
        y_vals[tied],
        color="#7C3AED",
        marker="D",
        alpha=0.95,
        s=42,
        edgecolors="white",
        linewidths=0.7,
        label=f"Igualdade ({fmt_br(pct_tied, 1)}%)",
        zorder=5,
    )

    ticks = [1e-1, 1, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6]
    tick_labels = ["0,1", "1", "10", "10²", "10³", "10⁴", "10⁵", "10⁶"]

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.set_xticklabels(tick_labels)
    ax.set_yticklabels(tick_labels)
    ax.xaxis.set_minor_locator(plt.NullLocator())
    ax.yaxis.set_minor_locator(plt.NullLocator())
    ax.tick_params(axis="both", which="both", length=0)

    ax.set_xlabel("Valor da FO — Planejamento Real", fontsize=10.5, fontweight="bold", labelpad=8)
    ax.set_ylabel("Média da FO — Meta-heurística", fontsize=10.5, fontweight="bold", labelpad=10)
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.09),
        ncol=2,
        frameon=False,
        fontsize=10,
        markerscale=1.3,
    )

    fig.tight_layout()
    return save_fig(fig, "ils_vs_baseline_fo")


def plot_mip_worse_instances(df: pd.DataFrame) -> list[Path]:
    """Gráfico 4: Diferença percentual da FO nas instâncias em que a meta-heurística foi pior que o modelo."""
    tol = 1e-6
    worse = df[(df["mean_heuristic_fo"] - df["mip_fo"]) > tol].copy()
    worse["gap_pct"] = (worse["mean_heuristic_fo"] - worse["mip_fo"]) / worse["mip_fo"] * 100.0
    worse = worse.sort_values("gap_pct", ascending=True).reset_index(drop=True)

    n_worse = len(worse)
    labels = [f"#{n_worse - i}" for i in range(n_worse)]
    values = worse["gap_pct"].to_numpy()

    fig, ax = plt.subplots(figsize=(8.2, 6.2))
    ax.set_facecolor("#F7F9FB")
    ax.xaxis.grid(True, linestyle="-", linewidth=0.7, color="#E2E8F0", zorder=0)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="both", length=0)

    y = np.arange(len(labels))
    bars = ax.barh(y, values, height=0.66, color=COLOR_MEAN_ILS, zorder=3)

    mean_gap = float(values.mean())
    ax.axvline(mean_gap, color=COLOR_MIP, linestyle="--", linewidth=1.3, zorder=2)

    ax.set_xlim(0, 11.8)
    ax.set_xticks(range(0, 11, 2))
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v)}%"))

    for bar, val in zip(bars, values):
        text = f"{fmt_br(val, 2)}%" if val >= 0.01 else "< 0,01%"
        ax.text(
            val + 0.14,
            bar.get_y() + bar.get_height() / 2.0,
            text,
            ha="left",
            va="center",
            fontsize=8.8,
            fontweight="bold" if val >= 0.01 else "normal",
            color=COLOR_MEAN_ILS if val >= 0.01 else "#64748B",
            bbox=dict(facecolor="#F7F9FB", edgecolor="none", pad=1.2) if val < 1.0 else None,
            zorder=4,
        )

    ax.annotate(
        f"Desvio relativo médio: {fmt_br(mean_gap, 2)}%",
        xy=(mean_gap, 9.5),
        xytext=(2.3, 9.5),
        ha="left",
        va="center",
        fontsize=10.2,
        fontweight="bold",
        color=COLOR_MIP,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor=COLOR_MIP, linewidth=1.0),
        arrowprops=dict(arrowstyle="->", color=COLOR_MIP, lw=1.3),
        zorder=5,
    )

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.2, fontweight="bold")
    ax.set_ylabel("Instância", fontsize=10.5, fontweight="bold", labelpad=8)
    ax.set_xlabel("Desvio Relativo da Média da FO em Relação ao Modelo (%)", fontsize=10.5, fontweight="bold", labelpad=8)

    fig.tight_layout()
    return save_fig(fig, "ils_vs_mip_gap_piores")


def plot_ganho_setup() -> list[Path]:
    """Gráfico 5: Tempo gasto em setup por mês — Solução Real vs Meta-heurística."""
    months = [
        "2025-09", "2025-10", "2025-11", "2025-12", "2026-01",
        "2026-02", "2026-03", "2026-04", "2026-05", "2026-06", "2026-07",
    ]
    real_vals = [8.2, 52.5, 99.9, 55.8, 95.1, 112.8, 96.1, 35.0, 59.8, 48.5, 4.8]
    heur_vals = [5.2, 34.4, 49.5, 40.1, 76.0, 103.3, 80.0, 22.1, 60.2, 43.0, 5.2]

    fig, ax = plt.subplots(figsize=(9.6, 5.0))
    style_axes(ax)

    x = np.arange(len(months))
    width = 0.36
    gap = 0.02

    bars_real = ax.bar(
        x - width / 2 - gap, real_vals, width, label="Solução Real", color=COLOR_MEAN_ILS, zorder=3
    )
    bars_heur = ax.bar(
        x + width / 2 + gap, heur_vals, width, label="Meta-heurística", color=COLOR_BEST_ILS, zorder=3
    )

    ax.set_ylim(0, 126)
    ax.set_yticks(range(0, 121, 20))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v)}h"))

    for bar, val in zip(bars_real, real_vals):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            val + 1.8,
            fmt_br(val, 1),
            ha="center",
            va="bottom",
            fontsize=8.0,
            fontweight="bold",
            color=COLOR_MEAN_ILS,
        )

    for bar, val in zip(bars_heur, heur_vals):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            val + 1.8,
            fmt_br(val, 1),
            ha="center",
            va="bottom",
            fontsize=8.0,
            fontweight="bold",
            color="#059669",
        )

    ax.set_xticks(x)
    ax.set_xticklabels(months, fontsize=9.0)
    ax.set_xlabel("Período (Mês)", fontsize=10.5, fontweight="bold", labelpad=8)
    ax.set_ylabel("Tempo gasto em setup no mês (horas)", fontsize=10.5, fontweight="bold", labelpad=10)
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.09),
        ncol=2,
        frameon=False,
        fontsize=10,
    )

    fig.tight_layout()
    return save_fig(fig, "ganho_setup")


def plot_gargalo_operacional() -> list[Path]:
    """Gráfico 6: Jobs não produzidos (acumulado) — Solução Real vs Meta-heurística."""
    months = [
        "2025-09", "2025-10", "2025-11", "2025-12", "2026-01",
        "2026-02", "2026-03", "2026-04", "2026-05", "2026-06", "2026-07",
    ]
    real_vals = [25, 63, 194, 387, 618, 959, 1171, 1212, 1371, 1426, 1460]
    heur_vals = [0, 10, 21, 81, 101, 184, 236, 246, 261, 269, 303]

    fig, ax = plt.subplots(figsize=(9.6, 5.0))
    style_axes(ax)
    ax.xaxis.grid(True, linestyle="-", linewidth=0.5, color="#E2E8F0", zorder=0)

    x = np.arange(len(months))

    ax.plot(
        x, real_vals, color=COLOR_MEAN_ILS, linewidth=2.4, marker="o", markersize=6.5,
        markeredgecolor="white", markeredgewidth=1.0, label="Solução Real", zorder=4,
    )
    ax.plot(
        x, heur_vals, color=COLOR_BEST_ILS, linewidth=2.4, marker="o", markersize=6.5,
        markeredgecolor="white", markeredgewidth=1.0, label="Meta-heurística", zorder=4,
    )

    ax.set_ylim(0, 1650)
    ax.set_yticks(range(0, 1601, 200))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: fmt_br(v, 0)))

    for xi, val in zip(x, real_vals):
        ax.text(
            xi,
            val + 42,
            fmt_br(val, 0),
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color=COLOR_MEAN_ILS,
        )

    for xi, val in zip(x, heur_vals):
        # Para 2025-09 (0) e 2025-10 (10), desloca ligeiramente acima/direita para evitar sobreposição
        y_off = 32 if xi >= 2 else 22
        x_off = 0.14 if xi < 2 else 0.0
        ha = "left" if xi < 2 else "center"
        ax.text(
            xi + x_off,
            val + y_off,
            fmt_br(val, 0),
            ha=ha,
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color="#059669",
        )

    ax.set_xticks(x)
    ax.set_xticklabels(months, fontsize=9.0)
    ax.set_xlabel("Período (Mês)", fontsize=10.5, fontweight="bold", labelpad=8)
    ax.set_ylabel("Jobs não produzidos (acumulado)", fontsize=10.5, fontweight="bold", labelpad=10)
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.09),
        ncol=2,
        frameon=False,
        fontsize=10,
    )

    fig.tight_layout()
    return save_fig(fig, "gargalo_operacional")


def main() -> None:
    configure_style()
    df = pd.read_csv(CSV_PATH)
    df_baseline = pd.read_csv(BASELINE_CSV_PATH)

    files: list[Path] = []
    files.extend(plot_taxa_igualdade())
    files.extend(plot_tempo_escalabilidade(df))
    files.extend(plot_baseline_vs_heuristic(df_baseline))
    files.extend(plot_mip_worse_instances(df))
    files.extend(plot_ganho_setup())
    files.extend(plot_gargalo_operacional())

    print("Gráficos gerados:")
    for path in files:
        print(f"  - {path}")


if __name__ == "__main__":
    main()
