#!/usr/bin/env python3
"""
Advertille News - Build HTML from noticias-data.json
Design: HAZE (glassmorphism + category-reactive background)
Executar: python3 build_html.py
"""
import json, os, html, sys
from datetime import datetime, timedelta
from urllib.parse import quote

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
JSON_PATH  = os.path.join(BASE_DIR, "noticias-data.json")
HTML_PATH  = os.path.join(BASE_DIR, "index.html")
CACHE_PATH = os.path.join(BASE_DIR, "noticias-cache.json")
DATA_DIR   = os.path.join(BASE_DIR, "data")

# ── Logo ──────────────────────────────────────────────────────────────────────
def make_logo_b64():
    """Retorna um logo SVG leve para manter o HTML publicado compacto."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="178" height="30" '
        'viewBox="0 0 178 30"><text x="0" y="23" '
        'font-family="Arial Black,Inter,sans-serif" font-size="26" '
        'font-weight="900" fill="white">ADVERTILLE</text></svg>'
    )
    return "data:image/svg+xml," + quote(svg, safe="")

# ── Helpers ───────────────────────────────────────────────────────────────────
def next_monday_label(from_date=None):
    base = from_date or datetime.today()
    days_ahead = 7 - base.weekday() if base.weekday() != 0 else 7
    nxt = base + timedelta(days=days_ahead)
    months_pt = ["janeiro","fevereiro","março","abril","maio","junho",
                 "julho","agosto","setembro","outubro","novembro","dezembro"]
    return f"{nxt.day} de {months_pt[nxt.month-1]} de {nxt.year}"

def monday_week_id(week_id):
    """Return the Monday that starts the reading batch week."""
    try:
        date = datetime.fromisoformat(str(week_id))
        start = date - timedelta(days=date.weekday())
        return start.strftime("%Y-%m-%d")
    except ValueError:
        return str(week_id)

# ── SVG icons ─────────────────────────────────────────────────────────────────
SVG_SPRITE = """<svg xmlns="http://www.w3.org/2000/svg" style="display:none">
  <symbol id="icon-external" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13.5 6H5.25A2.25 2.25 0 0 0 3 8.25v10.5A2.25 2.25 0 0 0 5.25 21h10.5A2.25 2.25 0 0 0 18 18.75V10.5m-10.5 6L21 3m0 0h-5.25M21 3v5.25"/></symbol>
  <symbol id="icon-copy" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M15.666 3.888A2.25 2.25 0 0 0 13.5 2.25h-3c-1.03 0-1.9.693-2.166 1.638m7.332 0c.055.194.084.4.084.612v0a.75.75 0 0 1-.75.75H9a.75.75 0 0 1-.75-.75v0c0-.212.03-.418.084-.612m7.332 0c.646.049 1.288.11 1.927.184 1.1.128 1.907 1.077 1.907 2.185V19.5a2.25 2.25 0 0 1-2.25 2.25H6.75A2.25 2.25 0 0 1 4.5 19.5V6.257c0-1.108.806-2.057 1.907-2.185a48.208 48.208 0 0 1 1.927-.184"/></symbol>
  <symbol id="icon-check" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="m4.5 12.75 6 6 9-13.5"/></symbol>
  <symbol id="icon-search" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z"/></symbol>
  <symbol id="icon-xmark" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M6 18 18 6M6 6l12 12"/></symbol>
  <symbol id="icon-chevron" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="m19 9-7 7-7-7"/></symbol>
  <symbol id="icon-expand-all" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="m4.5 5.25 7.5 7.5 7.5-7.5m-15 6 7.5 7.5 7.5-7.5"/></symbol>
