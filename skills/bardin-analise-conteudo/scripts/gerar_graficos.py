#!/usr/bin/env python3
"""
Gerador de gráficos acadêmicos (SVG + HTML interativo offline + PNG opcional)
para a Fase 3 (Tratamento dos Resultados) da Análise de Conteúdo de Bardin.

Não requer dependências externas (usa apenas a biblioteca padrão do Python 3).
Se `--png` for informado e `matplotlib` estiver instalado, também exporta PNGs.

Formato esperado do JSON de entrada:
{
  "titulo": "Título da Pesquisa",
  "objetivo_geral": "Objetivo geral...",
  "participantes": ["E1", "E2", "E3"],
  "categorias": [
    {
      "codigo": "C1",
      "nome": "Nome da Categoria",
      "definicao": "Definição operacional...",
      "objetivo": "OE1",
      "subcategorias": [
        {"nome": "Subcategoria 1.1", "frequencia": 5}
      ],
      "por_participante": {"E1": 3, "E2": 2, "E3": 0},
      "verbatims": [
        {"participante": "E1", "trecho": "Fala literal...", "subcategoria": "Subcategoria 1.1"}
      ]
    }
  ]
}
"""

import argparse
import html
import json
import os
import sys
from typing import Any, Dict, List


PALETTE = [
    "#1D4ED8",  # azul acadêmico
    "#0F766E",  # verde petróleo
    "#B45309",  # âmbar escuro
    "#6D28D9",  # roxo
    "#BE123C",  # carmim
    "#0369A1",  # azul ciano
    "#4D7C0F",  # oliva
    "#9A3412",  # terracota
    "#4338CA",  # índigo
    "#334155",  # ardósia
]


def truncate(text: str, max_len: int) -> str:
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rstrip() + "…"


def esc(text: Any) -> str:
    return html.escape(str(text), quote=True)


def normalize_data(raw: Dict[str, Any]) -> Dict[str, Any]:
    participantes: List[str] = list(raw.get("participantes", []))
    categorias_raw: List[Dict[str, Any]] = list(raw.get("categorias", []))

    if not participantes:
        seen = []
        for cat in categorias_raw:
            for p in cat.get("por_participante", {}).keys():
                if p not in seen:
                    seen.append(p)
        participantes = seen

    categorias = []
    total_urs = 0
    for idx, cat in enumerate(categorias_raw):
        por_p = {p: int(cat.get("por_participante", {}).get(p, 0)) for p in participantes}
        freq = cat.get("frequencia")
        if freq is None:
            freq = sum(por_p.values())
            if freq == 0 and cat.get("subcategorias"):
                freq = sum(int(s.get("frequencia", 0)) for s in cat["subcategorias"])
        freq = int(freq)
        total_urs += freq

        n_part = sum(1 for v in por_p.values() if v > 0)
        categorias.append(
            {
                "codigo": cat.get("codigo", f"C{idx + 1}"),
                "nome": cat.get("nome", f"Categoria {idx + 1}"),
                "definicao": cat.get("definicao", ""),
                "objetivo": cat.get("objetivo", ""),
                "frequencia": freq,
                "participantes_count": n_part,
                "por_participante": por_p,
                "subcategorias": cat.get("subcategorias", []),
                "verbatims": cat.get("verbatims", []),
                "cor": PALETTE[idx % len(PALETTE)],
            }
        )

    total_p = len(participantes)
    for cat in categorias:
        cat["pct_urs"] = (cat["frequencia"] / total_urs * 100.0) if total_urs > 0 else 0.0
        cat["pct_part"] = (cat["participantes_count"] / total_p * 100.0) if total_p > 0 else 0.0

    return {
        "titulo": raw.get("titulo", "Análise de Conteúdo (Bardin)"),
        "objetivo_geral": raw.get("objetivo_geral", ""),
        "participantes": participantes,
        "categorias": categorias,
        "total_urs": total_urs,
        "total_participantes": total_p,
    }


