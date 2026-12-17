#!/usr/bin/env python3
"""Generate print-ready A4 HTML vouchers and jigsaw puzzle for Žabička Evička."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
TISK = ROOT / "tisk"


def load_qr_svg(path: pathlib.Path, css_class: str = "qr-svg") -> str:
    raw = path.read_text(encoding="utf-8")
    m = re.search(r"<svg[\s\S]*</svg>", raw)
    assert m, f"No <svg> in {path}"
    svg = m.group(0)
    svg = svg.replace("<svg ", f'<svg class="{css_class}" ', 1)
    return svg


def build_jigsaw_svg(width: float = 186.0, height: float = 250.0, cols: int = 3, rows: int = 4) -> str:
    """Generate crisp 3x4 interlocking jigsaw cut lines (rounded tabs easy to cut with scissors)."""
    cw = width / cols
    ch = height / rows
    paths = []

    # Outer border (cut along outer frame)
    paths.append(f"M 0 0 H {width:.2f} V {height:.2f} H 0 Z")

    # Deterministic alternating tab directions (+1 or -1)
    # Horizontal internal edges: r = 1..rows-1, c = 0..cols-1
    for r in range(1, rows):
        y = r * ch
        d = [f"M 0 {y:.2f}"]
        for c in range(cols):
            x0 = c * cw
            x1 = (c + 1) * cw
            mid = (x0 + x1) / 2.0
            dir_y = 1 if (r + c) % 2 == 0 else -1
            neck = cw * 0.11
            bulge_x = cw * 0.15
            tab_h = ch * 0.17 * dir_y
            d.append(f"L {mid - neck:.2f} {y:.2f}")
            d.append(
                f"C {mid - neck:.2f} {y + tab_h * 0.35:.2f}, "
                f"{mid - bulge_x:.2f} {y + tab_h:.2f}, "
                f"{mid:.2f} {y + tab_h:.2f}"
            )
            d.append(
                f"C {mid + bulge_x:.2f} {y + tab_h:.2f}, "
                f"{mid + neck:.2f} {y + tab_h * 0.35:.2f}, "
                f"{mid + neck:.2f} {y:.2f}"
            )
            d.append(f"L {x1:.2f} {y:.2f}")
        paths.append(" ".join(d))

    # Vertical internal edges: c = 1..cols-1, r = 0..rows-1
    for c in range(1, cols):
        x = c * cw
        d = [f"M {x:.2f} 0"]
        for r in range(rows):
            y0 = r * ch
            y1 = (r + 1) * ch
            mid = (y0 + y1) / 2.0
            dir_x = 1 if (r + c) % 2 == 1 else -1
            neck = ch * 0.11
            bulge_y = ch * 0.15
            tab_w = cw * 0.17 * dir_x
            d.append(f"L {x:.2f} {mid - neck:.2f}")
            d.append(
                f"C {x + tab_w * 0.35:.2f} {mid - neck:.2f}, "
                f"{x + tab_w:.2f} {mid - bulge_y:.2f}, "
                f"{x + tab_w:.2f} {mid:.2f}"
            )
            d.append(
                f"C {x + tab_w:.2f} {mid + bulge_y:.2f}, "
                f"{x + tab_w * 0.35:.2f} {mid + neck:.2f}, "
                f"{x:.2f} {mid + neck:.2f}"
            )
            d.append(f"L {x:.2f} {y1:.2f}")
        paths.append(" ".join(d))

    halo = "\n    ".join(
        f'<path d="{p}" fill="none" stroke="rgba(255,255,255,0.8)" stroke-width="0.72" stroke-linecap="round" />'
        for p in paths
    )
    cuts = "\n    ".join(
        f'<path d="{p}" fill="none" stroke="#1b1215" stroke-width="0.38" stroke-dasharray="2.2 1.6" stroke-linecap="round" />'
        for p in paths
    )
    return f"""<svg class="jigsaw-overlay" viewBox="0 0 {width:.2f} {height:.2f}" xmlns="http://www.w3.org/2000/svg" aria-label="Střihové linie puzzle 12 dílků">
    {halo}
    {cuts}
  </svg>"""


def build_hana_html(qr_hana: str) -> str:
    jigsaw_svg = build_jigsaw_svg()
    return f"""<!DOCTYPE html>