</svg>"""

def svg_icon(name, width, height, stroke_width="1.5"):
    stroke_cls = " sw-2" if str(stroke_width) == "2" else ""
    return f'<svg class="ico ico-{width}{stroke_cls}" aria-hidden="true"><use href="#icon-{name}"></use></svg>'

SVG_EXTERNAL = svg_icon("external", 11, 11)
SVG_COPY     = svg_icon("copy", 13, 13)
SVG_CHECK    = svg_icon("check", 13, 13, "2")
SVG_SEARCH   = svg_icon("search", 16, 16)
SVG_XMARK    = svg_icon("xmark", 14, 14, "2")
SVG_CHEVRON  = svg_icon("chevron", 14, 14, "2")
SVG_EXP_ALL  = svg_icon("expand-all", 11, 11)

# ── Category config ───────────────────────────────────────────────────────────
CATEGORIES = [
    ("oab_compliance",      "OAB &amp; Compliance",     "var(--oab)",      "224,170,91",  ".26", ".08", ".11", "20% 20%"),
    ("busca_local",         "Busca Local",          "var(--local)",    "82,196,128",  ".25", ".08", ".11", "78% 22%"),
    ("trafego_pago",        "Tráfego Pago",         "var(--trafego)",  "60,155,230",  ".28", ".09", ".12", "18% 75%"),
    ("conteudo_autoridade", "Conteúdo &amp; Autoridade", "var(--conteudo)", "186,132,255", ".26", ".08", ".11", "80% 72%"),
    ("dados_lgpd",          "Dados &amp; LGPD",         "var(--dados)",    "34,197,180",  ".24", ".07", ".10", "22% 28%"),
    ("ia_automacao",        "IA &amp; Automação",       "var(--ia)",       "239,106,84",  ".26", ".08", ".11", "68% 18%"),
]

# ── Category guidelines (referência para curadoria) ──────────────────────────
CATEGORY_GUIDELINES = {
    "oab_compliance": {
        "name": "OAB & Compliance",
        "includes": [
            "Provimento 205/2021, cartilhas e comunicados da OAB",
            "Publicidade informativa, sobriedade e limites de captacao",
            "Impulsionamento, Google Ads permitido, WhatsApp e chatbot",
            "Alertas de risco editorial para posts de Instagram",
        ],
        "excludes": [
            "Promessa de resultado, faturamento, leads ou contratos",
            "Taticas com apelo mercantilista ou sensacionalista",
            "Orientacao juridica substantiva disfarçada de marketing",
        ],
    },
    "busca_local": {
        "name": "Busca Local",
        "includes": [
            "Google Search, Google Business Profile, Maps e SEO local",
            "Avaliacoes, reputacao, intencao de busca e presenca por cidade",
            "Mudancas de plataforma com impacto em descoberta local",
            "Boas praticas de conteudo informativo para areas de atuacao",
        ],
        "excludes": [
            "Conteudo generico de SEO sem aplicacao ao juridico",
            "Compra de reviews, inducao indevida ou manipulacao de reputacao",
        ],
    },
    "trafego_pago": {
        "name": "Tráfego Pago",
        "includes": [
            "Google Ads, Meta Ads, LinkedIn Ads, YouTube Ads e midia paga",
            "Politicas de anuncios, segmentacao, mensuracao e atribuicao",
            "Landing pages e criativos aplicados ao marketing juridico",
            "Mudancas de plataformas com impacto pratico para escritorios",
        ],
        "excludes": [
            "Taticas agressivas de captacao ou oferta direta de servico juridico",
            "Benchmarks sem recorte ou utilidade para advogados no Brasil",
        ],
    },
    "conteudo_autoridade": {
        "name": "Conteúdo & Autoridade",
        "includes": [
            "Instagram, LinkedIn, video curto, lives e conteudo educativo",
            "Autoridade, reputacao, diferenciação e pauta informativa",
            "Tendencias de formato que podem virar post para advogados",
            "Linguagem clara sem autopromocao indevida",
        ],
        "excludes": [
            "Conteudo puramente motivacional ou opinativo sem fonte verificavel",
            "Promessas de resultado ou comparacao ofensiva com concorrentes",
        ],
    },
    "dados_lgpd": {
        "name": "Dados & LGPD",
        "includes": [
            "Cookies, pixels, GA4, CAPI, CRM, consentimento e remarketing",
            "LGPD aplicada a campanhas, atendimento e dados de leads",
            "Mensuracao privacy-first e governanca de dados",
            "Riscos de tratamento de dados sensiveis ou potencialmente sensiveis",
        ],
        "excludes": [
            "Coleta excessiva de dados sem finalidade clara",
            "Orientacao legal definitiva sem fonte oficial ou revisao juridica",
        ],
    },
    "ia_automacao": {
        "name": "IA & Automação",
        "includes": [
            "IA para conteudo, atendimento, triagem, chatbot e automacoes",
            "Ferramentas que reduzem trabalho operacional em marketing juridico",
            "Riscos de alucinacao, supervisao humana e julgamento profissional",
            "Aplicacoes para posts informativos e rotina comercial do escritorio",
        ],
        "excludes": [
            "IA generica sem aplicacao clara ao advogado",
            "Substituicao de aconselhamento juridico por chatbot",
        ],
    },
}

RECOMMENDED_MIN_ITEMS_PER_CATEGORY = 3
RECOMMENDED_MAX_ITEMS_PER_CATEGORY = 10

COMPLIANCE_RISK_LABELS = {
    "baixo": "Risco baixo",
    "medio": "Risco médio",
    "alto": "Risco alto",
}

APPLICABILITY_LABELS = {
    "iniciante": "Iniciante",
    "pequeno_escritorio": "Pequeno escritório",
    "escritorio_maduro": "Escritório maduro",
    "todos": "Todos os portes",
}

SOURCE_TIER_LABELS = {
    "oficial": "Fonte oficial",
    "mercado": "Fonte de mercado",
    "secundario": "Fonte secundária",
}

REQUIRED_ITEM_FIELDS = [
    "title",
    "source",
    "date",
    "url",
    "summary",
    "post_angle",
    "practical_implication",
    "compliance_risk",
    "applicability",
    "source_tier",
]

def normalized_choice(value, labels, fallback):
    key = str(value or fallback).strip().lower()
    return key if key in labels else fallback

def badge_html(kind, value, labels):
    key = normalized_choice(value, labels, next(iter(labels)))
    label = html.escape(labels[key], quote=False)
    return f'<span class="item-badge badge-{kind}-{key}">{label}</span>'

def editorial_field_html(label, value):
    text = str(value or "").strip()
    if not text:
        return ""
    safe_label = html.escape(label, quote=False)
    safe_text = html.escape(text, quote=False)
    return f'<p><span class="field-label">{safe_label}</span>{safe_text}</p>'

# ── Accordion item ─────────────────────────────────────────────────────────────
def acc_item_html(item, week_id, idx, cat_color_var):
    title   = html.escape(str(item.get("title", "")), quote=False)
    source  = html.escape(str(item.get("source", "")), quote=False)
    date    = html.escape(str(item.get("date", "")), quote=False)
    url     = html.escape(str(item.get("url", "#")), quote=True)
    summary = item.get("summary", "")
    post_angle = item.get("post_angle", "")
    practical_implication = item.get("practical_implication", "")
    week_id = html.escape(monday_week_id(week_id), quote=True)
    num     = str(idx).zfill(2)
    risk_badge = badge_html("risk", item.get("compliance_risk"), COMPLIANCE_RISK_LABELS)
    applicability_badge = badge_html("applicability", item.get("applicability"), APPLICABILITY_LABELS)
    source_tier_badge = badge_html("source", item.get("source_tier"), SOURCE_TIER_LABELS)
    body_html = "\n            ".join([
        editorial_field_html("Resumo factual", summary),
        editorial_field_html("Sugestão de post", post_angle),
        editorial_field_html("Implicação prática", practical_implication),
    ])
    return f"""      <div class="acc-item" data-week="{week_id}">
        <div class="acc-header">
          <span class="acc-num">{num}</span>
          <div class="acc-info">
            <span class="acc-title">{title}</span>
            <div class="acc-meta">
              <span class="source-dot" style="color:{cat_color_var}"></span>
              <span class="source-tag">{source}</span>
              <span class="acc-date">· {date}</span>
              <span class="meta-badges">{source_tier_badge}</span>
            </div>
          </div>
          <div class="acc-actions">
            <a class="btn-link" href="{url}" target="_blank" rel="noopener">{SVG_EXTERNAL} Acessar</a>
            <button class="btn-copy" aria-label="Copiar resumo">
              <span class="icon-copy">{SVG_COPY}</span>
              <span class="icon-check">{SVG_CHECK}</span>
            </button>
          </div>
          <span class="acc-chevron">{SVG_CHEVRON}</span>
        </div>
        <div class="acc-body"><div class="acc-body-inner">
          <div class="item-badges">{risk_badge}{applicability_badge}</div>
          <div class="editorial-fields">
            {body_html}
          </div>
        </div></div>
      </div>"""

# ── Build HTML ────────────────────────────────────────────────────────────────
def build_html(data, logo_b64):
    weeks = data.get("weeks", [])
    next_update  = next_monday_label()

    category_bg_css = "\n    ".join(
        f'#bg-{cat_id} {{ background-image: radial-gradient(ellipse 2400px 1800px at 50% 38%, rgba({rgb},{a1}) 0%, rgba({rgb},{a2}) 42%, transparent 65%), radial-gradient(ellipse 1200px 900px at {aux_pos}, rgba({rgb},{a3}) 0%, transparent 55%); }}'
        for cat_id, _, _, rgb, a1, a2, a3, aux_pos in CATEGORIES
    )
    category_tab_css = "\n    ".join(
        f'.tab-btn[data-tab="{cat_id}"].active {{ background: rgba({rgb},.15); border-color: rgba({rgb},.34); color: {cat_color}; }}'
        for cat_id, _, cat_color, rgb, *_ in CATEGORIES
    )
    category_border_css = "\n    ".join(
        f'[data-panel="{cat_id}"] .acc-item {{ border-left: 3px solid rgba({rgb},.50); }}'
        for cat_id, _, _, rgb, *_ in CATEGORIES
    )
    category_open_css = "\n    ".join(
        f'[data-panel="{cat_id}"] .acc-item.open {{ box-shadow: inset 6px 0 40px rgba({rgb},.14), 0 0 0 1px rgba({rgb},.22); }}'
        for cat_id, _, _, rgb, *_ in CATEGORIES
    )
    tabs_html = "\n  ".join(
        f'<button class="tab-btn{" active" if i == 0 else ""}" data-tab="{cat_id}"><span class="tab-dot"></span>{cat_name}</button>'
        for i, (cat_id, cat_name, *_rest) in enumerate(CATEGORIES)
    )
    bg_layers_html = "\n".join(
        f'<div class="bg-cat{" active" if i == 0 else ""}" id="bg-{cat_id}"></div>'
        for i, (cat_id, *_rest) in enumerate(CATEGORIES)
    )

    first_week_id = weeks[0].get("id", "") if weeks else ""
    first_cat_id = CATEGORIES[0][0] if CATEGORIES else ""

    panels_html = ""
    for cat_id, cat_name, cat_color, *_ in CATEGORIES:
        active_cls  = " active" if cat_id == first_cat_id else ""
        items_html  = ""
        total_count = 0
        first_week_count = 0
        for week in weeks:
            week_id = week.get("id", "")
            for item in week.get("items", {}).get(cat_id, []):
                total_count += 1
                if week_id == first_week_id:
                    first_week_count += 1
                items_html += acc_item_html(item, week_id, total_count, cat_color) + "\n"
        # Contagem inicial = semana mais recente (JS atualiza ao filtrar)
        init_count = first_week_count
        panels_html += f"""  <div class="tab-panel{active_cls}" id="panel-{cat_id}" data-panel="{cat_id}">
    <div class="panel-header">
      <div class="cat-hero-label">Categoria</div>
      <h2 class="cat-hero-title" style="color:{cat_color}">{cat_name}</h2>
      <div class="cat-hero-bottom">
        <span class="panel-count"><strong>{init_count}</strong> {('notícia' if init_count == 1 else 'notícias')} esta semana</span>
        <button class="btn-expand-all" data-panel="{cat_id}">{SVG_EXP_ALL}<span>Expandir tudo</span></button>
      </div>
    </div>
    <div class="acc-list">
{items_html}    </div>
  </div>