def build_horizontal_bar_svg(
    title: str,
    subtitle: str,
    rows: List[Dict[str, Any]],
    max_value: float,
    value_formatter,
) -> str:
    width = 860
    left_margin = 290
    right_margin = 130
    top_margin = 76
    row_height = 42
    bar_height = 24
    bottom_margin = 44
    chart_w = width - left_margin - right_margin
    height = top_margin + max(len(rows), 1) * row_height + bottom_margin

    max_v = max(max_value, 1.0)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif">',
        f'  <rect width="{width}" height="{height}" fill="#FFFFFF" rx="10"/>',
        f'  <text x="28" y="34" font-size="18" font-weight="700" fill="#0F172A">{esc(title)}</text>',
        f'  <text x="28" y="55" font-size="12.5" fill="#475569">{esc(subtitle)}</text>',
    ]

    # Grid lines (0%, 25%, 50%, 75%, 100% of max_v)
    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        gx = left_margin + chart_w * frac
        lines.append(
            f'  <line x1="{gx:.1f}" y1="{top_margin - 8}" x2="{gx:.1f}" y2="{height - bottom_margin}" stroke="#E2E8F0" stroke-width="1"/>'
        )
        tick_val = max_v * frac
        tick_label = f"{tick_val:.0f}" if max_v >= 4 else f"{tick_val:.1f}"
        lines.append(
            f'  <text x="{gx:.1f}" y="{height - bottom_margin + 18}" text-anchor="middle" font-size="11" fill="#64748B">{esc(tick_label)}</text>'
        )

    for i, row in enumerate(rows):
        y = top_margin + i * row_height
        bar_y = y + (row_height - bar_height) / 2
        val = float(row["value"])
        bar_w = max(2.0, (val / max_v) * chart_w) if val > 0 else 0.0
        label = truncate(row["label"], 36)
        lines.append(
            f'  <text x="{left_margin - 12}" y="{bar_y + bar_height / 2 + 4:.1f}" text-anchor="end" font-size="12.5" font-weight="500" fill="#1E293B">{esc(label)}</text>'
        )
        lines.append(
            f'  <rect x="{left_margin}" y="{bar_y:.1f}" width="{chart_w}" height="{bar_height}" rx="5" fill="#F1F5F9"/>'
        )
        if bar_w > 0:
            lines.append(
                f'  <rect x="{left_margin}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_height}" rx="5" fill="{row["color"]}"/>'
            )
        lines.append(
            f'  <text x="{left_margin + bar_w + 8:.1f}" y="{bar_y + bar_height / 2 + 4:.1f}" font-size="12" font-weight="600" fill="#0F172A">{esc(value_formatter(row))}</text>'
        )

    lines.append("</svg>")
    return "\n".join(lines)


def blend_blue(intensity: float) -> str:
    """Interpola branco (#F8FAFC) até azul acadêmico (#1D4ED8)."""
    intensity = max(0.0, min(1.0, intensity))
    r = int(248 + (29 - 248) * intensity)
    g = int(250 + (78 - 250) * intensity)
    b = int(252 + (216 - 252) * intensity)
    return f"#{r:02X}{g:02X}{b:02X}"


