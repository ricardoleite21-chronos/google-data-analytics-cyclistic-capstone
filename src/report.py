"""Build a portable reporting bundle from SQL mart CSVs."""
import argparse
import csv
import html
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, FuncFormatter

COLORS = {"casual": "#C4672C", "member": "#147C82"}
LABELS = {"casual": "Casual", "member": "Assinante"}
DAYS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def plot(rows, key, label, title, subtitle, file, kind="line", ordered=None):
    keys = ordered or sorted({r[key] for r in rows})
    values = {(r[key], r["rider_type"]): int(r["trips"]) for r in rows}
    fig, ax = plt.subplots(figsize=(9, 4.35), layout="constrained")
    fig.patch.set_facecolor("#ffffff")
    x = list(range(len(keys)))
    for i, group in enumerate(COLORS):
        y = [values.get((k, group), 0) for k in keys]
        if kind == "bar":
            ax.bar([n + (i - .5) * .34 for n in x], y, width=.34,
                   color=COLORS[group], label=LABELS[group])
        else:
            ax.plot(x, y, marker="o", markersize=4, lw=2.2,
                    color=COLORS[group], label=LABELS[group])
    ax.set_xticks(x, label(keys), rotation=0)
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda n, _: f"{int(n):,}".replace(",", ".")))
    ax.set_ylabel("Viagens")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y", alpha=.17)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, -.13), ncol=2)
    fig.suptitle(title, x=.08, ha="left", fontsize=17, fontweight="bold", color="#183C47")
    ax.set_title(subtitle, loc="left", fontsize=9, color="#526A73", pad=12)
    fig.savefig(file, dpi=150, bbox_inches="tight")
    plt.close(fig)


def build(source: Path, out: Path):
    quality = json.loads((source / "quality.json").read_text())
    mode = "DADOS SINTÉTICOS • DEMONSTRAÇÃO" if quality["synthetic"] else "DIVVY • VIAGENS DE 2023"
    out.mkdir(parents=True, exist_ok=True)
    summary = read_rows(source / "01_rider_summary.csv")
    monthly = read_rows(source / "02_monthly.csv")
    weekday = read_rows(source / "03_weekday.csv")
    hourly = read_rows(source / "04_hourly.csv")
    mix = read_rows(source / "05_bike_mix.csv")
    weekend = read_rows(source / "06_weekend.csv")
    # Zero-fill categories for display only; SQL preserves observed groups.
    plot(monthly, "month", lambda ks: [k[5:] for k in ks],
         "Sazonalidade das viagens", mode, out / "monthly.png",
         ordered=[f"2023-{m:02}" for m in range(1, 13)])
    plot(weekday, "weekday", lambda ks: [DAYS[int(k) - 1] for k in ks],
         "Uso por dia da semana", mode, out / "weekday.png", "bar",
         [str(i) for i in range(1, 8)])
    plot(hourly, "hour", lambda ks: [k.zfill(2) for k in ks],
         "Uso por horário de início", mode, out / "hourly.png",
         ordered=[str(i) for i in range(24)])
    trips = sum(int(r["trips"]) for r in summary)
    rejected = quality["rejected"]
    accepted = quality["counts"]["accepted"]
    total_seconds = sum(float(r["total_seconds"]) for r in summary)
    assert trips == accepted
    assert sum(int(r["trips"]) for r in monthly) == trips
    assert sum(int(r["trips"]) for r in weekday) == trips
    assert sum(int(r["trips"]) for r in hourly) == trips
    assert sum(int(r["trips"]) for r in mix) == trips
    assert sum(int(r["trips"]) for r in weekend) == trips
    fmt = lambda n: f"{n:,}".replace(",", ".")
    def dec(n):
        return f"{n:.1f}".replace(".", ",")
    rows = "".join("<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in
        (LABELS.get(r["rider_type"], r["rider_type"]), fmt(int(r["trips"])),
         dec(float(r["trip_share_pct"])) + "%", dec(float(r["avg_minutes"])))) + "</tr>" for r in summary)
    quality_rows = "".join(f"<tr><td>{html.escape(k)}</td><td>{fmt(v)}</td></tr>"
                           for k, v in quality["counts"].items())
    note = ("Os padrões abaixo foram definidos pelo gerador sintético. Não são evidência sobre Chicago."
            if quality["synthetic"] else
            "Resultados descritivos do recorte validado. Não demonstram causalidade ou conversão.")
    page = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cyclistic | Relatório analítico</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#edf3f4;font:15px/1.5 system-ui, sans-serif;color:#183c47}}