"""

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Advertille News - Marketing Jurídico</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg:     #22181C;
      --text:   #F4F4F9;
      --muted:  #9A9590;
      --accent: #A5F1E6;
      --border: rgba(255,255,255,.08);
      --radius: 10px;
      --oab:      #E0AA5B;
      --local:    #52C480;
      --trafego:  #3C9BE6;
      --conteudo: #BA84FF;
      --dados:    #22C5B4;
      --ia:       #EF6A54;
    }}
    *,*::before,*::after {{ box-sizing:border-box; margin:0; padding:0 }}
    .ico {{ display:block; flex-shrink:0; fill:none; stroke:currentColor; stroke-width:1.5; }}
    .ico.sw-2 {{ stroke-width:2; }}
    .ico-11 {{ width:11px; height:11px; }}
    .ico-13 {{ width:13px; height:13px; }}
    .ico-14 {{ width:14px; height:14px; }}
    .ico-16 {{ width:16px; height:16px; }}

    body {{
      background-color: var(--bg);
      color: var(--text);
      font-family: 'Inter', -apple-system, sans-serif;
      min-height: 100vh;
      line-height: 1.6;
    }}

    /* ── Background overlays ─────────────────────────────── */
    .bg-base, .bg-cat {{
      position: fixed; inset: 0; z-index: -1; pointer-events: none;
    }}
    .bg-base {{
      background-image:
        radial-gradient(ellipse 1600px 1200px at 82% 12%, rgba(165,241,230,.16) 0%, rgba(165,241,230,.05) 38%, transparent 60%),
        radial-gradient(ellipse 1200px 900px at 14% 88%, rgba(165,241,230,.10) 0%, transparent 60%);
    }}
    .bg-cat {{ opacity: 0; transition: opacity .55s ease; }}
    .bg-cat.active {{ opacity: 1; }}
    {category_bg_css}

    /* ── Header ──────────────────────────────────────────── */
    header {{
      position: sticky; top: 0; z-index: 50;
      background: rgba(34,24,28,.18);
      backdrop-filter: blur(56px) saturate(280%) brightness(1.06);
      -webkit-backdrop-filter: blur(56px) saturate(280%) brightness(1.06);
      border-bottom: 1px solid rgba(165,241,230,.12);
      padding: 14px 40px;
      display: flex; align-items: center; justify-content: space-between; gap: 16px;
    }}
    .header-left {{ display: flex; align-items: center; gap: 18px; }}
    .header-logo img {{ display: block; height: 28px; width: auto; }}
    .badge {{
      background: rgba(165,241,230,.10); border: 1px solid rgba(165,241,230,.28);
      color: var(--accent); padding: 4px 14px; border-radius: 20px;
      font-size: .7rem; font-weight: 600; letter-spacing: .15px; white-space: nowrap;
    }}
    .header-meta {{ font-size: .7rem; color: var(--muted); }}
    .header-meta strong {{ color: rgba(255,255,255,.42); font-weight: 500; }}

    /* ── Tabs ─────────────────────────────────────────────── */
    .tabs-wrapper {{
      position: sticky; z-index: 40;
      background: rgba(34,24,28,.26);
      backdrop-filter: blur(40px) saturate(220%);
      -webkit-backdrop-filter: blur(40px) saturate(220%);
      border-bottom: 1px solid rgba(255,255,255,.06);
      padding: 10px 40px; display: flex; gap: 5px; overflow-x: auto;
    }}
    .tab-btn {{
      display: flex; align-items: center; gap: 7px; padding: 7px 18px; border-radius: 24px;
      background: transparent; border: 1px solid transparent;
      color: var(--muted); font-size: .78rem; font-weight: 500; font-family: inherit;
      cursor: pointer; white-space: nowrap; transition: color .18s, background .18s, border-color .18s;
    }}
    .tab-dot {{ width: 6px; height: 6px; border-radius: 50%; background: currentColor; opacity: .3; flex-shrink: 0; transition: opacity .18s; }}
    .tab-btn:hover {{ color: var(--text); border-color: rgba(255,255,255,.1); }}
    .tab-btn.active .tab-dot {{ opacity: 1; }}
    {category_tab_css}

    /* ── Week bar ─────────────────────────────────────────── */
    .week-bar {{
      position: sticky; z-index: 30;
      background: rgba(34,24,28,.46);
      backdrop-filter: blur(22px); -webkit-backdrop-filter: blur(22px);
      border-bottom: 1px solid rgba(255,255,255,.05);
      padding: 8px 40px; display: flex; align-items: center; gap: 10px; overflow-x: auto;
    }}
    .week-label {{ font-size: .62rem; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: .7px; flex-shrink: 0; }}
    .week-pills {{ display: flex; gap: 5px; }}
    .week-pill {{
      font-size: .7rem; font-weight: 500; padding: 3px 13px; border-radius: 20px;
      border: 1px solid rgba(255,255,255,.07); background: transparent; color: var(--muted);
      cursor: pointer; font-family: inherit; transition: all .15s; white-space: nowrap;
    }}
    .week-pill:hover {{ color: var(--text); border-color: rgba(255,255,255,.16); }}
    .week-pill.active {{ background: rgba(165,241,230,.10); border-color: rgba(165,241,230,.28); color: var(--accent); }}

    /* ── Search bar ───────────────────────────────────────── */
    .search-bar {{
      display: flex; align-items: center; gap: 10px;
      margin-bottom: 0; padding: 10px 14px;
      background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.09);
      border-radius: var(--radius); transition: border-color .2s;
    }}
    .search-bar:focus-within {{ border-color: rgba(255,255,255,.2); }}
    .search-icon {{ color: var(--muted); flex-shrink: 0; display: flex; }}
    #news-search {{
      flex: 1; background: none; border: none; outline: none;
      color: var(--text); font-size: .875rem; font-family: inherit; min-width: 0;
    }}
    #news-search::placeholder {{ color: var(--muted); }}
    .search-count {{ font-size: .72rem; font-weight: 500; color: var(--muted); white-space: nowrap; flex-shrink: 0; }}
    .search-clear {{
      background: none; border: none; color: var(--muted); cursor: pointer;
      padding: 2px; display: flex; align-items: center; transition: color .15s; flex-shrink: 0;
    }}
    .search-clear:hover {{ color: var(--text); }}
    [hidden] {{ display: none !important; }}

    /* ── Main ────────────────────────────────────────────── */
    main {{ max-width: 1100px; margin: 0 auto; padding: 0 40px 80px; }}
    .tab-panel {{ display: none; }}
    .tab-panel.active {{ display: block; }}

    /* search wrapper */
    .search-wrapper {{ padding: 24px 0 0; }}

    /* ── Panel hero header ───────────────────────────────── */
    .panel-header {{ padding: 52px 0 28px; border-bottom: 1px solid rgba(255,255,255,.07); margin-bottom: 8px; }}
    .cat-hero-label {{ font-size: .65rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; color: var(--muted); margin-bottom: 10px; }}
    .cat-hero-title {{ font-size: clamp(2.8rem, 5vw, 4.2rem); font-weight: 900; letter-spacing: -.04em; line-height: 1; margin-bottom: 18px; }}
    .cat-hero-bottom {{ display: flex; align-items: center; gap: 14px; }}
    .panel-count {{ font-size: .85rem; color: rgba(255,255,255,.55); }}
    .panel-count strong {{ font-weight: 700; color: var(--text); font-size: 1rem; }}
    .btn-expand-all {{
      display: flex; align-items: center; gap: 5px;
      background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.12);
      color: var(--muted); font-size: .7rem; font-weight: 500; font-family: inherit;
      padding: 5px 14px; border-radius: 20px; cursor: pointer; transition: all .15s; margin-left: auto;
    }}
    .btn-expand-all:hover {{ color: var(--text); border-color: rgba(255,255,255,.22); background: rgba(255,255,255,.08); }}

    /* ── Accordion ───────────────────────────────────────── */
    .acc-list {{ display: flex; flex-direction: column; gap: 6px; padding-top: 4px; }}
    .acc-item {{
      background: rgba(255,255,255,.028); border: 1px solid rgba(255,255,255,.07);
      border-radius: var(--radius); overflow: hidden;
      transition: background .2s, border-color .2s, box-shadow .2s;
    }}
    .acc-item:hover {{ background: rgba(255,255,255,.05); border-color: rgba(255,255,255,.12); }}
    .acc-item.open {{
      background: rgba(255,255,255,.07);
      border-color: rgba(255,255,255,.15);
    }}
    {category_border_css}
    {category_open_css}

    .acc-header {{ display: flex; align-items: center; gap: 16px; padding: 16px 18px 16px 16px; cursor: pointer; user-select: none; }}
    .acc-num {{ font-size: .7rem; font-weight: 700; color: rgba(255,255,255,.38); letter-spacing: .04em; flex-shrink: 0; width: 24px; text-align: right; transition: color .15s; }}
    .acc-item.open .acc-num, .acc-header:hover .acc-num {{ color: rgba(255,255,255,.65); }}
    .acc-info {{ flex: 1; min-width: 0; }}
    .acc-title {{ font-size: .93rem; font-weight: 600; color: var(--text); line-height: 1.45; display: block; margin-bottom: 7px; letter-spacing: -.015em; transition: color .15s; }}
    .acc-header:hover .acc-title {{ color: #fff; }}
    .acc-meta {{ display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }}
    .source-dot {{ width: 5px; height: 5px; border-radius: 50%; flex-shrink: 0; background: currentColor; opacity: .6; }}
    .source-tag {{ font-size: .68rem; font-weight: 600; color: rgba(255,255,255,.55); white-space: nowrap; }}
    .acc-date {{ font-size: .68rem; color: rgba(255,255,255,.38); }}
    .acc-actions {{ display: flex; align-items: center; gap: 6px; flex-shrink: 0; }}
    .btn-link {{
      display: flex; align-items: center; gap: 5px;
      font-size: .7rem; font-weight: 500; padding: 5px 12px; border-radius: 7px;
      text-decoration: none; white-space: nowrap;
      border: 1px solid rgba(255,255,255,.18); color: rgba(255,255,255,.65);
      background: rgba(255,255,255,.05); transition: all .15s; font-family: inherit;
    }}
    .btn-link:hover {{ color: var(--accent); border-color: rgba(165,241,230,.45); background: rgba(165,241,230,.08); }}
    .btn-copy {{
      display: flex; align-items: center; justify-content: center;
      padding: 5px 8px; border-radius: 7px; border: 1px solid rgba(255,255,255,.18);
      color: rgba(255,255,255,.55); background: rgba(255,255,255,.05); cursor: pointer; transition: all .15s;
    }}
    .btn-copy:hover {{ color: var(--text); border-color: rgba(255,255,255,.28); background: rgba(255,255,255,.08); }}
    .btn-copy.copied {{ color: #22C55E; border-color: rgba(34,197,94,.3); }}
    .btn-copy .icon-copy {{ display: flex; }}
    .btn-copy .icon-check {{ display: none; }}
    .btn-copy.copied .icon-copy {{ display: none; }}
    .btn-copy.copied .icon-check {{ display: flex; }}
    .acc-chevron {{ color: var(--muted); transition: transform .25s ease, color .15s; flex-shrink: 0; display: flex; align-items: center; }}
    .acc-item.open .acc-chevron {{ transform: rotate(180deg); color: rgba(255,255,255,.55); }}
    .acc-body {{ max-height: 0; overflow: hidden; transition: max-height .35s ease; }}
    .bulk-toggle .acc-body {{ transition: none; }}
    .acc-item.open .acc-body {{ max-height: 840px; }}
    .acc-body-inner {{ padding: 0 18px 18px 56px; border-top: 1px solid rgba(255,255,255,.06); }}
    .acc-body-inner p {{ font-size: .875rem; color: #9EA4AC; line-height: 1.85; padding-top: 14px; }}
    .item-badges, .meta-badges {{ display: inline-flex; gap: 5px; align-items: center; flex-wrap: wrap; }}
    .item-badges {{ padding-top: 16px; }}
    .item-badge {{
      display: inline-flex; align-items: center; min-height: 21px;
      padding: 2px 8px; border-radius: 999px;
      font-size: .62rem; font-weight: 700; line-height: 1.1;
      letter-spacing: .02em; color: rgba(255,255,255,.78);
      border: 1px solid rgba(255,255,255,.12); background: rgba(255,255,255,.055);
      white-space: nowrap;
    }}
    .badge-risk-baixo {{ color: #86EFAC; border-color: rgba(134,239,172,.24); background: rgba(34,197,94,.10); }}
    .badge-risk-medio {{ color: #FCD34D; border-color: rgba(252,211,77,.24); background: rgba(245,158,11,.10); }}
    .badge-risk-alto {{ color: #FDA4AF; border-color: rgba(253,164,175,.26); background: rgba(244,63,94,.11); }}
    .badge-applicability-todos, .badge-source-oficial {{ color: var(--accent); border-color: rgba(165,241,230,.24); background: rgba(165,241,230,.08); }}
    .field-label {{
      display: block; margin-bottom: 3px;
      font-size: .62rem; font-weight: 800; text-transform: uppercase;
      letter-spacing: .1em; color: rgba(255,255,255,.42);
    }}
    .editorial-fields p + p {{ border-top: 1px solid rgba(255,255,255,.055); margin-top: 14px; }}

    /* ── Footer ──────────────────────────────────────────── */
    footer {{
      border-top: 1px solid rgba(255,255,255,.06);
      padding: 22px 40px; display: flex; align-items: center; justify-content: center; gap: 16px; flex-wrap: wrap;
    }}
    .footer-text {{ font-size: .7rem; color: var(--muted); text-align: center; }}
    .footer-text strong {{ color: var(--accent); font-weight: 600; }}
    .footer-logo {{ opacity: .25; transition: opacity .2s; }}
    .footer-logo:hover {{ opacity: .55; }}
    .footer-logo img {{ display: block; height: 16px; width: auto; }}

    /* ── Responsive ──────────────────────────────────────── */
    @media (max-width: 640px) {{
      header, .tabs-wrapper, .week-bar, main, footer {{ padding-left: 16px; padding-right: 16px; }}
      header {{
        background: rgba(34,24,28,.62);
        backdrop-filter: blur(18px) saturate(170%);
        -webkit-backdrop-filter: blur(18px) saturate(170%);
      }}
      .tabs-wrapper {{
        background: rgba(34,24,28,.68);
        backdrop-filter: blur(14px) saturate(150%);
        -webkit-backdrop-filter: blur(14px) saturate(150%);
      }}
      .week-bar {{
        background: rgba(34,24,28,.72);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
      }}
      .cat-hero-title {{ font-size: 2.2rem; }}
      .acc-header {{ flex-wrap: wrap; }}
      .acc-body-inner {{ padding-left: 16px; }}
      .item-badge {{ white-space: normal; }}
    }}
  </style>
</head>
<body>

{SVG_SPRITE}

<div class="bg-base"></div>
{bg_layers_html}

<header>
  <div class="header-left">
    <div class="header-logo"><img src="{logo_b64}" alt="Advertille"/></div>
  </div>
  <div class="header-meta">Próxima atualização: <strong>{next_update}</strong></div>
</header>

<div class="tabs-wrapper" id="tabs">
  {tabs_html}
</div>

<div class="week-bar">
  <span class="week-label">Semana</span>
  <div class="week-pills" id="week-pills"></div>
</div>

<main>
  <div class="search-wrapper">
    <div class="search-bar">
      <span class="search-icon">{SVG_SEARCH}</span>
      <input type="text" id="news-search" placeholder="Buscar notícias, temas ou riscos..." autocomplete="off" spellcheck="false">
      <span class="search-count" id="search-count" hidden></span>
      <button class="search-clear" id="search-clear" aria-label="Limpar" hidden>{SVG_XMARK}</button>
    </div>
  </div>

{panels_html}</main>

<footer>
  <div class="footer-text">
    Curadoria editorial para marketing jurídico informativo &nbsp;&bull;&nbsp;
    Próxima atualização: <strong>{next_update}</strong>
  </div>
  <a class="footer-logo" href="https://advertille.lovable.app/" target="_blank" rel="noopener"><img src="{logo_b64}" alt="Advertille"/></a>
</footer>

<script>
  const allItems = [...document.querySelectorAll('.acc-item')];
  const tabPanels = [...document.querySelectorAll('.tab-panel')];
  const panelItems = new Map(tabPanels.map(panel => [panel, [...panel.querySelectorAll('.acc-item')]]));
  const searchIndex = new WeakMap();
  allItems.forEach(item => {{
    const title = item.querySelector('.acc-title')?.textContent || '';
    const body = item.querySelector('.acc-body-inner')?.textContent || '';
    searchIndex.set(item, (title + ' ' + body).toLowerCase());
  }});

  // ── Sticky top cascade ────────────────────────────────────────────────────
  let stickyRaf = 0;
  function syncStickyTop() {{
    const hdr  = document.querySelector('header');
    const tabs = document.getElementById('tabs');
    const wbar = document.querySelector('.week-bar');
    if (hdr && tabs && wbar) {{
      tabs.style.top = hdr.offsetHeight + 'px';
      wbar.style.top = (hdr.offsetHeight + tabs.offsetHeight) + 'px';
    }}
  }}
  function scheduleStickySync() {{
    if (stickyRaf) cancelAnimationFrame(stickyRaf);
    stickyRaf = requestAnimationFrame(() => {{
      stickyRaf = 0;
      syncStickyTop();
    }});
  }}
  syncStickyTop();
  window.addEventListener('resize', scheduleStickySync, {{ passive: true }});
  window.addEventListener('orientationchange', scheduleStickySync, {{ passive: true }});

  // ── Tab switching + background crossfade ──────────────────────────────────
  const tabsEl = document.getElementById('tabs');
  if (tabsEl) tabsEl.addEventListener('click', e => {{
    const btn = e.target.closest('.tab-btn');
    if (!btn) return;
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    tabPanels.forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.bg-cat').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('panel-' + btn.dataset.tab)?.classList.add('active');
    document.getElementById('bg-' + btn.dataset.tab)?.classList.add('active');
    applyFilters();
  }});

  // ── Week pills (group items by Monday-Sunday publication week) ────────────
  const months = ['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez'];
  function pad2(n) {{
    return String(n).padStart(2, '0');
  }}
  function isoDate(d) {{
    return `${{d.getFullYear()}}-${{pad2(d.getMonth() + 1)}}-${{pad2(d.getDate())}}`;
  }}
  function mondayFromDate(d) {{
    const start = new Date(d);
    const diff = (start.getDay() + 6) % 7;
    start.setDate(start.getDate() - diff);
    return isoDate(start);
  }}
  function normalizeWeekId(id) {{
    const date = new Date(id + 'T12:00:00');
    return Number.isNaN(date.getTime()) ? id : mondayFromDate(date);
  }}
  function fmtWeek(id) {{
    const d = new Date(normalizeWeekId(id) + 'T12:00:00'), e = new Date(d);
    e.setDate(e.getDate() + 6);
    const y = String(d.getFullYear()).slice(2);
    return d.getMonth() === e.getMonth()
      ? `${{d.getDate()}}-${{e.getDate()}} ${{months[d.getMonth()]}}/${{y}}`
      : `${{d.getDate()}} ${{months[d.getMonth()]}} - ${{e.getDate()}} ${{months[e.getMonth()]}}/${{y}}`;
  }}
  const weekSet  = new Set(allItems.map(item => normalizeWeekId(item.dataset.week)));
  const allWeeks = [...weekSet].sort().reverse();
  let currentWeek = allWeeks[0] || 'all';
  const pillsEl = document.getElementById('week-pills');
  allWeeks.forEach((w, i) => {{
    const p = document.createElement('button');
    p.className = 'week-pill' + (i === 0 ? ' active' : '');
    p.dataset.week = w; p.textContent = fmtWeek(w);
    pillsEl.appendChild(p);
  }});
  const allPill = document.createElement('button');
  allPill.className = 'week-pill'; allPill.dataset.week = 'all'; allPill.textContent = 'Todas';
  pillsEl.appendChild(allPill);
  pillsEl.addEventListener('click', e => {{
    const p = e.target.closest('.week-pill');
    if (p) {{ currentWeek = p.dataset.week; applyFilters(); }}
  }});

  // ── Combined filter (week + search) ──────────────────────────────────────
  let currentSearch = '';
  let searchTimer = 0;
  function getVisible(item) {{
    const weekOk = currentWeek === 'all' || normalizeWeekId(item.dataset.week) === currentWeek;
    if (!weekOk) return false;
    if (!currentSearch) return true;
    return (searchIndex.get(item) || '').includes(currentSearch);
  }}
  function applyFilters() {{
    allItems.forEach(i => i.classList.remove('open'));
    let visibleTotal = 0;
    tabPanels.forEach(panel => {{
      let n = 0;
      (panelItems.get(panel) || []).forEach(item => {{
        const show = getVisible(item);
        item.style.display = show ? '' : 'none';
        if (show) {{
          n++;
          visibleTotal++;
        }}
      }});
      const countEl = panel.querySelector('.panel-count');
      const lbl = currentWeek === 'all' ? 'no total' : 'esta semana';
      if (countEl) countEl.innerHTML = `<strong>${{n}}</strong> ${{n === 1 ? 'notícia' : 'notícias'}} ${{lbl}}`;
      const expBtn = panel.querySelector('.btn-expand-all span');
      if (expBtn) expBtn.textContent = 'Expandir tudo';
    }});
    document.querySelectorAll('.week-pill').forEach(p =>
      p.classList.toggle('active', p.dataset.week === currentWeek)
    );
    const countEl = document.getElementById('search-count');
    const clearEl = document.getElementById('search-clear');
    if (currentSearch) {{
      if (countEl) {{ countEl.textContent = visibleTotal + ' resultado' + (visibleTotal !== 1 ? 's' : ''); countEl.hidden = false; }}
      if (clearEl) clearEl.hidden = false;
    }} else {{
      if (countEl) countEl.hidden = true;
      if (clearEl) clearEl.hidden = true;
    }}
  }}
  function scheduleFilters() {{
    clearTimeout(searchTimer);
    searchTimer = setTimeout(applyFilters, 100);
  }}
  const searchInput = document.getElementById('news-search');
  const searchClear = document.getElementById('search-clear');
  if (searchInput) searchInput.addEventListener('input', () => {{
    currentSearch = searchInput.value.trim().toLowerCase();
    scheduleFilters();
  }});
  if (searchClear) searchClear.addEventListener('click', () => {{
    clearTimeout(searchTimer);
    searchInput.value = '';
    currentSearch = '';
    applyFilters();
    searchInput.focus();
  }});

  // ── Delegated item actions ────────────────────────────────────────────────
  document.addEventListener('click', e => {{
    const copyBtn = e.target.closest('.btn-copy');
    if (copyBtn) {{
      e.stopPropagation();
      const item    = copyBtn.closest('.acc-item');
      const title   = item.querySelector('.acc-title')?.textContent.trim() || '';
      const body    = item.querySelector('.acc-body-inner')?.textContent.trim().replace(/\\n\\s+/g, '\\n') || '';
      const source  = item.querySelector('.source-tag')?.textContent.trim() || '';
      const url     = item.querySelector('.btn-link')?.href || '';
      navigator.clipboard.writeText(title + '\\n\\n' + body + '\\n\\nFonte: ' + source + ' - ' + url)
        .then(() => {{ copyBtn.classList.add('copied'); setTimeout(() => copyBtn.classList.remove('copied'), 2000); }});
      return;
    }}

    const expandBtn = e.target.closest('.btn-expand-all');
    if (expandBtn) {{
      const panel = document.getElementById('panel-' + expandBtn.dataset.panel);
      if (!panel) return;
      const items = (panelItems.get(panel) || []).filter(i => i.style.display !== 'none');
      const allOpen = items.length > 0 && items.every(i => i.classList.contains('open'));
      panel.classList.add('bulk-toggle');
      void panel.offsetHeight;
      items.forEach(i => i.classList.toggle('open', !allOpen));
      expandBtn.querySelector('span').textContent = allOpen ? 'Expandir tudo' : 'Recolher tudo';
      requestAnimationFrame(() => panel.classList.remove('bulk-toggle'));
      return;
    }}

    const header = e.target.closest('.acc-header');
    if (!header || e.target.closest('.btn-link')) return;
    const item = header.closest('.acc-item');
    const isOpen = item.classList.contains('open');
    (panelItems.get(item.closest('.tab-panel')) || []).forEach(i => i.classList.remove('open'));
    if (!isOpen) item.classList.add('open');
  }});

  applyFilters();
</script>
</body>
</html>"""