def build_heatmap_svg(data: Dict[str, Any]) -> str:
    participantes = data["participantes"]
    categorias = data["categorias"]

    left_margin = 270
    top_margin = 92
    cell_w = max(46, min(72, int(480 / max(len(participantes), 1))))
    cell_h = 38
    right_margin = 84
    bottom_margin = 48

    width = max(560, left_margin + len(participantes) * cell_w + right_margin)
    height = top_margin + max(len(categorias), 1) * cell_h + bottom_margin

    max_cell = 1
    for c in categorias:
        for v in c["por_participante"].values():
            if v > max_cell:
                max_cell = v

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif">',
        f'  <rect width="{width}" height="{height}" fill="#FFFFFF" rx="10"/>',
        f'  <text x="24" y="34" font-size="18" font-weight="700" fill="#0F172A">Matriz Participante × Categoria (Mapa de Calor)</text>',
        f'  <text x="24" y="55" font-size="12.5" fill="#475569">Contagem de Unidades de Registro por entrevistado — {esc(truncate(data["titulo"], 70))}</text>',
    ]

    # Column headers
    for j, p in enumerate(participantes):
        cx = left_margin + j * cell_w + cell_w / 2
        lines.append(
            f'  <text x="{cx:.1f}" y="{top_margin - 12}" text-anchor="middle" font-size="12" font-weight="700" fill="#334155">{esc(p)}</text>'
        )
    total_x = left_margin + len(participantes) * cell_w + 38
    lines.append(
        f'  <text x="{total_x:.1f}" y="{top_margin - 12}" text-anchor="middle" font-size="12" font-weight="700" fill="#0F172A">Total</text>'
    )

    # Rows
    for i, c in enumerate(categorias):
        y = top_margin + i * cell_h
        label = truncate(f'{c["codigo"]} — {c["nome"]}', 34)
        lines.append(
            f'  <text x="{left_margin - 12}" y="{y + cell_h / 2 + 4:.1f}" text-anchor="end" font-size="12" font-weight="500" fill="#1E293B">{esc(label)}</text>'
        )
        for j, p in enumerate(participantes):
            val = c["por_participante"].get(p, 0)
            x = left_margin + j * cell_w
            intensity = (val / max_cell) if val > 0 else 0.0
            fill = blend_blue(0.15 + 0.85 * intensity) if val > 0 else "#F8FAFC"
            text_color = "#FFFFFF" if intensity >= 0.55 else ("#0F172A" if val > 0 else "#94A3B8")
            lines.append(
                f'  <rect x="{x + 2}" y="{y + 2}" width="{cell_w - 4}" height="{cell_h - 4}" rx="5" fill="{fill}" stroke="#E2E8F0" stroke-width="1"/>'
            )
            lines.append(
                f'  <text x="{x + cell_w / 2:.1f}" y="{y + cell_h / 2 + 4:.1f}" text-anchor="middle" font-size="12.5" font-weight="600" fill="{text_color}">{val}</text>'
            )
        lines.append(
            f'  <text x="{total_x:.1f}" y="{y + cell_h / 2 + 4:.1f}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0F172A">{c["frequencia"]}</text>'
        )

    lines.append("</svg>")
    return "\n".join(lines)