<html lang="cs">
<head>
  <meta charset="UTF-8" />
  <title>Vánoční poukaz a puzzle — Operace HANA (pro Žabičku Evičku)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600;1,700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    @page {{
      size: A4 portrait;
      margin: 0;
    }}
    * {{
      box-sizing: border-box;
      -webkit-print-color-adjust: exact !important;
      print-color-adjust: exact !important;
    }}
    body {{
      margin: 0;
      background: #d8d0c5;
      font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
      color: #241418;
    }}
    .sheet {{
      width: 210mm;
      height: 297mm;
      margin: 0 auto;
      position: relative;
      overflow: hidden;
      page-break-after: always;
      break-after: page;
    }}
    .sheet:last-child {{
      page-break-after: auto;
      break-after: auto;
    }}
    @media screen {{
      .sheet {{
        margin: 14px auto;
        box-shadow: 0 18px 45px rgba(0, 0, 0, 0.25);
      }}
    }}

    /* ============ PAGE 1: CHRISTMAS VOUCHER ============ */
    .voucher-sheet {{
      background:
        radial-gradient(circle at 18% 12%, rgba(214, 169, 82, 0.2), transparent 42%),
        radial-gradient(circle at 86% 85%, rgba(29, 77, 58, 0.35), transparent 48%),
        linear-gradient(160deg, #3b0e1b 0%, #230811 55%, #16050b 100%);
      padding: 11mm;
      display: flex;
    }}

    .voucher-card {{
      width: 100%;
      height: 100%;
      background: #fbf6ec;
      border-radius: 5mm;
      border: 1.2mm solid #c9993e;
      padding: 6mm;
      position: relative;
      display: flex;
      flex-direction: column;
    }}

    .voucher-inner {{
      width: 100%;
      height: 100%;
      border: 0.45mm solid rgba(110, 22, 41, 0.32);
      border-radius: 3mm;
      padding: 8mm 10mm 7mm;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
    }}

    .corner-star {{
      position: absolute;
      color: #c9993e;
      font-size: 16pt;
      line-height: 1;
    }}
    .cs-tl {{ top: 3mm; left: 4mm; }}
    .cs-tr {{ top: 3mm; right: 4mm; }}
    .cs-bl {{ bottom: 3mm; left: 4mm; }}
    .cs-br {{ bottom: 3mm; right: 4mm; }}

    .v-header {{
      text-align: center;
    }}
    .v-kicker {{
      display: inline-block;
      background: #6e1629;
      color: #f6e1b2;
      font-size: 8.5pt;
      font-weight: 700;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      padding: 2mm 5.5mm;
      border-radius: 99px;
      margin-bottom: 3.5mm;
    }}
    .v-title {{
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 42pt;
      font-weight: 700;
      line-height: 0.96;
      color: #3a0c18;
      margin: 0;
    }}
    .v-title span {{
      color: #a8761f;
      font-style: italic;
    }}
    .v-sub {{
      font-size: 10.5pt;
      font-weight: 600;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: #1d4d3a;
      margin: 2.5mm 0 0;
    }}

    .v-photo-frame {{
      margin: 5mm 0 4.5mm;
      position: relative;
      border-radius: 3.5mm;
      overflow: hidden;
      border: 0.9mm solid #c9993e;
      height: 82mm;
      background: #14080c;
    }}
    .v-photo-frame img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center 22%;
      display: block;
    }}
    .v-photo-caption {{
      position: absolute;
      left: 0;
      right: 0;
      bottom: 0;
      background: linear-gradient(transparent, rgba(20, 5, 10, 0.88));
      color: #fbf6ec;
      padding: 7mm 5mm 3mm;
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      font-size: 8.5pt;
    }}
    .v-stamp {{
      position: absolute;
      top: 4mm;
      right: 4mm;
      background: rgba(152, 22, 42, 0.93);
      color: #fff6e0;
      border: 0.5mm solid #f3d285;
      border-radius: 2mm;
      padding: 1.5mm 3.5mm;
      font-size: 8pt;
      font-weight: 800;
      letter-spacing: 0.08em;
      transform: rotate(3.5deg);
    }}

    .v-letter {{
      background: #f5ecdc;
      border-left: 1.3mm solid #c9993e;
      border-radius: 2.5mm;
      padding: 4.5mm 5.5mm;
      font-size: 10pt;
      line-height: 1.52;
      color: #2b191d;
    }}
    .v-letter p {{ margin: 0 0 2.5mm; }}
    .v-letter p:last-child {{ margin-bottom: 0; }}
    .v-letter strong {{ color: #5b1021; }}

    .v-steps {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 3.5mm;
      margin: 4.5mm 0;
    }}
    .v-step {{
      background: #fffdf8;
      border: 0.4mm solid rgba(201, 153, 62, 0.5);
      border-radius: 3mm;
      padding: 3.5mm 3.5mm;
      text-align: center;
    }}
    .v-step .ic {{
      font-size: 16pt;
      margin-bottom: 1mm;
    }}
    .v-step .st-t {{
      font-size: 8.5pt;
      font-weight: 800;
      color: #4a0e1d;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      margin-bottom: 1mm;
    }}
    .v-step .st-d {{
      font-size: 8pt;
      line-height: 1.38;
      color: #5b4349;
    }}

    .v-footer {{
      border-top: 0.45mm dashed rgba(110, 22, 41, 0.3);
      padding-top: 3.5mm;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 4mm;
    }}
    .v-sign {{
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 14pt;
      color: #3a0c18;
      line-height: 1.25;
    }}
    .v-sign small {{
      display: block;
      font-family: 'Plus Jakarta Sans', sans-serif;
      font-size: 7.8pt;
      color: #6b5258;
      margin-top: 1mm;
    }}
    .v-backup {{
      display: flex;
      align-items: center;
      gap: 2.5mm;
      background: #fffdf8;
      border: 0.35mm solid rgba(110, 22, 41, 0.2);
      border-radius: 2mm;
      padding: 1.8mm 2.4mm;
    }}
    .v-backup .qr-svg {{
      width: 17mm;
      height: 17mm;
      display: block;
    }}
    .v-backup-txt {{
      font-size: 6.5pt;
      line-height: 1.3;
      color: #6e585d;
      max-width: 28mm;
    }}

    /* ============ PAGE 2: 12-PIECE JIGSAW PUZZLE ============ */
    .puzzle-sheet {{
      background: #ffffff;
      padding: 10mm 12mm 12mm;
      display: flex;
      flex-direction: column;
      align-items: center;
    }}

    .cut-instructions {{
      width: 186mm;
      background: #f5efe3;
      border: 0.35mm dashed #8c6d32;
      border-radius: 2mm;
      padding: 2.2mm 4mm;
      margin-bottom: 5mm;
      font-size: 7.6pt;
      color: #4b3817;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 4mm;
    }}
    .cut-instructions .cut-meta {{
      white-space: nowrap;
      flex-shrink: 0;
      font-weight: 700;
    }}

    .puzzle-stage {{
      width: 186mm;
      height: 250mm;
      position: relative;
      overflow: hidden;
      background:
        radial-gradient(circle at 50% 35%, #461221 0%, #240811 58%, #120408 100%);
      color: #fbf6ec;
    }}

    .puzzle-art {{
      position: absolute;
      inset: 0;
      padding: 6.5mm;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      border: 1.5mm solid #d4a64a;
    }}

    /* Stylized Divadlo na Vinohradech ticket screen mockup */
    .web-mock {{
      background: #fbf6ec;
      color: #241418;
      border-radius: 3mm;
      border: 0.7mm solid #d4a64a;
      overflow: hidden;
    }}
    .web-bar {{
      background: #3a0d19;
      color: #f4dca1;
      padding: 2mm 3.5mm;
      font-size: 7.5pt;
      font-weight: 600;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}
    .web-url {{
      background: rgba(255, 255, 255, 0.12);
      padding: 0.8mm 2.8mm;
      border-radius: 99px;
      font-family: monospace;
      font-size: 6.8pt;
      color: #fff6df;
    }}
    .web-body {{
      padding: 3.5mm 4.5mm;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 4mm;
    }}
    .web-title {{
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 20pt;
      font-weight: 700;
      line-height: 1;
      color: #490d1b;
    }}
    .web-sub {{
      font-size: 7.8pt;
      color: #634950;
      margin-top: 1mm;
    }}
    .soldout-badge {{
      background: #a5162c;
      color: #fffaf0;
      border: 0.6mm solid #e7c06a;
      border-radius: 2mm;
      padding: 2mm 3.5mm;
      text-align: center;
      transform: rotate(-3deg);
      flex-shrink: 0;
    }}
    .soldout-badge strong {{
      display: block;
      font-size: 10pt;
      letter-spacing: 0.08em;
    }}
    .soldout-badge span {{
      font-size: 6.6pt;
      color: #ffe8b3;
      display: block;
    }}

    /* HANA scene photo inside puzzle */
    .pz-photo {{
      position: relative;
      height: 88mm;
      border-radius: 3mm;
      overflow: hidden;
      border: 0.9mm solid #d4a64a;
      margin: 4mm 0;
    }}
    .pz-photo img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center 20%;
      display: block;
    }}
    .pz-photo-tag {{
      position: absolute;
      bottom: 3mm;
      left: 3.5mm;
      background: rgba(24, 6, 12, 0.84);
      border: 0.4mm solid #e7c06a;
      color: #f9e7ba;
      padding: 1.5mm 3.5mm;
      border-radius: 99px;
      font-size: 8pt;
      font-weight: 700;
    }}

    /* Huge centered QR box deliberately spanning the puzzle seams! */
    .pz-qr-zone {{
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 6mm;
      background: rgba(251, 246, 236, 0.96);
      color: #241418;
      border: 1mm solid #d4a64a;
      border-radius: 4mm;
      padding: 5mm 6mm;
    }}
    .pz-qr-card {{
      background: #ffffff;
      padding: 3mm;
      border-radius: 2.5mm;
      border: 0.5mm solid #6e1629;
      flex-shrink: 0;
    }}
    .pz-qr-card .qr-svg {{
      width: 53mm;
      height: 53mm;
      display: block;
    }}
    .pz-qr-text {{
      text-align: left;
    }}
    .pz-qr-text .q-k {{
      font-size: 8pt;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: #1d4d3a;
      margin-bottom: 1.5mm;
    }}
    .pz-qr-text h3 {{
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 23pt;
      line-height: 1.02;
      margin: 0 0 2.5mm;
      color: #490d1b;
    }}
    .pz-qr-text p {{
      margin: 0;
      font-size: 8.8pt;
      line-height: 1.45;
      color: #4a353a;
    }}

    .pz-bottom {{
      text-align: center;
      padding-top: 3mm;
    }}
    .pz-bottom .big {{
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 20pt;
      font-weight: 700;
      color: #f6dfaa;
      letter-spacing: 0.03em;
    }}
    .pz-bottom .small {{
      font-size: 8.5pt;
      color: rgba(251, 246, 236, 0.85);
      margin-top: 1mm;
    }}

    .jigsaw-overlay {{
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 10;
    }}
  </style>
</head>
<body>
  <!-- STRANA 1: VÁNOČNÍ POUKAZ -->
  <section class="sheet voucher-sheet">
    <div class="voucher-card">
      <div class="voucher-inner">
        <span class="corner-star cs-tl">✦</span>
        <span class="corner-star cs-tr">✦</span>
        <span class="corner-star cs-bl">✦</span>
        <span class="corner-star cs-br">✦</span>

        <header class="v-header">
          <div class="v-kicker">🎄 Vánoční poukaz pro Žabičku Evičku 🐸👑</div>
          <h1 class="v-title">Operace <span>HANA</span></h1>
          <div class="v-sub">Divadlo na Vinohradech · Alena Mornštajnová</div>
        </header>

        <div class="v-photo-frame">
          <img src="../assets/hana-scene.jpg" alt="HANA — Divadlo na Vinohradech" />
          <div class="v-stamp">15. V MĚSÍCI · 10:00 LOV!</div>
          <div class="v-photo-caption">
            <span><strong>HANA</strong> · režie Petr Svojtka · v hlavní roli Andrea Elsnerová</span>
            <span>🎭 2 vstupenky na výběr termínu</span>
          </div>
        </div>

        <div class="v-letter">
          <p><strong>Milá Žabičko Evičko,</strong></p>
          <p>
            chtěl jsem ti pod stromeček položit hotové lístky na <strong>Hanu</strong> — jenže tohle představení
            je vyprodané rychleji než kapr 23. prosince a zmizí dřív než vanilkové rohlíčky z tajné krabice!
          </p>
          <p>
            Dobrá zpráva ale je, že <strong>každého 15. v měsíci v 10:00</strong> se otevírá online prodej na další měsíc.
            Aby Zdeněk nezaspal a ulovil nám ta nejlepší místa v sále, dostáváš k tomuto poukazu i <strong>tajné vánoční puzzle</strong>.
            Poskládej ho, naskenuj QR kód uprostřed a spusť svého osobního hlídacího psa na Zdeňka!
          </p>
        </div>

        <div class="v-steps">
          <div class="v-step">
            <div class="ic">🧩</div>
            <div class="st-t">1 · Poskládej puzzle</div>
            <div class="st-d">V obálce čeká 12 dílků. Teprve složením vyjde celý tajný QR kód!</div>
          </div>
          <div class="v-step">
            <div class="ic">⏳</div>
            <div class="st-t">2 · Spusť odpočet</div>
            <div class="st-d">Naskenuj QR a otevři si živý odpočet do dalšího 15. v 10:00 + alarm.</div>
          </div>
          <div class="v-step">
            <div class="ic">🔔</div>
            <div class="st-t">3 · Pošťouchni Zdeňka</div>
            <div class="st-d">Jedním kliknutím mi pošli připomínku, ať žhavím myš a platební kartu!</div>
          </div>
        </div>

        <footer class="v-footer">
          <div class="v-sign">
            Veselé Vánoce, lásko! Těším se na náš divadelní večer 🥂 — <strong>Zdeněk</strong>
            <small>Platí pro 2 vstupenky na představení HANA (Divadlo na Vinohradech) v termínu podle našeho výběru.</small>
          </div>
          <div class="v-backup">
            {qr_hana}
            <div class="v-backup-txt">
              <strong>Záchranný QR</strong><br />
              Jen kdyby nějaký dílek puzzle utekl pod gauč!
            </div>
          </div>
        </footer>
      </div>
    </div>
  </section>

  <!-- STRANA 2: VYSTŘIHOVACÍ PUZZLE (12 DÍLKŮ) -->
  <section class="sheet puzzle-sheet">
    <div class="cut-instructions">
      <span>✂️ <strong>Pro Zdeňka (před zabalením tento horní pruh odstřihni):</strong> Rozstříhej obraz podél tečkovaných linií na 12 dílků puzzle a nasypej do obálky.</span>
      <span class="cut-meta">3 × 4 dílky · QR ECC-H</span>
    </div>

    <div class="puzzle-stage">
      <div class="puzzle-art">
        <!-- Mockup of the HANA tickets webpage -->
        <div class="web-mock">
          <div class="web-bar">
            <span>🎭 DIVADLO NA VINOHRADECH · VSTUPENKY</span>
            <span class="web-url">divadlonavinohradech.com/vstupenky-na-predstaveni/HANA</span>
          </div>
          <div class="web-body">
            <div>
              <div class="web-title">HANA — Alena Mornštajnová</div>
              <div class="web-sub">Předprodej na další měsíc startuje každého <strong>15. v 10:00</strong> · Buď ve střehu, Zdeňku!</div>
            </div>
            <div class="soldout-badge">
              <strong>VYPRODÁNO!</strong>
              <span>… ale 15. lovíme!</span>
            </div>
          </div>
        </div>

        <!-- Iconic HANA theatre photo -->
        <div class="pz-photo">
          <img src="../assets/hana-scene.jpg" alt="HANA — scéna z představení" />
          <div class="pz-photo-tag">✨ Andrea Elsnerová v titulní roli · Vánoce pro Žabičku Evičku 🐸👑</div>
        </div>

        <!-- Central QR split across puzzle seams -->
        <div class="pz-qr-zone">
          <div class="pz-qr-card">
            {qr_hana}
          </div>
          <div class="pz-qr-text">
            <div class="q-k">🎄 Gratuluji, složeno!</div>
            <h3>Naskenuj hlídacího psa na Zdeňka</h3>
            <p>
              Tento QR kód otevírá tvůj živý odpočet do <strong>15. v měsíci v 10:00</strong>,
              alarm do kalendáře a tlačítko <strong>„Pošťouchnout Zdeňka“</strong>,
              aby nezapomněl koupit naše dvě vstupenky na Hanu!
            </p>
          </div>
        </div>

        <!-- Festive bottom ribbon -->
        <div class="pz-bottom">
          <div class="big">★ VESELÉ VÁNOCE, ŽABIČKO EVIČKO ★</div>
          <div class="small">S láskou k Vánocům připravil Zdeněk · Operace HANA · Divadlo na Vinohradech</div>
        </div>
      </div>

      {jigsaw_svg}
    </div>
  </section>
</body>
</html>
"""


def build_vecere_html(qr_vecere: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="cs">
<head>
  <meta charset="UTF-8" />
  <title>Vánoční gastro-poukaz 50/50 — Filema vs. U Matěje (pro Žabičku Evičku)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600;1,700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    @page {{
      size: A4 landscape;
      margin: 0;
    }}
    * {{
      box-sizing: border-box;
      -webkit-print-color-adjust: exact !important;
      print-color-adjust: exact !important;
    }}
    body {{
      margin: 0;
      background: #d8d0c5;
      font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
      color: #1f1a17;
    }}
    .sheet {{
      width: 297mm;
      height: 210mm;
      margin: 0 auto;
      position: relative;
      overflow: hidden;
      background: linear-gradient(135deg, #0f3a59 0%, #1c1816 50%, #153928 100%);
      padding: 8.5mm;
      display: flex;
    }}
    @media screen {{
      .sheet {{
        margin: 14px auto;
        box-shadow: 0 18px 45px rgba(0, 0, 0, 0.28);
      }}
    }}

    .outer-frame {{
      width: 100%;
      height: 100%;
      border-radius: 5mm;
      border: 1.2mm solid #d8ab51;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      background: #fbf7ef;
      position: relative;
    }}

    /* TOP RIBBON */
    .top-ribbon {{
      background: linear-gradient(90deg, #10456b 0%, #5b1424 50%, #194732 100%);
      color: #fff8ea;
      padding: 4mm 8mm;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 0.9mm solid #d8ab51;
      flex-shrink: 0;
    }}
    .top-ribbon .left-tag, .top-ribbon .right-tag {{
      font-size: 8.2pt;
      font-weight: 700;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: #f6dfaa;
    }}
    .top-ribbon .center-title {{
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 20.5pt;
      font-weight: 700;
      letter-spacing: 0.02em;
      line-height: 1.05;
      text-align: center;
    }}

    /* 50/50 SPLIT BODY */
    .split-body {{
      flex: 1;
      display: grid;
      grid-template-columns: 1fr 1fr;
      position: relative;
    }}

    .half {{
      padding: 6.5mm 10mm 5.5mm;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
    }}

    .half-filema {{
      background:
        radial-gradient(circle at 18% 15%, rgba(28, 121, 181, 0.12), transparent 55%),
        linear-gradient(180deg, #f3f9fd 0%, #e5f1f9 100%);
      padding-right: 30mm;
      border-right: 0.5mm dashed rgba(180, 134, 48, 0.6);
    }}

    .half-umateje {{
      background:
        radial-gradient(circle at 82% 15%, rgba(30, 92, 62, 0.13), transparent 55%),
        linear-gradient(180deg, #f4f9f5 0%, #e6f0e9 100%);
      padding-left: 30mm;
    }}

    .r-pill {{
      display: inline-block;
      font-size: 7.8pt;
      font-weight: 800;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      padding: 1.4mm 3.8mm;
      border-radius: 99px;
      margin-bottom: 2mm;
    }}
    .half-filema .r-pill {{
      background: #145380;
      color: #ffffff;
    }}
    .half-umateje .r-pill {{
      background: #1d4d38;
      color: #f8e5ba;
    }}

    .r-name {{
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 27pt;
      font-weight: 700;
      line-height: 0.98;
      margin: 0 0 1.2mm;
    }}
    .half-filema .r-name {{ color: #0e4166; }}
    .half-umateje .r-name {{ color: #163d2c; }}

    .r-sub {{
      font-size: 8.6pt;
      font-style: italic;
      color: #4f4b47;
      margin: 0 0 3.5mm;
    }}

    /* Photo collage per half */
    .photo-duo {{
      position: relative;
      height: 54mm;
      margin-bottom: 3.5mm;
    }}
    .photo-main {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      border-radius: 3.5mm;
      display: block;
      border: 0.7mm solid #d8ab51;
    }}
    .photo-inset {{
      position: absolute;
      bottom: -3mm;
      width: 25mm;
      height: 25mm;
      border-radius: 50%;
      object-fit: cover;
      border: 1mm solid #fbf7ef;
      outline: 0.5mm solid #d8ab51;
    }}
    .half-filema .photo-inset {{ left: 3mm; }}
    .half-umateje .photo-inset {{ right: 3mm; }}

    .menu-list {{
      list-style: none;
      padding: 0;
      margin: 2mm 0 0;
      display: grid;
      gap: 1.8mm;
    }}
    .menu-list li {{
      font-size: 8.4pt;
      line-height: 1.34;
      color: #2c2520;
      display: flex;
      align-items: flex-start;
      gap: 2mm;
    }}
    .menu-list .dot {{
      font-weight: 800;
      flex-shrink: 0;
    }}
    .half-filema .dot {{ color: #145380; }}
    .half-umateje .dot {{ color: #1d4d38; }}

    .r-foot {{
      font-size: 7.5pt;
      color: #5d554e;
      margin-top: 2mm;
      font-weight: 600;
    }}

    /* CENTER FLOATING MEDALLION WITH QR CODE */
    .center-medallion {{
      position: absolute;
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      width: 52mm;
      background: linear-gradient(180deg, #fffdf8 0%, #f7ebd2 100%);
      border: 1.1mm solid #c89535;
      outline: 1.4mm solid #fbf7ef;
      border-radius: 5mm;
      padding: 3.8mm 3.5mm 3.5mm;
      text-align: center;
      z-index: 5;
    }}
    .med-crown {{
      font-size: 11pt;
      font-weight: 800;
      color: #6e1629;
      letter-spacing: 0.06em;
      margin-bottom: 1.2mm;
    }}
    .med-vs {{
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 14.5pt;
      font-weight: 700;
      color: #361018;
      line-height: 1.05;
      margin-bottom: 2.5mm;
    }}
    .med-qr-box {{
      background: #ffffff;
      border: 0.5mm solid rgba(110, 22, 41, 0.3);
      border-radius: 2.5mm;
      padding: 2mm;
      display: inline-block;
      margin-bottom: 2mm;
    }}
    .med-qr-box .qr-svg {{
      width: 34mm;
      height: 34mm;
      display: block;
    }}
    .med-cta {{
      font-size: 7.4pt;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: #6e1629;
      line-height: 1.3;
    }}
    .med-sub {{
      font-size: 6.9pt;
      color: #5a463c;
      margin-top: 0.8mm;
      line-height: 1.3;
    }}

    /* BOTTOM GOLDEN PROMISE STRIP */
    .bottom-strip {{
      background: linear-gradient(90deg, #3c0e1b 0%, #5a1527 50%, #3c0e1b 100%);
      color: #fbf5e8;
      border-top: 0.9mm solid #d8ab51;
      padding: 4.5mm 10mm;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8mm;
      flex-shrink: 0;
    }}
    .promise-text {{
      font-size: 9.2pt;
      line-height: 1.44;
    }}
    .promise-text strong {{
      color: #f6dfaa;
    }}
    .promise-sign {{
      text-align: right;
      flex-shrink: 0;
      font-family: 'Cormorant Garamond', Georgia, serif;
      font-size: 16pt;
      font-style: italic;
      color: #f6dfaa;
      line-height: 1.1;
    }}
    .promise-sign span {{
      display: block;
      font-family: 'Plus Jakarta Sans', sans-serif;
      font-style: normal;
      font-size: 7.4pt;
      color: rgba(251, 245, 232, 0.82);
      margin-top: 1mm;
    }}
  </style>
</head>
<body>
  <section class="sheet">
    <div class="outer-frame">
      <!-- TOP RIBBON -->
      <header class="top-ribbon">
        <span class="left-tag">☀️ 50 % Řecké slunce</span>
        <div class="center-title">🎄 Vánoční poukaz na večeři pro Žabičku Evičku 🐸👑</div>
        <span class="right-tag">50 % Česká klasika 🌲</span>
      </header>

      <!-- 50 / 50 SPLIT -->
      <div class="split-body">
        <!-- LEFT HALF: FILEMA -->
        <div class="half half-filema">
          <div>
            <span class="r-pill">☀️ Možnost A · Středomoří</span>
            <h2 class="r-name">FILEMA Greek Cuisine</h2>
            <p class="r-sub">Kousek slunečného Řecka uprostřed zimy · Praha 5 – Košíře</p>

            <div class="photo-duo">
              <img class="photo-main" src="../assets/filema-interior.jpg" alt="Interiér řecké restaurace FILEMA" />
              <img class="photo-inset" src="../assets/filema-dish.jpg" alt="Řecké jídlo ve FILEMA" />
            </div>

            <ul class="menu-list">
              <li><span class="dot">✦</span><span><strong>Mezedes &amp; sýry:</strong> Pečená Feta v listovém těstě s medem a sezamem, Tzatziki, Taramas, Fava.</span></li>
              <li><span class="dot">✦</span><span><strong>Hlavní chody:</strong> Jehněčí Kleftiko v papíru, Moussaka, Seafood Kritharoto s ouzem i čerstvé ryby.</span></li>
              <li><span class="dot">✦</span><span><strong>Sladká tečka:</strong> Medové Loukoumades s ořechy a skořicí, křupavá Baklava se zmrzlinou.</span></li>
            </ul>
          </div>
          <div class="r-foot">📍 Musílkova 568/35, Praha 5 · filema.cz/restaurace</div>
        </div>

        <!-- RIGHT HALF: U MATĚJE -->
        <div class="half half-umateje">
          <div>
            <span class="r-pill">🌲 Možnost B · Špičková tradice</span>
            <h2 class="r-name">Restaurace U Matěje</h2>
            <p class="r-sub">Poctivá česká a rakousko-uherská kuchyně Jana Punčocháře</p>

            <div class="photo-duo">
              <img class="photo-main" src="../assets/umateje-table.jpg" alt="Stůl plný dobrot v restauraci U Matěje" />
              <img class="photo-inset" src="../assets/umateje-garden.jpg" alt="Restaurace U Matěje" />
            </div>

            <ul class="menu-list">
              <li><span class="dot">✦</span><span><strong>Legendární předkrmy:</strong> Kapří hranolky s koprovou majonézou, marinovaný losos, tvarůžkový tatarák.</span></li>
              <li><span class="dot">✦</span><span><strong>Hlavní chody:</strong> Telecí pavouček s houbovo-koprovou omáčkou, konfitovaná kachna, candát na másle.</span></li>
              <li><span class="dot">✦</span><span><strong>Sladká tečka:</strong> Tvarohové buchty s rumovou omáčkou a zmrzlinou, slavné Karamelové vejce.</span></li>
            </ul>
          </div>
          <div class="r-foot">📍 Na Hanspaulce, Praha 6 · umateje1.cz</div>
        </div>

        <!-- CENTER FLOATING QR MEDALLION -->
        <div class="center-medallion">
          <div class="med-crown">🐸 50 : 50 👑</div>
          <div class="med-vs">Rozhodne tvůj<br />gastro-kompas!</div>
          <div class="med-qr-box">
            {qr_vecere}
          </div>
          <div class="med-cta">Naskenuj QR kód</div>
          <div class="med-sub">50 vtipných otázek o cestování, horách, přírodě, literatuře &amp; jídle</div>
        </div>
      </div>

      <!-- BOTTOM GOLDEN PROMISE -->
      <footer class="bottom-strip">
        <div class="promise-text">
          <strong>Kam tě pozvu, Žabičko Evičko?</strong> Nech rozhodnout velký 50otázkový test! Vyhodnotí ti vítěznou restauraci
          i 3chodové menu přesně podle tvé chuti. <strong>A když už to zvládneš až na konec — Zdeněk to celé platí, tak si dej pořádně do nosu za odměnu! 🥂</strong>
        </div>
        <div class="promise-sign">
          Veselé Vánoce, lásko!
          <span>S láskou Zdeněk · Platí kdykoliv si vybereš</span>
        </div>
      </footer>
    </div>
  </section>
</body>
</html>
"""


def main() -> None:
    qr_hana = load_qr_svg(ASSETS / "qr-hana.svg")
    qr_vecere = load_qr_svg(ASSETS / "qr-vecere.svg")
    (TISK / "01-voucher-a-puzzle-hana.html").write_text(build_hana_html(qr_hana), encoding="utf-8")
    (TISK / "02-voucher-vecere-50-50.html").write_text(build_vecere_html(qr_vecere), encoding="utf-8")
    print("Generated both printable HTML files in", TISK)


if __name__ == "__main__":
    main()