def build_cache(data):
    weeks = data.get("weeks", [])
    seen_urls = set()
    seen_titles = set()
    for week in weeks:
        items = week.get("items", {})
        for cat_id, *_ in CATEGORIES:
            for item in items.get(cat_id, []):
                url = str(item.get("url", "")).strip()
                title = str(item.get("title", "")).strip()
                if url:
                    seen_urls.add(url)
                if title:
                    seen_titles.add(title)
    return {
        "last_week_id": weeks[0].get("id", "") if weeks else "",
        "seen_urls": sorted(seen_urls),
        "seen_titles": sorted(seen_titles),
    }

# ── Validation ───────────────────────────────────────────────────────────────
def validate_data(data):
    """Valida integridade dos dados. Retorna lista de avisos."""
    warnings = []
    weeks = data.get("weeks", [])
    cat_ids = [c[0] for c in CATEGORIES]
    cat_names = {c[0]: c[1] for c in CATEGORIES}

    for week in weeks:
        wid = week.get("id", "?")
        items = week.get("items", {})
        week_titles = []
        week_urls = []

        for cat_id in cat_ids:
            cat_items = items.get(cat_id, [])
            count = len(cat_items)
            name = cat_names.get(cat_id, cat_id)

            if count == 0:
                warnings.append(f"[{wid}] {name}: sem itens")
            elif count < RECOMMENDED_MIN_ITEMS_PER_CATEGORY:
                warnings.append(f"[{wid}] {name}: {count} item(ns), abaixo do alvo editorial de {RECOMMENDED_MIN_ITEMS_PER_CATEGORY}")
            elif count > RECOMMENDED_MAX_ITEMS_PER_CATEGORY:
                warnings.append(f"[{wid}] {name}: {count} itens, acima do alvo editorial de {RECOMMENDED_MAX_ITEMS_PER_CATEGORY}")

            for idx, item in enumerate(cat_items, start=1):
                title = item.get("title", "").strip()
                url = item.get("url", "").strip()
                if title:
                    week_titles.append((title, cat_id))
                if url:
                    week_urls.append((url, cat_id))
                for field in REQUIRED_ITEM_FIELDS:
                    if not str(item.get(field, "")).strip():
                        warnings.append(f"[{wid}] {name} item {idx}: campo obrigatório vazio: {field}")
                risk = normalized_choice(item.get("compliance_risk"), COMPLIANCE_RISK_LABELS, "")
                if risk not in COMPLIANCE_RISK_LABELS:
                    warnings.append(f"[{wid}] {name} item {idx}: compliance_risk inválido")
                applicability = normalized_choice(item.get("applicability"), APPLICABILITY_LABELS, "")
                if applicability not in APPLICABILITY_LABELS:
                    warnings.append(f"[{wid}] {name} item {idx}: applicability inválido")
                source_tier = normalized_choice(item.get("source_tier"), SOURCE_TIER_LABELS, "")
                if source_tier not in SOURCE_TIER_LABELS:
                    warnings.append(f"[{wid}] {name} item {idx}: source_tier inválido")

        # Duplicatas de título na mesma semana
        seen_t = {}
        for title, cat in week_titles:
            if title in seen_t:
                warnings.append(f"[{wid}] Título duplicado ({seen_t[title]} x {cat}): {title[:60]}")
            seen_t[title] = cat

        # Duplicatas de URL na mesma semana
        seen_u = {}
        for url, cat in week_urls:
            if url in seen_u:
                warnings.append(f"[{wid}] URL duplicada ({seen_u[url]} x {cat}): {url[:60]}")
            seen_u[url] = cat

    return warnings