def build_html_dashboard(
    data: Dict[str, Any],
    freq_svg: str,
    cov_svg: str,
    heatmap_svg: str,
) -> str:
    cat_cards = []
    for c in data["categorias"]:
        subs_html = ""
        if c["subcategorias"]:
            items = "".join(
                f'<li><strong>{esc(s.get("nome", ""))}</strong>: {int(s.get("frequencia", 0))} UR(s)</li>'
                for s in c["subcategorias"]
            )
            subs_html = f'<div class="subcats"><h4>Subcategorias</h4><ul>{items}</ul></div>'

        verbs_html = ""
        if c["verbatims"]:
            v_items = "".join(
                f'<blockquote>"{esc(v.get("trecho", ""))}"<footer>— {esc(v.get("participante", ""))}'
                + (f' ({esc(v.get("subcategoria", ""))})' if v.get("subcategoria") else "")
                + "</footer></blockquote>"
                for v in c["verbatims"]
            )
            verbs_html = f'<div class="verbatims"><h4>Trechos Representativos (Verbatims)</h4>{v_items}</div>'

        cat_cards.append(
            f"""
            <article class="cat-card" data-search="{esc((c['codigo'] + ' ' + c['nome'] + ' ' + c['definicao'] + ' ' + c['objetivo']).lower())}">
              <div class="cat-header">
                <span class="badge" style="background:{c['cor']}">{esc(c['codigo'])}</span>
                <h3>{esc(c['nome'])}</h3>
                <span class="meta">{c['frequencia']} URs ({c['pct_urs']:.1f}%) · {c['participantes_count']}/{data['total_participantes']} participantes ({c['pct_part']:.0f}%)</span>
              </div>
              {f'<p class="obj"><strong>Objetivo relacionado:</strong> {esc(c["objetivo"])}</p>' if c["objetivo"] else ''}
              {f'<p class="def"><strong>Definição operacional:</strong> {esc(c["definicao"])}</p>' if c["definicao"] else ''}
              {subs_html}
              {verbs_html}
            </article>
            """
        )

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Painel Analítico — {esc(data['titulo'])}</title>
  <style>
    :root {{
      --bg: #F8FAFC;
      --card: #FFFFFF;
      --text: #0F172A;
      --muted: #475569;
      --border: #E2E8F0;
      --accent: #1D4ED8;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 32px 20px 64px;
      background: var(--bg);
      color: var(--text);
      font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      line-height: 1.55;
    }}
    .container {{ max-width: 980px; margin: 0 auto; }}
    header {{ margin-bottom: 24px; }}
    h1 {{ margin: 0 0 8px; font-size: 1.75rem; }}
    .subtitle {{ color: var(--muted); margin: 0; }}
    .kpis {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
      margin: 24px 0;
    }}
    .kpi {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px 18px;
    }}
    .kpi-label {{ font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
    .kpi-value {{ font-size: 1.7rem; font-weight: 700; margin-top: 4px; color: var(--accent); }}
    .panel {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
      margin-bottom: 20px;
      overflow-x: auto;
    }}
    .panel svg {{ max-width: 100%; height: auto; display: block; margin: 0 auto; }}
    .search-bar {{
      width: 100%;
      padding: 10px 14px;
      font-size: 0.95rem;
      border: 1px solid #CBD5E1;
      border-radius: 8px;
      margin: 8px 0 18px;
    }}
    .cat-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
      margin-bottom: 14px;
    }}
    .cat-header {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-bottom: 10px; }}
    .cat-header h3 {{ margin: 0; font-size: 1.15rem; flex: 1; }}
    .badge {{ color: #FFF; font-weight: 700; font-size: 0.8rem; padding: 3px 9px; border-radius: 999px; }}
    .meta {{ font-size: 0.85rem; color: var(--muted); font-weight: 500; }}
    .obj, .def {{ margin: 6px 0; font-size: 0.94rem; }}
    h4 {{ margin: 12px 0 6px; font-size: 0.9rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.03em; }}
    ul {{ margin: 0; padding-left: 20px; }}
    blockquote {{
      margin: 8px 0;
      padding: 10px 14px;
      background: #F8FAFC;
      border-left: 3px solid var(--accent);
      border-radius: 0 8px 8px 0;
      font-style: italic;
    }}
    blockquote footer {{ font-style: normal; font-size: 0.82rem; color: var(--muted); margin-top: 4px; }}
    footer.page-footer {{ text-align: center; color: var(--muted); font-size: 0.82rem; margin-top: 32px; }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>{esc(data['titulo'])}</h1>
      {f'<p class="subtitle"><strong>Objetivo Geral:</strong> {esc(data["objetivo_geral"])}</p>' if data["objetivo_geral"] else '<p class="subtitle">Painel de Tratamento dos Resultados — Análise de Conteúdo (Bardin)</p>'}
    </header>

    <section class="kpis">
      <div class="kpi"><div class="kpi-label">Participantes (Corpus)</div><div class="kpi-value">{data['total_participantes']}</div></div>
      <div class="kpi"><div class="kpi-label">Categorias Validadas</div><div class="kpi-value">{len(data['categorias'])}</div></div>
      <div class="kpi"><div class="kpi-label">Unidades de Registro</div><div class="kpi-value">{data['total_urs']}</div></div>
    </section>

    <section class="panel">{freq_svg}</section>
    <section class="panel">{cov_svg}</section>
    <section class="panel">{heatmap_svg}</section>

    <section>
      <h2>Exploração Detalhada das Categorias</h2>
      <input id="filterInput" class="search-bar" type="search" placeholder="Filtrar por código, categoria, definição ou objetivo..." />
      <div id="cards">
        {"".join(cat_cards)}
      </div>
    </section>

    <footer class="page-footer">
      Gerado com o plugin Guia de Análise de Conteúdo (Bardin) · Painel autônomo offline
    </footer>
  </div>

  <script>
    const input = document.getElementById('filterInput');
    const cards = Array.from(document.querySelectorAll('.cat-card'));
    input.addEventListener('input', () => {{
      const q = input.value.trim().toLowerCase();
      cards.forEach(c => {{
        const hay = c.getAttribute('data-search') || '';
        c.style.display = (!q || hay.includes(q)) ? '' : 'none';
      }});
    }});
  </script>
</body>
</html>
"""


def try_export_png(data: Dict[str, Any], out_dir: str) -> List[str]:
    exported: List[str] = []
    try:
        import matplotlib  # type: ignore

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt  # type: ignore
    except ImportError:
        return exported

    cats = sorted(data["categorias"], key=lambda x: x["frequencia"])
    labels = [truncate(f"{c['codigo']} — {c['nome']}", 38) for c in cats]
    vals = [c["frequencia"] for c in cats]
    colors = [c["cor"] for c in cats]

    fig, ax = plt.subplots(figsize=(9, max(3.5, len(cats) * 0.65)))
    bars = ax.barh(labels, vals, color=colors)
    ax.set_xlabel("Frequência de Unidades de Registro (URs)")
    ax.set_title(f"Frequência por Categoria — {truncate(data['titulo'], 55)}")
    for bar, c in zip(bars, cats):
        ax.text(
            bar.get_width() + max(vals or [1]) * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{c['frequencia']} ({c['pct_urs']:.1f}%)",
            va="center",
            fontsize=9,
        )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    png_path = os.path.join(out_dir, "grafico_frequencia_categorias.png")
    plt.savefig(png_path, dpi=200)
    plt.close(fig)
    exported.append(png_path)
    return exported


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Gera gráficos SVG e painel HTML interativo para Análise de Conteúdo (Bardin)."
    )
    parser.add_argument("--input", required=True, help="Caminho para o arquivo JSON com os dados validados.")
    parser.add_argument("--output-dir", required=True, help="Diretório onde os arquivos gerados serão salvos.")
    parser.add_argument("--png", action="store_true", help="Tenta gerar também versão PNG (requer matplotlib).")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        raw = json.load(f)

    data = normalize_data(raw)
    os.makedirs(args.output_dir, exist_ok=True)

    sorted_freq = sorted(data["categorias"], key=lambda x: x["frequencia"], reverse=True)
    freq_rows = [
        {
            "label": f'{c["codigo"]} — {c["nome"]}',
            "value": c["frequencia"],
            "pct": c["pct_urs"],
            "color": c["cor"],
        }
        for c in sorted_freq
    ]
    max_freq = max((r["value"] for r in freq_rows), default=1)
    freq_svg = build_horizontal_bar_svg(
        title="Frequência de Unidades de Registro por Categoria",
        subtitle=f'Total: {data["total_urs"]} URs em {len(data["categorias"])} categorias — {truncate(data["titulo"], 60)}',
        rows=freq_rows,
        max_value=float(max_freq),
        value_formatter=lambda r: f'{int(r["value"])} ({r["pct"]:.1f}%)',
    )

    sorted_cov = sorted(data["categorias"], key=lambda x: (x["participantes_count"], x["frequencia"]), reverse=True)
    cov_rows = [
        {
            "label": f'{c["codigo"]} — {c["nome"]}',
            "value": c["participantes_count"],
            "total_p": data["total_participantes"],
            "pct": c["pct_part"],
            "color": c["cor"],
        }
        for c in sorted_cov
    ]
    cov_svg = build_horizontal_bar_svg(
        title="Abrangência das Categorias no Corpus (Participantes Distintos)",
        subtitle=f'Quantos dos {data["total_participantes"]} participantes mencionaram cada categoria',
        rows=cov_rows,
        max_value=float(max(data["total_participantes"], 1)),
        value_formatter=lambda r: f'{int(r["value"])}/{r["total_p"]} ({r["pct"]:.0f}%)',
    )

    heatmap_svg = build_heatmap_svg(data)
    dashboard_html = build_html_dashboard(data, freq_svg, cov_svg, heatmap_svg)

    outputs = {
        "grafico_frequencia_categorias.svg": freq_svg,
        "grafico_abrangencia_participantes.svg": cov_svg,
        "grafico_matriz_participantes.svg": heatmap_svg,
        "painel_interativo_bardin.html": dashboard_html,
    }

    written = []
    for fname, content in outputs.items():
        path = os.path.join(args.output_dir, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        written.append(path)

    if args.png:
        pngs = try_export_png(data, args.output_dir)
        written.extend(pngs)

    print(json.dumps({"status": "ok", "files": written}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