main{{max-width:1140px;margin:auto;padding:30px 22px 48px}}header{{background:#123d47;color:white;padding:32px;border-radius:16px}}
h1{{font-size:clamp(24px,4vw,42px);margin:8px 0}}h2{{margin:0 0 12px;font-size:22px}}p{{margin:8px 0}}
.status{{color:#fbdab4;font-weight:700;letter-spacing:.04em}}.grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:18px 0}}
.card,section{{background:#fff;border:1px solid #d8e4e6;border-radius:13px;padding:18px}}.card strong{{display:block;font-size:32px;color:#176d73;font-variant-numeric:tabular-nums}}
section{{margin:14px 0}}.charts{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}figure{{margin:0}}img{{display:block;width:100%;height:auto}}.wide{{grid-column:1/-1}}
table{{width:100%;border-collapse:collapse;text-align:left}}th,td{{padding:10px;border-bottom:1px solid #dee7e9;text-align:right}}th:first-child,td:first-child{{text-align:left}}th{{background:#eaf2f2}}
footer{{color:#526a73;margin-top:22px}}a{{color:#136b72}}.notice{{background:#fff5e8;color:#704516;padding:12px 16px;border-radius:10px}}
@media(max-width:700px){{.grid,.charts{{grid-template-columns:1fr}}main{{padding:12px}}header{{padding:20px}}.wide{{grid-column:auto}}table{{font-size:13px}}}}
</style></head><body><main><header><div class="status">{mode}</div><h1>Cyclistic Bike-Share Analytics</h1>
<p>Comparativo de viagens entre usuários casuais e assinantes anuais · Ano de referência: 2023</p></header>
<div class="grid"><div class="card">Viagens válidas<strong>{fmt(trips)}</strong></div><div class="card">Duração média ponderada<strong>{dec(total_seconds / trips / 60)} min</strong></div>
<div class="card">Aproveitamento dos registros<strong>{dec(100 * accepted / quality["counts"]["input"])}%</strong></div></div>
<p class="notice">{note} Cada registro é uma viagem, não uma pessoa.</p>
<section><h2>Comparação de categorias</h2><table><thead><tr><th>Categoria</th><th>Viagens</th><th>Participação</th><th>Média (min)</th></tr></thead><tbody>{rows}</tbody></table></section>
<section class="charts"><figure class="wide"><img alt="Série mensal de viagens por categoria" src="monthly.png"></figure>
<figure><img alt="Viagens distribuídas pelos sete dias da semana" src="weekday.png"></figure>
<figure><img alt="Viagens por hora de início" src="hourly.png"></figure></section>
<section><h2>Qualidade dos dados</h2><p>{fmt(rejected)} registros rejeitados. {fmt(quality["missing_station_accepted"])} viagens válidas sem estação inicial ou final.</p>
<table><thead><tr><th>Controle</th><th>Registros</th></tr></thead><tbody>{quality_rows}</tbody></table></section>
<section><h2>Próximos passos para o negócio</h2><ul><li>Validar volume e participação por categoria e período.</li><li>Investigar hipóteses de campanhas por hora e dia, sem inferir motivação a partir das viagens.</li><li>Medir conversão em teste controlado com dados agregados de marketing independentes.</li></ul></section>
<footer>Ricardo Oliveira Junqueira Leite · Portfólio educacional independente · <a href="https://divvybikes.com/system-data">Fonte oficial para execução real</a></footer></main></body></html>"""
    (out / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, default=Path("outputs/demo"))
    p.add_argument("--out", type=Path, default=Path("outputs/demo/dashboard"))
    a = p.parse_args()
    build(a.source, a.out)