# ── Data loading (per-week files ou monolítico) ─────────────────────────────
def load_data():
    """Carrega dados de data/*.json (se existir) ou noticias-data.json."""
    if os.path.isdir(DATA_DIR):
        weeks = []
        skipped = 0
        cat_ids = [c[0] for c in CATEGORIES]
        for fname in sorted(os.listdir(DATA_DIR), reverse=True):
            if fname.endswith(".json"):
                fpath = os.path.join(DATA_DIR, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    week = json.load(f)
                items = week.get("items", {})
                has_supported_items = any(items.get(cat_id) for cat_id in cat_ids)
                if has_supported_items:
                    weeks.append(week)
                else:
                    skipped += 1
        if weeks:
            print(f"Dados: {len(weeks)} arquivo(s) em data/")
            if skipped:
                print(f"Ignorados: {skipped} arquivo(s) sem categorias Advertille")
            return {"weeks": weeks}
    # Fallback: arquivo monolítico
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    print(f"Dados: noticias-data.json (monolítico)")
    return data

def split_data():
    """Migra noticias-data.json para data/YYYY-MM-DD.json (um por semana)."""
    if not os.path.exists(JSON_PATH):
        print(f"Erro: {JSON_PATH} não encontrado.")
        return
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    os.makedirs(DATA_DIR, exist_ok=True)
    for week in data.get("weeks", []):
        wid = week.get("id", "unknown")
        fpath = os.path.join(DATA_DIR, f"{wid}.json")
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(week, f, ensure_ascii=False, indent=2)
        total = sum(len(week.get("items", {}).get(c[0], [])) for c in CATEGORIES)
        print(f"  -> {fpath} ({total} itens)")
    print(f"\nPronto: {len(data['weeks'])} arquivo(s) em {DATA_DIR}/")
    print("O noticias-data.json pode ser mantido como backup ou removido.")

def print_guidelines():
    """Imprime guidelines de categorias para referência durante curadoria."""
    for cat_id, info in CATEGORY_GUIDELINES.items():
        print(f"\n{'=' * 60}")
        print(f"  {info['name']}  (id: {cat_id})")
        print(f"{'=' * 60}")
        print("  INCLUIR:")
        for item in info["includes"]:
            print(f"     - {item}")
        print("  EXCLUIR:")
        for item in info["excludes"]:
            print(f"     - {item}")
    print(f"\n  Itens por categoria: alvo flexível de {RECOMMENDED_MIN_ITEMS_PER_CATEGORY} a {RECOMMENDED_MAX_ITEMS_PER_CATEGORY}")

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    # CLI flags
    if "--guidelines" in sys.argv:
        print_guidelines()
        return
    if "--split" in sys.argv:
        split_data()
        return

    data = load_data()

    # Validação
    warnings = validate_data(data)
    if warnings:
        print(f"\n{len(warnings)} aviso(s) de validação:")
        for w in warnings:
            print(f"  - {w}")
        print()

    logo_b64 = make_logo_b64()
    out_path = HTML_PATH
    # --output flag para especificar destino alternativo
    if "--output" in sys.argv:
        idx = sys.argv.index("--output")
        if idx + 1 < len(sys.argv):
            out_path = sys.argv[idx + 1]

    html_out = build_html(data, logo_b64)

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_out)

    cache = build_cache(data)
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

    weeks = data.get("weeks", [])
    total = sum(
        sum(len(w.get("items", {}).get(c[0], [])) for c in CATEGORIES)
        for w in weeks
    )
    print(f"OK - {len(weeks)} semana(s), {total} notícias -> {out_path}")
    print(f"Cache -> {CACHE_PATH}")

if __name__ == "__main__":
    main()
