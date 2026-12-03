#!/usr/bin/env python3
"""
build_normalized_diagrams.py
Generates:
  1) 17 crisp standalone SVG files (00_legend + 8 UML + 8 UFD) from normalized_diagrams.mmd specs
  2) High-resolution PNG renders via Inkscape in:
       conceptual_design/report/images/diagrams/00_legend.png
       conceptual_design/report/images/diagrams/uml/01..08.png
       conceptual_design/report/images/diagrams/ufd/09..16.png
  3) Clean standalone HTML suite:
       conceptual_design/report/images/diagrams/sample_browser_diagrams.html
"""

import os
import html
import subprocess
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DIAG_ROOT = os.path.join(PROJECT_ROOT, "report", "images", "diagrams")
UML_DIR = os.path.join(DIAG_ROOT, "uml")
UFD_DIR = os.path.join(DIAG_ROOT, "ufd")
HTML_OUT = os.path.join(DIAG_ROOT, "sample_browser_diagrams.html")

os.makedirs(UML_DIR, exist_ok=True)
os.makedirs(UFD_DIR, exist_ok=True)

FONT_SANS = "Inter, 'DejaVu Sans', system-ui, -apple-system, sans-serif"
FONT_MONO = "'DejaVu Sans Mono', 'JetBrains Mono', monospace"

# =========================================================================
# Style Palette (Clean Academic / Studio Light Theme, Color Used Sparingly)
# =========================================================================
STYLES = {
    # UML Activity
    "uml_sys": ("#E0E7FF", "#4F46E5", "#312E81"),
    "uml_dec": ("#FEF9C3", "#CA8A04", "#713F12"),
    "uml_merge": ("#FFFFFF", "#475569", "#475569"),
    # UFD
    "start": ("#0F172A", "#0F172A", "#FFFFFF"),
    "screen": ("#FFFFFF", "#1D4ED8", "#1E3A8A"),
    "screen_empty": ("#FFFFFF", "#334155", "#1E293B"),
    "screen_err": ("#FEF2F2", "#DC2626", "#991B1B"),
    "screen_modal": ("#FFFFFF", "#7C3AED", "#4C1D95"),
    "screen_auth": ("#FFFBEB", "#D97706", "#92400E"),
    "screen_mod": ("#FFFFFF", "#1E293B", "#0F172A"),
    "action": ("#EFF6FF", "#2563EB", "#1E3A8A"),
    "action_pub": ("#EEF2FF", "#4F46E5", "#312E81"),
    "action_alt": ("#F8FAFC", "#64748B", "#334155"),
    "action_ok": ("#F3E8FF", "#7C3AED", "#4C1D95"),
    "action_err": ("#FEF2F2", "#DC2626", "#991B1B"),
    "dec": ("#FEF9C3", "#CA8A04", "#713F12"),
    "ok": ("#DCFCE7", "#16A34A", "#14532D"),
    "out": ("#F1F5F9", "#64748B", "#334155"),
}


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def est_text_w(text: str, font_size: float = 13.5, bold: bool = False) -> float:
    """Conservative width estimator for Inter / DejaVu Sans so boxes never clip."""
    factor = 0.60 if bold else 0.56
    wide = sum(1 for c in text if c in "MWQG@%&")
    narrow = sum(1 for c in text if c in "ijlftI1.,:;|!()[]'\" ")
    norm = len(text) - wide - narrow
    return (norm * factor + wide * 0.85 + narrow * 0.34) * font_size


class SvgCanvas:
    def __init__(self, width: int, height: int, title: str, badge: str):
        self.w = width
        self.h = height
        self.title = title
        self.badge = badge
        self.defs = []
        self.layers: Dict[str, List[str]] = {
            "bg": [],
            "frames": [],
            "edges": [],
            "nodes": [],
            "labels": [],
        }
        self._node_boxes: List[Tuple[str, float, float, float, float]] = []
        self._label_boxes: List[Tuple[str, float, float, float, float]] = []
        self._init_defs()

    def _init_defs(self):
        colors = [
            ("arrowDark", "#334155"),
            ("arrowMuted", "#64748B"),
            ("arrowGreen", "#16A34A"),
            ("arrowRed", "#DC2626"),
            ("arrowIndigo", "#4F46E5"),
            ("arrowBlue", "#2563EB"),
            ("arrowAmber", "#D97706"),
        ]
        for mid, col in colors:
            self.defs.append(
                f'<marker id="{mid}" viewBox="0 0 10 10" refX="8.5" refY="5" '
                f'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                f'<path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="{col}"/></marker>'
            )
            self.defs.append(
                f'<marker id="{mid}_open" viewBox="0 0 12 12" refX="10" refY="6" '
                f'markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
                f'<path d="M 1.5 2 L 10 6 L 1.5 10" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></marker>'
            )
        self.defs.append(
            '<marker id="generalize" viewBox="0 0 14 14" refX="13" refY="7" '
            'markerWidth="11" markerHeight="11" orient="auto-start-reverse">'
            '<path d="M 1 1.5 L 13 7 L 1 12.5 z" fill="#FFFFFF" stroke="#334155" stroke-width="1.8" stroke-linejoin="round"/></marker>'
        )

    def add(self, layer: str, elem: str):
        self.layers[layer].append(elem)

    def text_lines(
        self,
        cx: float,
        cy: float,
        lines: List[str],
        color: str = "#0F172A",
        font_size: float = 13.5,
        line_height: float = 18.0,
        bold: bool = False,
        anchor: str = "middle",
        layer: str = "nodes",
        font_family: str = FONT_SANS,
        bold_first: bool = False,
    ):
        n = len(lines)
        start_y = cy - ((n - 1) * line_height) / 2.0 + font_size * 0.36
        for i, line in enumerate(lines):
            fw = "600" if (bold or (bold_first and i == 0)) else "400"
            fs = font_size if not (bold_first and i > 0) else font_size - 1.0
            fill = color if not (bold_first and i > 0) else "#475569"
            self.add(
                layer,
                f'<text x="{cx:.1f}" y="{start_y + i * line_height:.1f}" '
                f'text-anchor="{anchor}" font-family="{font_family}" '
                f'font-size="{fs:.1f}" font-weight="{fw}" fill="{fill}">{esc(line)}</text>',
            )

    def box(
        self,
        cx: float,
        cy: float,
        lines: List[str],
        style_key: str,
        min_w: float = 150,
        min_h: float = 48,
        pad_x: float = 22,
        pad_y: float = 13,
        rx: float = 10,
        font_size: float = 13.5,
        bold: bool = False,
        bold_first: bool = False,
        left_stripe: Optional[str] = None,
        pill: bool = False,
    ) -> dict:
        fill, stroke, text_col = STYLES[style_key]
        max_lw = max(
            est_text_w(l, font_size if not (bold_first and i > 0) else font_size - 1.0, bold or (bold_first and i == 0))
            for i, l in enumerate(lines)
        )
        w = max(min_w, max_lw + pad_x * 2 + (8 if left_stripe else 0))
        lh = font_size + 5.0
        h = max(min_h, len(lines) * lh + pad_y * 2 - 4)
        x = cx - w / 2.0
        y = cy - h / 2.0
        r = h / 2.0 if pill else rx

        self.add(
            "nodes",
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
        )
        self._node_boxes.append((lines[0], x, y, x + w, y + h))
        if left_stripe:
            self.add(
                "nodes",
                f'<path d="M {x + r:.1f} {y:.1f} L {x + 7:.1f} {y:.1f} L {x + 7:.1f} {y + h:.1f} L {x + r:.1f} {y + h:.1f} '
                f'A {r:.1f} {r:.1f} 0 0 1 {x:.1f} {y + h - r:.1f} L {x:.1f} {y + r:.1f} '
                f'A {r:.1f} {r:.1f} 0 0 1 {x + r:.1f} {y:.1f} Z" fill="{left_stripe}"/>',
            )
        tx = cx + (3 if left_stripe else 0)
        self.text_lines(tx, cy, lines, color=text_col, font_size=font_size, line_height=lh, bold=bold, bold_first=bold_first)
        return self._geom(x, y, w, h, cx, cy)

    def diamond(
        self,
        cx: float,
        cy: float,
        lines: List[str],
        style_key: str = "dec",
        min_w: float = 136,
        min_h: float = 84,
        font_size: float = 13.0,
    ) -> dict:
        fill, stroke, text_col = STYLES[style_key]
        max_lw = max(est_text_w(l, font_size, True) for l in lines)
        lh = font_size + 4.0
        text_h = len(lines) * lh
        # In a diamond, width/height must give enough horizontal span at top/bottom of text box
        w = max(min_w, max_lw * 1.65 + 44)
        h = max(min_h, text_h * 1.75 + 28)
        pts = f"{cx:.1f},{cy - h/2:.1f} {cx + w/2:.1f},{cy:.1f} {cx:.1f},{cy + h/2:.1f} {cx - w/2:.1f},{cy:.1f}"
        self.add(
            "nodes",
            f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="2" stroke-linejoin="round"/>',
        )
        self._node_boxes.append((lines[0], cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
        self.text_lines(cx, cy, lines, color=text_col, font_size=font_size, line_height=lh, bold=True)
        return self._geom(cx - w / 2, cy - h / 2, w, h, cx, cy)

    def merge_diamond(self, cx: float, cy: float, size: float = 30) -> dict:
        fill, stroke, _ = STYLES["uml_merge"]
        r = size / 2.0
        pts = f"{cx:.1f},{cy - r:.1f} {cx + r:.1f},{cy:.1f} {cx:.1f},{cy + r:.1f} {cx - r:.1f},{cy:.1f}"
        self.add(
            "nodes",
            f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="2" stroke-linejoin="round"/>',
        )
        return self._geom(cx - r, cy - r, size, size, cx, cy)

    def uml_init(self, cx: float, cy: float, r: float = 14) -> dict:
        self.add("nodes", f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#0F172A"/>')
        return self._geom(cx - r, cy - r, r * 2, r * 2, cx, cy)

    def uml_final(self, cx: float, cy: float, r: float = 16) -> dict:
        self.add("nodes", f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#FFFFFF" stroke="#0F172A" stroke-width="2.5"/>')
        self.add("nodes", f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.56:.1f}" fill="#0F172A"/>')
        return self._geom(cx - r, cy - r, r * 2, r * 2, cx, cy)

    def _geom(self, x: float, y: float, w: float, h: float, cx: float, cy: float) -> dict:
        return {
            "x": x, "y": y, "w": w, "h": h, "cx": cx, "cy": cy,
            "top": (cx, y),
            "bottom": (cx, y + h),
            "left": (x, cy),
            "right": (x + w, cy),
            "top_l": (x + w * 0.30, y),
            "top_r": (x + w * 0.70, y),
            "bot_l": (x + w * 0.30, y + h),
            "bot_r": (x + w * 0.70, y + h),
            "left_t": (x, y + h * 0.30),
            "left_b": (x, y + h * 0.70),
            "right_t": (x + w, y + h * 0.30),
            "right_b": (x + w, y + h * 0.70),
        }

    def edge(
        self,
        pts: List[Tuple[float, float]],
        dashed: bool = False,
        color: str = "#334155",
        marker: str = "arrowDark",
        arrow: bool = True,
        label: Optional[str] = None,
        label_pos: Optional[Tuple[float, float]] = None,
        label_color: Optional[str] = None,
        radius: float = 10.0,
        stroke_w: float = 2.0,
    ):
        # Build rounded orthogonal SVG path
        if len(pts) < 2:
            return
        d = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
        for i in range(1, len(pts) - 1):
            p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
            v1 = (p1[0] - p0[0], p1[1] - p0[1])
            v2 = (p2[0] - p1[0], p2[1] - p1[1])
            l1 = (v1[0] ** 2 + v1[1] ** 2) ** 0.5
            l2 = (v2[0] ** 2 + v2[1] ** 2) ** 0.5
            if l1 < 1e-3 or l2 < 1e-3:
                continue
            r = min(radius, l1 / 2.0, l2 / 2.0)
            a = (p1[0] - v1[0] / l1 * r, p1[1] - v1[1] / l1 * r)
            b = (p1[0] + v2[0] / l2 * r, p1[1] + v2[1] / l2 * r)
            d.append(f"L {a[0]:.1f} {a[1]:.1f} Q {p1[0]:.1f} {p1[1]:.1f} {b[0]:.1f} {b[1]:.1f}")
        d.append(f"L {pts[-1][0]:.1f} {pts[-1][1]:.1f}")
        dash_attr = ' stroke-dasharray="6 4"' if dashed else ""
        mk_attr = f' marker-end="url(#{marker})"' if arrow else ""
        self.add(
            "edges",
            f'<path d="{" ".join(d)}" fill="none" stroke="{color}" stroke-width="{stroke_w}" '
            f'stroke-linecap="round" stroke-linejoin="round"{dash_attr}{mk_attr}/>',
        )
        if label:
            if label_pos is None:
                # Midpoint of longest segment
                best_i, best_len = 0, -1.0
                for i in range(len(pts) - 1):
                    seg_len = ((pts[i + 1][0] - pts[i][0]) ** 2 + (pts[i + 1][1] - pts[i][1]) ** 2) ** 0.5
                    if seg_len > best_len:
                        best_len = seg_len
                        best_i = i
                lx = (pts[best_i][0] + pts[best_i + 1][0]) / 2.0
                ly = (pts[best_i][1] + pts[best_i + 1][1]) / 2.0
            else:
                lx, ly = label_pos
            self.edge_label(lx, ly, label, color=label_color or color)

    def edge_label(self, cx: float, cy: float, text: str, color: str = "#334155", bg: str = "#FFFFFF", border: str = "#CBD5E1"):
        fs = 11.5
        tw = est_text_w(text, fs, True)
        pw = tw + 16
        ph = 22
        self._label_boxes.append((text, cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2))
        self.add(
            "labels",
            f'<rect x="{cx - pw/2:.1f}" y="{cy - ph/2:.1f}" width="{pw:.1f}" height="{ph:.1f}" '
            f'rx="6" fill="{bg}" stroke="{border}" stroke-width="1"/>',
        )
        self.add(
            "labels",
            f'<text x="{cx:.1f}" y="{cy + 4.0:.1f}" text-anchor="middle" '
            f'font-family="{FONT_SANS}" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>',
        )

    def check_overlaps(self) -> List[str]:
        warnings = []
        boxes = self._node_boxes
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                n1, x1a, y1a, x1b, y1b = boxes[i]
                n2, x2a, y2a, x2b, y2b = boxes[j]
                if x1a < x2b - 2 and x1b > x2a + 2 and y1a < y2b - 2 and y1b > y2a + 2:
                    warnings.append(f"NODE OVERLAP [{self.badge}]: '{n1}' vs '{n2}'")
        for ln, lx1, ly1, lx2, ly2 in self._label_boxes:
            for nn, nx1, ny1, nx2, ny2 in boxes:
                if lx1 < nx2 - 2 and lx2 > nx1 + 2 and ly1 < ny2 - 2 and ly2 > ny1 + 2:
                    warnings.append(f"LABEL-NODE OVERLAP [{self.badge}]: label '{ln}' vs node '{nn}'")
        for i in range(len(self._label_boxes)):
            for j in range(i + 1, len(self._label_boxes)):
                n1, x1a, y1a, x1b, y1b = self._label_boxes[i]
                n2, x2a, y2a, x2b, y2b = self._label_boxes[j]
                if x1a < x2b - 2 and x1b > x2a + 2 and y1a < y2b - 2 and y1b > y2a + 2:
                    warnings.append(f"LABEL-LABEL OVERLAP [{self.badge}]: '{n1}' vs '{n2}'")
        return warnings

    def stickman(self, cx: float, cy: float, label_lines: List[str], color: str = "#0F172A") -> dict:
        # Head at cy - 26, body to cy + 2, legs to cy + 22, label below
        self.add("nodes", f'<circle cx="{cx:.1f}" cy="{cy - 26:.1f}" r="11" fill="#FFFFFF" stroke="{color}" stroke-width="2.2"/>')
        self.add("nodes", f'<line x1="{cx:.1f}" y1="{cy - 15:.1f}" x2="{cx:.1f}" y2="{cy + 4:.1f}" stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>')
        self.add("nodes", f'<line x1="{cx - 14:.1f}" y1="{cy - 7:.1f}" x2="{cx + 14:.1f}" y2="{cy - 7:.1f}" stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>')
        self.add("nodes", f'<line x1="{cx:.1f}" y1="{cy + 4:.1f}" x2="{cx - 11:.1f}" y2="{cy + 21:.1f}" stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>')
        self.add("nodes", f'<line x1="{cx:.1f}" y1="{cy + 4:.1f}" x2="{cx + 11:.1f}" y2="{cy + 21:.1f}" stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>')
        self.text_lines(cx, cy + 37 + (len(label_lines) - 1) * 7, label_lines, color=color, font_size=13.0, line_height=16.0, bold=True)
        return self._geom(cx - 32, cy - 38, 64, 88, cx, cy)

    def render(self) -> str:
        # Background + header bar
        header_h = 60
        total_h = self.h
        bg = [
            f'<rect width="{self.w}" height="{total_h}" fill="#FFFFFF" rx="12"/>',
            f'<rect width="{self.w}" height="{header_h}" fill="#F8FAFC"/>',
            f'<line x1="0" y1="{header_h}" x2="{self.w}" y2="{header_h}" stroke="#E2E8F0" stroke-width="1.5"/>',
            f'<text x="28" y="38" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="#0F172A">{esc(self.title)}</text>',
        ]
        bw = est_text_w(self.badge, 12.0, True) + 24
        bx = self.w - bw - 24
        bg.append(f'<rect x="{bx:.1f}" y="16" width="{bw:.1f}" height="28" rx="8" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1.2"/>')
        bg.append(f'<text x="{bx + bw/2:.1f}" y="34.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="#1D4ED8">{esc(self.badge)}</text>')

        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {total_h}" width="{self.w}" height="{total_h}" role="img" aria-label="{esc(self.title)}">',
            "<defs>",
            *self.defs,
            "</defs>",
            *bg,
            *self.layers["bg"],
            *self.layers["frames"],
            *self.layers["edges"],
            *self.layers["nodes"],
            *self.layers["labels"],
            "</svg>",
        ]
        return "\n".join(parts)


# =========================================================================
# 0. LEGEND
# =========================================================================
def build_legend() -> SvgCanvas:
    c = SvgCanvas(1180, 650, "Notation & Visual Hierarchy Legend", "00_legend · normalized")
    # 3 Panels
    c.add("frames", '<rect x="28" y="84" width="560" height="538" rx="12" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="1.5"/>')
    c.add("frames", '<text x="48" y="114" font-family="' + FONT_SANS + '" font-size="12.5" font-weight="700" fill="#475569" letter-spacing="0.8">UFD SYMBOLS &amp; GRAMMAR (FOLLOW THE USER ONLY)</text>')

    s = c.box(165, 165, ["Start: Trigger"], "start", min_w=155, min_h=42, pill=True, bold=True)
    scr = c.box(165, 245, ["Screen · Noun phrase", "Visible UI state"], "screen", min_w=195, min_h=52, left_stripe="#1D4ED8", bold_first=True)
    act = c.box(165, 335, ["Verb phrase action", "Click / select / adjust"], "action", min_w=195, min_h=52, bold_first=True)
    dec = c.diamond(165, 442, ["Decision?", "(max 3 branches)"], "dec", min_w=165, min_h=90)
    ok = c.box(462, 396, ["Success: Goal reached"], "ok", min_w=180, min_h=44, pill=True, bold=True)
    out = c.box(462, 486, ["Way Out: Cancel / Exit"], "out", min_w=180, min_h=44, pill=True, bold=True)
    mod = c.box(462, 245, ["Screen · Modal", "Overlay context (sparingly)"], "screen_auth", min_w=195, min_h=52, left_stripe="#D97706", bold_first=True)

    c.edge([s["bottom"], scr["top"]])
    c.edge([scr["bottom"], act["top"]])
    c.edge([act["bottom"], dec["top"]])
    c.edge([scr["right"], mod["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="Overlay", label_pos=(305, 224))
    c.edge([dec["right"], (315, dec["cy"]), (315, ok["cy"]), ok["left"]], color="#16A34A", marker="arrowGreen", label="Goal", label_pos=(315, 390))
    c.edge([(dec["cx"] + dec["w"] * 0.25, dec["cy"] + dec["h"] * 0.25), (315, out["cy"]), out["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="Cancel", label_pos=(315, 480))

    c.add("labels", f'<text x="48" y="545" font-family="{FONT_SANS}" font-size="12" fill="#475569">• Max 3 outgoing branches per decision diamond (nesting allowed).</text>')
    c.add("labels", f'<text x="48" y="568" font-family="{FONT_SANS}" font-size="12" fill="#475569">• No backend internals, DB writes, or HTTP codes in UFDs.</text>')
    c.add("labels", f'<text x="48" y="591" font-family="{FONT_SANS}" font-size="12" fill="#475569">• Flow direction strictly left-to-right and top-to-bottom.</text>')

    # Right Top: Edge hierarchy
    c.add("frames", '<rect x="612" y="84" width="540" height="214" rx="12" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="1.5"/>')
    c.add("frames", '<text x="632" y="114" font-family="' + FONT_SANS + '" font-size="12.5" font-weight="700" fill="#475569" letter-spacing="0.8">EDGE VISUAL HIERARCHY</text>')
    c.edge([(640, 152), (760, 152)], color="#334155", marker="arrowDark", stroke_w=2.4)
    c.text_lines(780, 152, ["Primary / Happy Path", "Main progression along primary user goal"], anchor="start", bold_first=True, font_size=13)
    c.edge([(640, 205), (760, 205)], dashed=True, color="#64748B", marker="arrowMuted", stroke_w=2.0)
    c.text_lines(780, 205, ["Alternative / Loopback / Optional", "Branching, retries, cancel exits, or «include»"], anchor="start", bold_first=True, font_size=13)
    c.edge([(640, 258), (760, 258)], dashed=True, color="#DC2626", marker="arrowRed", stroke_w=2.0)
    c.text_lines(780, 258, ["Error / Unavailability Notice", "Blocked streams, validation retries, takedowns"], anchor="start", bold_first=True, font_size=13)

    # Right Bottom: UML 2.5 Quick Key
    c.add("frames", '<rect x="612" y="318" width="540" height="304" rx="12" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="1.5"/>')
    c.add("frames", '<text x="632" y="348" font-family="' + FONT_SANS + '" font-size="12.5" font-weight="700" fill="#475569" letter-spacing="0.8">UML 2.5 QUICK KEY (ACTIVITY, USE CASE, SEQUENCE)</text>')
    c.uml_init(658, 392, 12)
    c.text_lines(684, 392, ["Initial Node"], anchor="start", bold=True, font_size=13)
    c.uml_final(850, 392, 14)
    c.text_lines(876, 392, ["Activity Final"], anchor="start", bold=True, font_size=13)
    c.merge_diamond(1040, 392, 26)
    c.text_lines(1062, 392, ["Merge"], anchor="start", bold=True, font_size=13)

    c.box(745, 458, ["System Activity Step"], "uml_sys", min_w=210, min_h=44, bold=True)
    c.stickman(960, 456, ["Actor"], color="#0F172A")
    c.add("nodes", '<ellipse cx="1070" cy="456" rx="58" ry="24" fill="#FFFFFF" stroke="#2563EB" stroke-width="2"/>')
    c.text_lines(1070, 456, ["Use Case"], color="#1E3A8A", font_size=12.5, bold=True)

    c.edge([(642, 535), (760, 535)], dashed=True, color="#4F46E5", marker="arrowIndigo_open", label="«include»", label_pos=(701, 513), label_color="#4F46E5")
    c.text_lines(775, 535, ["Use Case Dependency"], anchor="start", font_size=12.5, bold=True)
    c.add("nodes", '<rect x="958" y="516" width="168" height="38" rx="6" fill="#FEF9C3" stroke="#CA8A04" stroke-width="1.5"/>')
    c.text_lines(1042, 535, ["Sequence Note / SLA"], color="#713F12", font_size=12, bold=True)

    c.edge([(642, 588), (760, 588)], dashed=False, color="#334155", marker="arrowDark", stroke_w=2.2)
    c.text_lines(775, 588, ["Activity Control Flow"], anchor="start", font_size=12.5, bold=True)
    c.edge([(958, 588), (1025, 588)], dashed=False, color="#334155", marker="generalize", stroke_w=1.8)
    c.text_lines(1038, 588, ["Generalization"], anchor="start", font_size=12.5, bold=True)
    return c


# =========================================================================
# 1. UML ACTIVITY-1: Passage Discovery & Filtering
# =========================================================================
def build_uml_activity_1() -> SvgCanvas:
    c = SvgCanvas(900, 930, "UML Activity-1: Passage Discovery & Filtering", "M1 · System Only")
    init = c.uml_init(450, 100)
    a1 = c.box(450, 178, ["Parse & normalize query, tags & sort options"], "uml_sys", min_w=330, bold=True)
    a2 = c.box(450, 272, ["Filter passages by query & Tier-1 (objective)", "/ Tier-2 (contextual) tags"], "uml_sys", min_w=350, bold=True)
    d1 = c.diamond(450, 388, ["Matches", "found?"], "uml_dec", min_w=160, min_h=92)

    no = c.box(210, 520, ["Prepare empty-state response"], "uml_sys", min_w=240, bold=True)
    y1 = c.box(680, 495, ["Sort passages", "(by relevance or selected order)"], "uml_sys", min_w=250, bold=True)
    y2 = c.box(680, 598, ["Prepare passage list", "(timestamps, duration & tags)"], "uml_sys", min_w=250, bold=True)

    m1 = c.merge_diamond(450, 700, 34)
    ret = c.box(450, 790, ["Return search results"], "uml_sys", min_w=230, bold=True)
    fin = c.uml_final(450, 875)

    c.edge([init["bottom"], a1["top"]])
    c.edge([a1["bottom"], a2["top"]])
    c.edge([a2["bottom"], d1["top"]])
    c.edge([d1["left"], (210, d1["cy"]), no["top"]], color="#64748B", marker="arrowMuted", label="[no]", label_pos=(295, d1["cy"]))
    c.edge([d1["right"], (680, d1["cy"]), y1["top"]], label="[yes]", label_pos=(590, d1["cy"]))
    c.edge([y1["bottom"], y2["top"]])
    c.edge([no["bottom"], (210, m1["cy"]), m1["left"]], color="#64748B", marker="arrowMuted")
    c.edge([y2["bottom"], (680, m1["cy"]), m1["right"]])
    c.edge([m1["bottom"], ret["top"]])
    c.edge([ret["bottom"], fin["top"]])
    return c


# =========================================================================
# 2. UML ACTIVITY-2: Sub-Track Playback & Auto-Looping
# =========================================================================
def build_uml_activity_2() -> SvgCanvas:
    c = SvgCanvas(980, 1040, "UML Activity-2: Sub-Track Playback & Auto-Looping", "M2 · System Only")
    init = c.uml_init(450, 100)
    a1 = c.box(450, 178, ["Fetch passage metadata", "(video ID, start & end time)"], "uml_sys", min_w=280, bold=True)
    a2 = c.box(450, 272, ["Initialize YouTube IFrame Player"], "uml_sys", min_w=280, bold=True)
    d1 = c.diamond(450, 380, ["Stream", "available?"], "uml_dec", min_w=165, min_h=92)

    e1 = c.box(195, 520, ["Return unavailability notice"], "uml_sys", min_w=220, bold=True)
    m1 = c.merge_diamond(630, 495, 34)
    a3 = c.box(630, 582, ["Seek to start time & play"], "uml_sys", min_w=250, bold=True)
    a4 = c.box(630, 672, ["Play passage until end boundary"], "uml_sys", min_w=250, bold=True)
    d2 = c.diamond(630, 778, ["Repeat", "loop?"], "uml_dec", min_w=160, min_h=90)

    mend = c.merge_diamond(450, 910, 34)
    fin = c.uml_final(450, 990)

    c.edge([init["bottom"], a1["top"]])
    c.edge([a1["bottom"], a2["top"]])
    c.edge([a2["bottom"], d1["top"]])
    c.edge([d1["left"], (195, d1["cy"]), e1["top"]], color="#DC2626", marker="arrowRed", label="[unavailable]", label_pos=(280, d1["cy"]), label_color="#DC2626")
    c.edge([e1["bottom"], (195, mend["cy"]), mend["left"]], color="#DC2626", marker="arrowRed")

    c.edge([d1["right"], (630, d1["cy"]), m1["top"]], label="[available]", label_pos=(590, d1["cy"]))
    c.edge([m1["bottom"], a3["top"]])
    c.edge([a3["bottom"], a4["top"]])
    c.edge([a4["bottom"], d2["top"]])

    # Loopback on the right (solid UML 2.5 control flow)
    c.edge(
        [d2["right"], (855, d2["cy"]), (855, m1["cy"]), m1["right"]],
        color="#4F46E5",
        marker="arrowIndigo",
        label="[end reached & loop on]",
        label_pos=(855, 635),
        label_color="#4F46E5",
    )
    c.edge(
        [d2["bottom"], (630, mend["cy"]), mend["right"]],
        label="[stopped, switched, or loop off]",
        label_pos=(630, 864),
    )
    c.edge([mend["bottom"], fin["top"]])
    return c


# =========================================================================
# 3. UML ACTIVITY-3: Save & Publish Passage
# =========================================================================
def build_uml_activity_3() -> SvgCanvas:
    c = SvgCanvas(1240, 1290, "UML Activity-3: Save & Publish Passage", "M3 · System Only · Model A")
    init = c.uml_init(480, 95)
    a1 = c.box(480, 170, ["Receive passage submission"], "uml_sys", min_w=250, bold=True)
    d1 = c.diamond(480, 275, ["Authenticated?"], "uml_dec", min_w=175, min_h=88)

    e1 = c.box(180, 415, ["Reject unauthenticated request"], "uml_sys", min_w=240, bold=True)
    a2 = c.box(695, 395, ["Validate passage data", "(4–30 s bounds, tags & private note)"], "uml_sys", min_w=295, bold=True)
    d2 = c.diamond(695, 515, ["Valid?"], "uml_dec", min_w=155, min_h=88)

    e2 = c.box(390, 645, ["Return validation error"], "uml_sys", min_w=210, bold=True)
    a3 = c.box(865, 635, ["Save passage to Personal Crate"], "uml_sys", min_w=250, bold=True)
    d3 = c.diamond(865, 745, ["Publish", "publicly?"], "uml_dec", min_w=160, min_h=88)

    a4 = c.box(1045, 875, ["Add to Public Catalog (without note)", "& update search index"], "uml_sys", min_w=280, bold=True)
    mok = c.merge_diamond(865, 985, 34)
    a5 = c.box(865, 1070, ["Return confirmation"], "uml_sys", min_w=220, bold=True)
    mend = c.merge_diamond(480, 1155, 34)
    fin = c.uml_final(480, 1235)

    c.edge([init["bottom"], a1["top"]])
    c.edge([a1["bottom"], d1["top"]])
    c.edge([d1["left"], (180, d1["cy"]), e1["top"]], color="#DC2626", marker="arrowRed", label="[no]", label_pos=(270, d1["cy"]), label_color="#DC2626")
    c.edge([e1["bottom"], (180, mend["cy"]), mend["left"]], color="#DC2626", marker="arrowRed")

    c.edge([d1["right"], (695, d1["cy"]), a2["top"]], label="[yes]", label_pos=(645, d1["cy"]))
    c.edge([a2["bottom"], d2["top"]])
    c.edge([d2["left"], (390, d2["cy"]), e2["top"]], color="#DC2626", marker="arrowRed", label="[no]", label_pos=(490, d2["cy"]), label_color="#DC2626")
    c.edge([e2["bottom"], (390, 1105), (480, 1105), mend["top"]], color="#DC2626", marker="arrowRed")

    c.edge([d2["right"], (865, d2["cy"]), a3["top"]], label="[yes]", label_pos=(830, d2["cy"]))
    c.edge([a3["bottom"], d3["top"]])

    c.edge([d3["left"], (680, d3["cy"]), (680, mok["cy"]), mok["left"]], color="#64748B", marker="arrowMuted", label="[no]", label_pos=(680, 865))
    c.edge([d3["right"], (1045, d3["cy"]), a4["top"]], label="[yes]", label_pos=(1010, d3["cy"]))
    c.edge([a4["bottom"], (1045, mok["cy"]), mok["right"]])
    c.edge([mok["bottom"], a5["top"]])
    c.edge([a5["bottom"], (865, mend["cy"]), mend["right"]])
    c.edge([mend["bottom"], fin["top"]])
    return c


# =========================================================================
# 4. UML ACTIVITY-4: Tag Moderation
# =========================================================================
def build_uml_activity_4() -> SvgCanvas:
    c = SvgCanvas(1040, 925, "UML Activity-4: Issue Moderation", "S3 · System Only")
    init = c.uml_init(520, 95)
    a1 = c.box(520, 175, ["Load queued report &", "passage details"], "uml_sys", min_w=260, bold=True)
    a2 = c.box(520, 270, ["Receive moderator decision"], "uml_sys", min_w=260, bold=True)
    d1 = c.diamond(520, 380, ["Decision?"], "uml_dec", min_w=170, min_h=92)

    no = c.box(180, 555, ["Dismiss report"], "uml_sys", min_w=190, bold=True)
    fix = c.box(520, 555, ["Update passage tags & bounds", "& re-index"], "uml_sys", min_w=250, bold=True)
    rem = c.box(860, 555, ["Remove passage from", "Public Catalog"], "uml_sys", min_w=230, bold=True)

    m1 = c.merge_diamond(520, 695, 34)
    res = c.box(520, 785, ["Mark report resolved"], "uml_sys", min_w=230, bold=True)
    fin = c.uml_final(520, 875)

    c.edge([init["bottom"], a1["top"]])
    c.edge([a1["bottom"], a2["top"]])
    c.edge([a2["bottom"], d1["top"]])

    c.edge([d1["left"], (180, d1["cy"]), no["top"]], color="#64748B", marker="arrowMuted", label="[dismiss]", label_pos=(295, d1["cy"]))
    c.edge([d1["bottom"], fix["top"]], label="[fix tags / bounds]", label_pos=(520, 470))
    c.edge([d1["right"], (860, d1["cy"]), rem["top"]], color="#DC2626", marker="arrowRed", label="[remove spam / broken source]", label_pos=(730, d1["cy"]), label_color="#DC2626")

    c.edge([no["bottom"], (180, m1["cy"]), m1["left"]], color="#64748B", marker="arrowMuted")
    c.edge([fix["bottom"], m1["top"]])
    c.edge([rem["bottom"], (860, m1["cy"]), m1["right"]], color="#DC2626", marker="arrowRed")
    c.edge([m1["bottom"], res["top"]])
    c.edge([res["bottom"], fin["top"]])
    return c


# =========================================================================
# 5. UML USE CASE DIAGRAM
# =========================================================================
def build_uml_use_case() -> SvgCanvas:
    c = SvgCanvas(1280, 1020, "UML Use Case Diagram — Sample Browser (Model A)", "UML 2.5 · Use Case")

    # System boundary
    c.add("frames", '<rect x="275" y="84" width="720" height="908" rx="14" fill="#F8FAFC" stroke="#334155" stroke-width="2.2"/>')
    c.add("frames", '<rect x="275" y="84" width="720" height="40" rx="14" fill="#E2E8F0"/>')
    c.add("frames", '<rect x="275" y="110" width="720" height="14" fill="#E2E8F0"/>')
    c.add("frames", f'<text x="635" y="111" text-anchor="middle" font-family="{FONT_SANS}" font-size="15.5" font-weight="700" fill="#0F172A">Sample Browser</text>')

    # Left Actors
    act_unauth = c.stickman(115, 225, ["Unauthorized", "User"])
    act_auth = c.stickman(115, 535, ["Authorized", "User"])
    act_mod = c.stickman(115, 815, ["Moderator"])

    ovals_spec = [
        ("UC3", "Authenticate", 160),
        ("UC1", "Discover & filter passages", 238),
        ("UC2", "Audition & auto-loop passage", 316),
        ("UC4", "Save passage to crate", 392),
        ("UC6", "Publish passage", 524),
        ("UC7", "Manage personal crate", 604),
        ("UC8", "Report passage issue", 684),
        ("UC9", "Moderate reported issues", 778),
        ("UC10", "Seed initial catalog", 866),
    ]
    c.add("nodes", '<rect x="1055" y="282" width="195" height="68" rx="10" fill="#EFF6FF" stroke="#2563EB" stroke-width="2"/>')
    c.text_lines(1152.5, 316, ["«system»", "YouTube IFrame API"], color="#1E3A8A", font_size=13.5, bold=True)
    ext_left = (1055, 316)

    ovals = {}
    cx_col1 = 465
    for uid, label, cy in ovals_spec:
        rx = max(135, est_text_w(label, 13.0, True) / 2.0 + 34)
        ry = 28
        c.add("nodes", f'<ellipse cx="{cx_col1}" cy="{cy}" rx="{rx:.1f}" ry="{ry}" fill="#FFFFFF" stroke="#2563EB" stroke-width="2"/>')
        c.text_lines(cx_col1, cy, [label], color="#1E3A8A", font_size=13.0, bold=True)
        ovals[uid] = {
            "left": (cx_col1 - rx, cy),
            "right": (cx_col1 + rx, cy),
            "top": (cx_col1, cy - ry),
            "bottom": (cx_col1, cy + ry),
            "cx": cx_col1,
            "cy": cy,
        }

    # UC5 on right column inside boundary
    uc5_cx, uc5_cy = 875, 538
    uc5_rx, uc5_ry = 98, 32
    c.add("nodes", f'<ellipse cx="{uc5_cx}" cy="{uc5_cy}" rx="{uc5_rx}" ry="{uc5_ry}" fill="#EEF2FF" stroke="#4F46E5" stroke-width="2.2"/>')
    c.text_lines(uc5_cx, uc5_cy, ["Tag passage"], color="#312E81", font_size=13.5, bold=True)
    uc5 = {"left": (uc5_cx - uc5_rx, uc5_cy), "top": (uc5_cx, uc5_cy - uc5_ry), "bottom": (uc5_cx, uc5_cy + uc5_ry)}

    def assoc(p1, p2, col="#334155"):
        c.add("edges", f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="{col}" stroke-width="1.8"/>')

    # Unauthorized User -> UC3, UC1, UC2
    assoc((147, 215), ovals["UC3"]["left"])
    assoc((147, 225), ovals["UC1"]["left"])
    assoc((147, 235), ovals["UC2"]["left"])

    # Authorized User -> UC1, UC2, UC4, UC6, UC7, UC8
    c.edge([(147, 505), (212, 505), (212, 245), (ovals["UC1"]["left"][0], 245)], arrow=False, color="#334155", stroke_w=1.8)
    c.edge([(147, 515), (226, 515), (226, 322), (ovals["UC2"]["left"][0], 322)], arrow=False, color="#334155", stroke_w=1.8)
    assoc((147, 525), ovals["UC4"]["left"])
    assoc((147, 535), ovals["UC6"]["left"])
    assoc((147, 545), ovals["UC7"]["left"])
    assoc((147, 555), ovals["UC8"]["left"])

    # Moderator --|> Authorized User (UML generalization)
    c.edge([(115, 772), (115, 604)], color="#334155", marker="generalize", stroke_w=1.8)

    # Moderator -> UC9, UC10
    assoc((147, 808), ovals["UC9"]["left"])
    assoc((147, 822), ovals["UC10"]["left"])

    # UC2 --- External YouTube IFrame API
    assoc(ovals["UC2"]["right"], ext_left, col="#2563EB")

    # <<extend>> from Publish passage (UC6) to Save passage to crate (UC4)
    c.edge(
        [ovals["UC6"]["top"], ovals["UC4"]["bottom"]],
        dashed=True, color="#4F46E5", marker="arrowIndigo_open",
        label="«extend»", label_pos=(518, 458), label_color="#4F46E5",
    )

    # <<include>> links to UC5 (distinct non-overlapping channels)
    c.edge(
        [ovals["UC4"]["right"], (uc5_cx, ovals["UC4"]["cy"]), uc5["top"]],
        dashed=True, color="#4F46E5", marker="arrowIndigo_open",
        label="«include»", label_pos=(745, ovals["UC4"]["cy"]), label_color="#4F46E5",
    )
    c.edge(
        [ovals["UC6"]["right"], (695, ovals["UC6"]["cy"]), (695, uc5_cy), uc5["left"]],
        dashed=True, color="#4F46E5", marker="arrowIndigo_open",
        label="«include»", label_pos=(695, 538), label_color="#4F46E5",
    )
    c.edge(
        [ovals["UC10"]["right"], (uc5_cx, ovals["UC10"]["cy"]), uc5["bottom"]],
        dashed=True, color="#4F46E5", marker="arrowIndigo_open",
        label="«include»", label_pos=(875, 725), label_color="#4F46E5",
    )
    return c


# =========================================================================
# SEQUENCE DIAGRAM BUILDER
# =========================================================================
def build_sequence_diagram(
    width: int,
    title: str,
    badge: str,
    participants: List[dict],
    events: List[dict],
) -> SvgCanvas:
    # First compute required height from events
    y = 198
    row_ys = []
    for ev in events:
        kind = ev["kind"]
        if kind == "msg":
            row_ys.append(y)
            y += 56
        elif kind == "note":
            row_ys.append(y)
            y += 58
        elif kind == "block_start":
            row_ys.append(y)
            y += 42
        elif kind == "block_else":
            row_ys.append(y)
            y += 38
        elif kind == "block_end":
            row_ys.append(y)
            y += 28
        elif kind == "deactivate":
            row_ys.append(y)
    bottom_y = y + 48
    c = SvgCanvas(width, bottom_y + 30, title, badge)

    xs = {p["id"]: p["x"] for p in participants}

    # Lifelines (actor lifeline starts strictly below "User" text label)
    for p in participants:
        px = p["x"]
        y1_line = 172 if p.get("actor") else 144
        c.add("frames", f'<line x1="{px}" y1="{y1_line}" x2="{px}" y2="{bottom_y - 10}" stroke="#94A3B8" stroke-width="1.6" stroke-dasharray="6 5"/>')
        if p.get("actor"):
            c.stickman(px, 114, [p["label"]])
        else:
            pw = max(145, est_text_w(p["label"], 13.5, True) + 34)
            c.add("nodes", f'<rect x="{px - pw/2:.1f}" y="94" width="{pw:.1f}" height="48" rx="10" fill="#FFFFFF" stroke="#1E293B" stroke-width="2"/>')
            c.text_lines(px, 118, [p["label"]], color="#0F172A", font_size=13.5, bold=True)
            # Bottom lifeline mirror box
            c.add("nodes", f'<rect x="{px - pw/2:.1f}" y="{bottom_y - 10}" width="{pw:.1f}" height="32" rx="8" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.5"/>')
            c.text_lines(px, bottom_y + 6, [p["label"]], color="#475569", font_size=12.0, bold=True)

    # First pass: collect block frames, activation bars, notes, and messages
    block_stack = []
    active_starts: Dict[str, float] = {}
    act_bars: List[Tuple[str, float, float]] = []
    last_arrow_y = 198.0

    for ev, ry in zip(events, row_ys):
        kind = ev["kind"]
        if kind == "block_start":
            block_stack.append({"ev": ev, "y0": ry, "elses": []})
        elif kind == "block_else":
            block_stack[-1]["elses"].append((ry, ev["cond"]))
        elif kind == "block_end":
            blk = block_stack.pop()
            b_ev = blk["ev"]
            x0, x1 = b_ev["x0"], b_ev["x1"]
            y0, y1 = blk["y0"], ry
            fill = b_ev.get("fill", "#F8FAFC")
            fill_op = b_ev.get("fill_op", "0.70")
            stroke = b_ev.get("stroke", "#64748B")
            c.add("frames", f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="8" fill="{fill}" fill-opacity="{fill_op}" stroke="{stroke}" stroke-width="1.6"/>')
            # Corner pentagon tag
            tag = b_ev["tag"]
            tw = est_text_w(tag, 12.0, True) + 22
            c.add("frames", f'<path d="M {x0} {y0} L {x0 + tw:.1f} {y0} L {x0 + tw:.1f} {y0 + 18} L {x0 + tw - 8:.1f} {y0 + 25} L {x0} {y0 + 25} Z" fill="{stroke}"/>')
            c.add("frames", f'<text x="{x0 + 10}" y="{y0 + 16.5}" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#FFFFFF">{esc(tag)}</text>')
            if b_ev.get("cond"):
                ctext = f"[{b_ev['cond']}]"
                cw = est_text_w(ctext, 11.5, True) + 12
                c.add("labels", f'<rect x="{x0 + tw + 6:.1f}" y="{y0 + 3:.1f}" width="{cw:.1f}" height="20" rx="4" fill="#FFFFFF" fill-opacity="0.92"/>')
                c.add("labels", f'<text x="{x0 + tw + 12:.1f}" y="{y0 + 17}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="#334155">{esc(ctext)}</text>')
            for ey, econd in blk["elses"]:
                c.add("frames", f'<line x1="{x0}" y1="{ey}" x2="{x1}" y2="{ey}" stroke="{stroke}" stroke-width="1.4" stroke-dasharray="6 4"/>')
                etext = f"[{econd}]"
                ew = est_text_w(etext, 11.5, True) + 12
                c.add("labels", f'<rect x="{x0 + 8:.1f}" y="{ey + 4:.1f}" width="{ew:.1f}" height="20" rx="4" fill="#FFFFFF" fill-opacity="0.92"/>')
                c.add("labels", f'<text x="{x0 + 14}" y="{ey + 18}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="#334155">{esc(etext)}</text>')
        elif kind == "note":
            nx0 = xs[ev["p1"]] - 65
            nx1 = xs[ev["p2"]] + 65
            nw = nx1 - nx0
            c.add("nodes", f'<rect x="{nx0}" y="{ry}" width="{nw}" height="38" rx="6" fill="#FEF9C3" stroke="#CA8A04" stroke-width="1.5"/>')
            c.text_lines((nx0 + nx1) / 2.0, ry + 19, [ev["text"]], color="#713F12", font_size=12.0, bold=True)
        elif kind == "deactivate":
            for pid in ev["participants"]:
                if pid in active_starts:
                    act_bars.append((pid, active_starts.pop(pid), ry - 6))
        elif kind == "msg":
            y_arrow = ry + 18
            last_arrow_y = y_arrow
            for pid in ev.get("activate", []):
                if pid not in active_starts:
                    active_starts[pid] = y_arrow

            p_from, p_to = ev["from"], ev["to"]
            x_from = xs[p_from]
            x_to = xs[p_to]
            dir_s = 1 if x_to > x_from else -1
            off_from = 6 if (p_from in active_starts or p_from in ev.get("deactivate", [])) else 2
            off_to = 6 if (p_to in active_starts or p_to in ev.get("deactivate", [])) else 2

            dashed = ev.get("dashed", False)
            is_async = ev.get("async", False)
            if dashed:
                col = ev.get("color", "#475569")
                mk = ev.get("marker", "arrowMuted_open")
            elif is_async:
                col = ev.get("color", "#0F172A")
                mk = ev.get("marker", "arrowDark_open")
            else:
                col = ev.get("color", "#0F172A")
                mk = ev.get("marker", "arrowDark")

            c.edge([(x_from + dir_s * off_from, y_arrow), (x_to - dir_s * off_to, y_arrow)], dashed=dashed, color=col, marker=mk, stroke_w=1.8)
            lx = (x_from + x_to) / 2.0
            c.edge_label(lx, ry + 2, ev["text"], color=col, bg="#FFFFFF", border="#E2E8F0")

            for pid in ev.get("deactivate", []):
                if pid in active_starts:
                    act_bars.append((pid, active_starts.pop(pid), y_arrow))

    for pid, y_s in active_starts.items():
        act_bars.append((pid, y_s, last_arrow_y + 10))

    # Draw activation bars on 'frames' layer (above fragment boxes & lifelines, behind edges)
    for pid, y_s, y_e in act_bars:
        px = xs[pid]
        h_bar = max(18.0, y_e - y_s)
        c.add("frames", f'<rect x="{px - 6:.1f}" y="{y_s:.1f}" width="12" height="{h_bar:.1f}" rx="3" fill="#EFF6FF" stroke="#334155" stroke-width="1.5"/>')

    return c


def build_uml_sequence_1() -> SvgCanvas:
    parts = [
        {"id": "user", "label": "User", "x": 110, "actor": True},
        {"id": "ui", "label": "Discovery UI", "x": 385},
        {"id": "api", "label": "Backend API", "x": 715},
        {"id": "db", "label": "Database", "x": 1005},
    ]
    events = [
        {"kind": "msg", "from": "user", "to": "ui", "text": "enter query, tags & sort options", "activate": ["ui"]},
        {"kind": "msg", "from": "ui", "to": "api", "text": "GET /passages?q=...&tags=...&sort=...", "activate": ["api"]},
        {"kind": "msg", "from": "api", "to": "db", "text": "query matching passages & sort", "activate": ["db"]},
        {"kind": "msg", "from": "db", "to": "api", "text": "passage list", "dashed": True, "deactivate": ["db"]},
        {"kind": "note", "p1": "ui", "p2": "api", "text": "Target API response <= 200 ms (p95)"},
        {"kind": "block_start", "tag": "alt", "cond": "matches found", "x0": 65, "x1": 790, "stroke": "#2563EB", "fill": "#EFF6FF", "fill_op": "0.45"},
        {"kind": "msg", "from": "api", "to": "ui", "text": "200 OK — passage cards (4–30 s)", "dashed": True},
        {"kind": "msg", "from": "ui", "to": "user", "text": "display passage list", "dashed": True},
        {"kind": "block_else", "cond": "no matches"},
        {"kind": "msg", "from": "api", "to": "ui", "text": "200 OK — empty list", "dashed": True},
        {"kind": "msg", "from": "ui", "to": "user", "text": "display empty-state message", "dashed": True},
        {"kind": "block_end"},
        {"kind": "deactivate", "participants": ["api", "ui"]},
    ]
    return build_sequence_diagram(1140, "UML Sequence-1: Passage Search & Filtering", "UML 2.5 · Sequence", parts, events)


def build_uml_sequence_2() -> SvgCanvas:
    parts = [
        {"id": "user", "label": "User", "x": 105, "actor": True},
        {"id": "ui", "label": "Track View UI", "x": 430},
        {"id": "yt", "label": "YouTube IFrame Player", "x": 820},
        {"id": "api", "label": "Backend API", "x": 1125},
    ]
    events = [
        {"kind": "msg", "from": "user", "to": "ui", "text": "select passage card", "activate": ["ui"]},
        {"kind": "msg", "from": "ui", "to": "api", "text": "GET /passages/{id}", "activate": ["api"]},
        {"kind": "msg", "from": "api", "to": "ui", "text": "passage metadata (video, start, end)", "dashed": True, "deactivate": ["api"]},
        {"kind": "msg", "from": "ui", "to": "yt", "text": "init YT.Player(videoId)", "activate": ["yt"]},
        {"kind": "block_start", "tag": "alt", "cond": "video available", "x0": 55, "x1": 935, "stroke": "#2563EB", "fill": "#EFF6FF", "fill_op": "0.38"},
        {"kind": "msg", "from": "yt", "to": "ui", "text": "onReady", "async": True, "color": "#0F172A", "marker": "arrowDark_open"},
        {"kind": "msg", "from": "ui", "to": "yt", "text": "seekTo(startTime, true)"},
        {"kind": "msg", "from": "ui", "to": "user", "text": "play & auto-loop passage", "dashed": True},
        {"kind": "block_start", "tag": "loop", "cond": "auto-loop enabled", "x0": 180, "x1": 915, "stroke": "#4F46E5", "fill": "#EEF2FF", "fill_op": "0.52"},
        {"kind": "msg", "from": "ui", "to": "yt", "text": "getCurrentTime()"},
        {"kind": "msg", "from": "yt", "to": "ui", "text": "currentTime", "dashed": True},
        {"kind": "block_start", "tag": "opt", "cond": "currentTime >= endTime", "x0": 200, "x1": 895, "stroke": "#D97706", "fill": "#FFFBEB", "fill_op": "0.65"},
        {"kind": "msg", "from": "ui", "to": "yt", "text": "seekTo(startTime, true)"},
        {"kind": "block_end"},
        {"kind": "block_end"},
        {"kind": "block_else", "cond": "unavailable / error"},
        {"kind": "msg", "from": "yt", "to": "ui", "text": "onError(code)", "async": True, "color": "#DC2626", "marker": "arrowRed_open"},
        {"kind": "msg", "from": "ui", "to": "user", "text": "show unavailable notice & return", "dashed": True},
        {"kind": "block_end"},
        {"kind": "deactivate", "participants": ["yt", "ui"]},
        {"kind": "note", "p1": "ui", "p2": "yt", "text": "Client-side YouTube IFrame playback only · cue drift <= 1.5–2.0 s · loop ~100–300 ms"},
    ]
    return build_sequence_diagram(1250, "UML Sequence-2: Cue Seeking & Auto-Loop", "UML 2.5 · Sequence", parts, events)


def build_uml_sequence_3() -> SvgCanvas:
    parts = [
        {"id": "user", "label": "User", "x": 120, "actor": True},
        {"id": "ui", "label": "Tagging UI", "x": 420},
        {"id": "api", "label": "Backend API", "x": 720},
        {"id": "db", "label": "Database", "x": 1015},
    ]
    events = [
        {"kind": "note", "p1": "user", "p2": "ui", "text": "Precondition: user is authenticated (guest flow in UFD-4)"},
        {"kind": "msg", "from": "user", "to": "ui", "text": "submit timestamps, tags, note & publish flag", "activate": ["ui"]},
        {"kind": "msg", "from": "ui", "to": "api", "text": "POST /passages", "activate": ["api"]},
        {"kind": "msg", "from": "api", "to": "db", "text": "save passage & note to personal crate", "activate": ["db"]},
        {"kind": "msg", "from": "db", "to": "api", "text": "saved", "dashed": True, "deactivate": ["db"]},
        {"kind": "block_start", "tag": "opt", "cond": "publish publicly", "x0": 635, "x1": 1105, "stroke": "#4F46E5", "fill": "#EEF2FF", "fill_op": "0.50"},
        {"kind": "msg", "from": "api", "to": "db", "text": "publish passage to catalog (without note)", "activate": ["db"]},
        {"kind": "msg", "from": "db", "to": "api", "text": "published", "dashed": True, "deactivate": ["db"]},
        {"kind": "block_end"},
        {"kind": "msg", "from": "api", "to": "ui", "text": "201 Created", "dashed": True, "deactivate": ["api"]},
        {"kind": "msg", "from": "ui", "to": "user", "text": "show confirmation", "dashed": True, "deactivate": ["ui"]},
    ]
    return build_sequence_diagram(1160, "UML Sequence-3: Save & Publish Passage", "UML 2.5 · Sequence · Model A", parts, events)


# =========================================================================
# 9. UFD-0: End-to-End Product Wireflow
# =========================================================================
def wireflow_card(c: SvgCanvas, x: float, y: float, w: float, h: float, code: str, title: str, accent: str, body_lines: List[str], sketch_fn) -> dict:
    c.add("nodes", f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#FFFFFF" stroke="{accent}" stroke-width="2"/>')
    c._node_boxes.append((f"{code} {title}", x, y, x + w, y + h))
    c.add("nodes", f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="12" fill="#F8FAFC"/>')
    c.add("nodes", f'<rect x="{x}" y="{y + 22}" width="{w}" height="12" fill="#F8FAFC"/>')
    c.add("nodes", f'<line x1="{x}" y1="{y + 34}" x2="{x + w}" y2="{y + 34}" stroke="#E2E8F0" stroke-width="1"/>')
    # Code pill
    cw = est_text_w(code, 11.0, True) + 14
    c.add("nodes", f'<rect x="{x + 10}" y="{y + 7}" width="{cw:.1f}" height="20" rx="5" fill="{accent}"/>')
    c.add("nodes", f'<text x="{x + 10 + cw/2:.1f}" y="{y + 21}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#FFFFFF">{esc(code)}</text>')
    c.add("nodes", f'<text x="{x + 18 + cw:.1f}" y="{y + 21.5}" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#0F172A">{esc(title)}</text>')
    sketch_fn(x + 12, y + 42, w - 24, 72)
    c.text_lines(x + w / 2.0, y + 148, body_lines, color="#475569", font_size=11.5, line_height=15.5)
    return c._geom(x, y, w, h, x + w / 2.0, y + h / 2.0)


def build_ufd_0() -> SvgCanvas:
    c = SvgCanvas(1600, 620, "UFD-0: End-to-End Product Wireflow — Sample Browser (Model A)", "UFD-0 · Wireflow")

    start = c.box(98, 202, ["Visitor enters", "Sample Browser"], "start", min_w=135, min_h=48, pill=True, bold=True)

    def sk_s1(x, y, w, h):
        c.add("nodes", f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#F8FAFC" stroke="#E2E8F0"/>')
        c.add("nodes", f'<rect x="{x+8}" y="{y+8}" width="{w-54}" height="14" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>')
        c.add("nodes", f'<rect x="{x+w-40}" y="{y+8}" width="32" height="14" rx="4" fill="#2563EB"/>')
        for i, cw in enumerate([44, 52, 48]):
            c.add("nodes", f'<rect x="{x+8 + i*54}" y="{y+28}" width="{cw}" height="12" rx="4" fill="#DBEAFE"/>')
        for i in range(3):
            c.add("nodes", f'<rect x="{x+8 + i*69}" y="{y+46}" width="62" height="18" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>')

    def sk_s2(x, y, w, h):
        c.add("nodes", f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#F8FAFC" stroke="#E2E8F0"/>')
        c.add("nodes", f'<rect x="{x+8}" y="{y+8}" width="{w-16}" height="32" rx="4" fill="#1E293B"/>')
        c.add("nodes", f'<polygon points="{x+w/2-6},{y+17} {x+w/2+8},{y+24} {x+w/2-6},{y+31}" fill="#FFFFFF"/>')
        c.add("nodes", f'<rect x="{x+8}" y="{y+46}" width="{w-16}" height="8" rx="4" fill="#E2E8F0"/>')
        c.add("nodes", f'<rect x="{x+46}" y="{y+46}" width="66" height="8" rx="4" fill="#EF4444"/>')
        c.add("nodes", f'<rect x="{x+8}" y="{y+58}" width="54" height="10" rx="3" fill="#DCFCE7"/>')
        c.add("nodes", f'<rect x="{x+68}" y="{y+58}" width="54" height="10" rx="3" fill="#EDE9FE"/>')
        c.add("nodes", f'<rect x="{x+128}" y="{y+58}" width="62" height="10" rx="3" fill="#FEE2E2"/>')

    def sk_s4(x, y, w, h):
        c.add("nodes", f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#FAF5FF" stroke="#E9D5FF"/>')
        c.add("nodes", f'<rect x="{x+8}" y="{y+8}" width="92" height="12" rx="3" fill="#FFFFFF" stroke="#CBD5E1"/>')
        c.add("nodes", f'<rect x="{x+106}" y="{y+8}" width="102" height="12" rx="3" fill="#EDE9FE"/>')
        c.add("nodes", f'<rect x="{x+8}" y="{y+26}" width="{w-16}" height="16" rx="3" fill="#FFFFFF" stroke="#CBD5E1"/>')
        c.add("nodes", f'<rect x="{x+8}" y="{y+48}" width="96" height="16" rx="4" fill="#2563EB"/>')
        c.add("nodes", f'<rect x="{x+110}" y="{y+48}" width="98" height="16" rx="4" fill="#7C3AED"/>')

    def sk_auth(x, y, w, h):
        c.add("nodes", f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#FFFBEB" stroke="#FDE68A"/>')
        c.add("nodes", f'<rect x="{x+8}" y="{y+8}" width="78" height="12" rx="3" fill="#F59E0B"/>')
        c.add("nodes", f'<rect x="{x+92}" y="{y+8}" width="78" height="12" rx="3" fill="#FFFFFF" stroke="#FCD34D"/>')
        c.add("nodes", f'<rect x="{x+8}" y="{y+26}" width="{w-16}" height="12" rx="3" fill="#FFFFFF" stroke="#CBD5E1"/>')
        c.add("nodes", f'<rect x="{x+8}" y="{y+42}" width="{w-16}" height="12" rx="3" fill="#FFFFFF" stroke="#CBD5E1"/>')
        c.add("nodes", f'<rect x="{x+8}" y="{y+58}" width="{w-16}" height="10" rx="3" fill="#D97706"/>')

    def sk_s5(x, y, w, h):
        c.add("nodes", f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#F8FAFC" stroke="#E2E8F0"/>')
        c.add("nodes", f'<rect x="{x+8}" y="{y+8}" width="54" height="56" rx="4" fill="#EFF6FF" stroke="#BFDBFE"/>')
        for r in range(3):
            c.add("nodes", f'<rect x="{x+68}" y="{y+8 + r*19}" width="{w-76}" height="15" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>')

    s1 = wireflow_card(
        c, 220, 110, 240, 185, "S1", "Discovery & Search", "#1D4ED8",
        ["Search & tag folders", "Passage cards (4–30 s) · Sort & Shuffle"],
        sk_s1,
    )
    s2 = wireflow_card(
        c, 695, 110, 240, 185, "S2", "Track View", "#1D4ED8",
        ["YouTube player + bounds bar (4–30 s)", "Auto-loop · Save / Tag · Report Issue"],
        sk_s2,
    )
    s4 = wireflow_card(
        c, 1085, 110, 240, 185, "S4", "Tagging Modal", "#7C3AED",
        ["Bounds (4–30 s) · Objective & context tags", "Private note · Save to Crate / Publish"],
        sk_s4,
    )

    auth_chk = c.diamond(730, 465, ["Signed", "in?"], "dec", min_w=135, min_h=88)
    auth_mod = wireflow_card(
        c, 905, 375, 220, 180, "Auth", "Auth Modal", "#D97706",
        ["Sign in / Sign up", "Draft preserved across auth"],
        sk_auth,
    )
    s5 = wireflow_card(
        c, 1215, 375, 235, 180, "S5", "Personal Crate", "#1D4ED8",
        ["Filter saved passages & notes", "Create / rename / remove items"],
        sk_s5,
    )
    exit_n = c.box(1535, 465, ["Exit"], "out", min_w=85, min_h=44, pill=True, bold=True)

    # Top flow
    c.edge([start["right"], s1["left"]])
    c.edge([s1["right"], s2["left"]], label="Select passage card / Shuffle", label_pos=(577.5, 202))
    c.edge([s2["top"], (s2["cx"], 76), (s1["cx"], 76), s1["top"]], dashed=True, color="#64748B", marker="arrowMuted", label="Explore similar tags", label_pos=(577.5, 76))
    c.edge([s2["right"], s4["left"]], label="Click Save / Tag", label_pos=(1010, 202))

    # Crate / Auth routing
    c.edge([s1["bottom"], (s1["cx"], 465), auth_chk["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="Open Crate", label_pos=(495, 465))
    c.edge([s4["bottom"], (s4["cx"], 335), (730, 335), auth_chk["top"]], label="Save / Publish", label_pos=(965, 335))

    c.edge([auth_chk["right"], auth_mod["left"]], dashed=True, color="#D97706", marker="arrowAmber", label="No", label_pos=(850, 465), label_color="#92400E")
    c.edge([auth_mod["right"], s5["left"]], label="Continue", label_pos=(1170, 465))
    c.edge([auth_chk["bottom"], (auth_chk["cx"], 582), (s5["cx"], 582), s5["bottom"]], dashed=True, color="#16A34A", marker="arrowGreen", label="Yes", label_pos=(1030, 582), label_color="#16A34A")
    c.edge([s5["right"], exit_n["left"]])
    return c


# =========================================================================
# 10. UFD-1: Discovery & Search Flow
# =========================================================================
def build_ufd_1() -> SvgCanvas:
    c = SvgCanvas(1960, 640, "UFD-1: Discovery & Search Flow (S1 · Discovery & Search)", "UFD-1 · Discovery")
    start = c.box(135, 290, ["Start: Enter Sample Browser", "or open Discovery (S1)"], "start", min_w=190, min_h=54, pill=True, bold=True)
    s1 = c.box(450, 290, ["Screen · Discovery & Search (S1)", "Query input, tag folders & sort / shuffle"], "screen", min_w=230, left_stripe="#1D4ED8", bold_first=True)
    flt = c.box(740, 290, ["Select tags in folders", "& enter search query"], "action", min_w=195, bold=True)
    d_res = c.diamond(1010, 290, ["Results", "found?"], "dec", min_w=136, min_h=88)

    # Yes branch (top)
    d_mode = c.diamond(1225, 165, ["Browse list or", "Shuffle?"], "dec", min_w=160, min_h=92)
    lst = c.box(1565, 115, ["Screen · Search Results", "Sorted passage cards (4–30 s)"], "screen", min_w=205, left_stripe="#1D4ED8", bold_first=True)
    pick = c.box(1565, 200, ["Sort & click a passage card"], "action", min_w=205, bold=True)
    shuf = c.box(1565, 290, ["Click \"Shuffle\" for", "random match"], "action", min_w=195, bold=True)
    success = c.box(1825, 200, ["Success: Open", "Track View (S2)"], "ok", min_w=140, min_h=54, pill=True, bold=True)

    # No branch (bottom)
    empty = c.box(1230, 445, ["Screen · Empty Results", "Active filter chips & reset option"], "screen_empty", min_w=215, left_stripe="#334155", bold_first=True)
    d_ref = c.diamond(1485, 445, ["Refine or", "reset filters?"], "dec", min_w=155, min_h=92)
    refine = c.box(1230, 570, ["Adjust or clear active", "filter chips"], "action", min_w=195, bold=True)
    leave = c.box(1735, 445, ["Click \"Open Crate\" or exit"], "action_alt", min_w=185, bold=True)
    wayout = c.box(1735, 570, ["Way Out: Open Crate (S5)", "or Exit"], "out", min_w=185, min_h=54, pill=True, bold=True)

    c.edge([start["right"], s1["left"]])
    c.edge([s1["right"], flt["left"]])
    c.edge([flt["right"], d_res["left"]])

    # Yes
    c.edge([d_res["top"], (d_res["cx"], d_mode["cy"]), d_mode["left"]], label="Yes", label_pos=(1065, 165))
    c.edge([d_mode["top"], (d_mode["cx"], lst["cy"]), lst["left"]], label="Browse / sort", label_pos=(1375, 115))
    c.edge([lst["bottom"], pick["top"]])
    c.edge([pick["right"], success["left"]])
    c.edge([d_mode["bottom"], (d_mode["cx"], shuf["cy"]), shuf["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="Shuffle", label_pos=(1375, 290))
    c.edge([shuf["right"], (success["cx"], shuf["cy"]), success["bottom"]], dashed=True, color="#16A34A", marker="arrowGreen")

    # No (separate X=1010 for downward No vs X=890 for upward blue return loop)
    c.edge([d_res["bottom"], (d_res["cx"], empty["cy"]), empty["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="No", label_pos=(1010, 395))
    c.edge([empty["right"], d_ref["left"]], dashed=True, color="#64748B", marker="arrowMuted")
    c.edge([d_ref["bottom"], (d_ref["cx"], refine["cy"]), refine["right"]], dashed=True, color="#2563EB", marker="arrowBlue", label="Yes", label_pos=(1410, 570), label_color="#2563EB")
    hit_x = d_res["cx"] - d_res["w"] * 0.25
    hit_y = d_res["cy"] + d_res["h"] * 0.25
    c.edge([refine["left"], (890, refine["cy"]), (890, hit_y), (hit_x, hit_y)], dashed=True, color="#2563EB", marker="arrowBlue")
    c.edge([d_ref["right"], leave["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="No", label_pos=(1605, 445))
    c.edge([leave["bottom"], wayout["top"]], dashed=True, color="#64748B", marker="arrowMuted")
    return c


# =========================================================================
# 11. UFD-2: Track Audition & Auto-Loop Flow
# =========================================================================
def build_ufd_2() -> SvgCanvas:
    c = SvgCanvas(1900, 640, "UFD-2: Track Audition & Auto-Loop Flow (S2 · Track View)", "UFD-2 · Audition")
    start = c.box(120, 250, ["Start: Select card", "in Discovery (S1)"], "start", min_w=155, min_h=54, pill=True, bold=True)
    s2 = c.box(370, 250, ["Screen · Track View (S2)", "Player + 4–30 s bounds bar"], "screen", min_w=195, left_stripe="#1D4ED8", bold_first=True)
    d_play = c.diamond(595, 250, ["Video", "plays?"], "dec", min_w=135, min_h=86)

    # No branch (bottom-left)
    err = c.box(595, 435, ["Screen · Unavailable Notice", "Metadata & tags remain visible"], "screen_err", min_w=215, left_stripe="#DC2626", bold_first=True)
    back_err = c.box(595, 545, ["Click \"Back\""], "action_alt", min_w=140, bold=True)
    out1 = c.box(840, 545, ["Way Out: Return to", "Discovery (S1)"], "out", min_w=165, min_h=52, pill=True, bold=True)

    # Yes branch (clean clearance around loop_act)
    listen = c.box(845, 250, ["Listen to passage (4–30 s)", "in auto-loop"], "action", min_w=195, bold=True)
    d_adj = c.diamond(1175, 250, ["Adjust loop", "or bounds?"], "dec", min_w=145, min_h=90)
    loop_act = c.box(1010, 105, ["Toggle auto-loop or drag", "start / end bounds (4–30 s)"], "action", min_w=215, bold=True)

    d_fit = c.diamond(1385, 250, ["Passage", "fits?"], "dec", min_w=135, min_h=86)
    save_act = c.box(1585, 175, ["Click \"Save / Tag\""], "action_ok", min_w=155, bold=True)
    success = c.box(1790, 175, ["Success: Open", "Tagging Modal (S4)"], "ok", min_w=140, min_h=54, pill=True, bold=True)

    leave = c.box(1585, 345, ["Click tag chip or \"Back\""], "action_alt", min_w=185, bold=True)
    out2 = c.box(1785, 475, ["Way Out: Return to", "Discovery (S1)"], "out", min_w=150, min_h=54, pill=True, bold=True)

    c.edge([start["right"], s2["left"]])
    c.edge([s2["right"], d_play["left"]])

    # No -> Error
    c.edge([d_play["bottom"], err["top"]], dashed=True, color="#DC2626", marker="arrowRed", label="No", label_pos=(595, 340), label_color="#DC2626")
    c.edge([err["bottom"], back_err["top"]])
    c.edge([back_err["right"], out1["left"]], dashed=True, color="#64748B", marker="arrowMuted")

    # Yes -> Listen -> Adjust (routes outside loop_act border!)
    c.edge([d_play["right"], listen["left"]], label="Yes", label_pos=(698, 250))
    c.edge([listen["right"], d_adj["left"]])
    c.edge([d_adj["top"], (d_adj["cx"], loop_act["cy"]), loop_act["right"]], dashed=True, color="#2563EB", marker="arrowBlue", label="Yes", label_pos=(1175, 158), label_color="#2563EB")
    c.edge([loop_act["left"], (listen["cx"], loop_act["cy"]), listen["top"]], dashed=True, color="#2563EB", marker="arrowBlue", label="re-audition", label_pos=(845, 158), label_color="#2563EB")

    # No adjust -> Fits?
    c.edge([d_adj["right"], d_fit["left"]], label="No", label_pos=(1280, 250))
    c.edge([d_fit["top"], (d_fit["cx"], save_act["cy"]), save_act["left"]], label="Yes", label_pos=(1435, 175))
    c.edge([save_act["right"], success["left"]])
    c.edge([d_fit["bottom"], (d_fit["cx"], leave["cy"]), leave["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="No", label_pos=(1435, 345))
    c.edge([leave["bottom"], (leave["cx"], out2["cy"]), out2["left"]], dashed=True, color="#64748B", marker="arrowMuted")
    return c


# =========================================================================
# 12. UFD-3: Passage Tagging, Crate Save & Publishing Flow
# =========================================================================
def build_ufd_3() -> SvgCanvas:
    c = SvgCanvas(1960, 575, "UFD-3: Passage Tagging, Crate Save & Publishing Flow (S4 -> S5)", "UFD-3 · Save & Publish")
    start = c.box(125, 240, ["Start: Click \"Save / Tag\"", "in Track View (S2)"], "start", min_w=175, min_h=54, pill=True, bold=True)
    s4 = c.box(395, 240, ["Screen · Tagging Modal (S4)", "Bounds · tags · private note"], "screen_modal", min_w=205, left_stripe="#7C3AED", bold_first=True)
    edit = c.box(675, 240, ["Adjust bounds (4–30 s),", "select tags & optional note"], "action", min_w=195, bold=True)
    d_act = c.diamond(920, 240, ["Save choice", "in S4?"], "dec", min_w=150, min_h=92)

    crate = c.box(1255, 145, ["Click \"Save to Crate\""], "action", min_w=185, bold=True)
    pub = c.box(1255, 275, ["Enable \"Publish\" (note stays", "private) & click \"Save\""], "action_pub", min_w=220, bold=True)
    cancel = c.box(1255, 505, ["Click \"Cancel\""], "action_alt", min_w=155, bold=True)
    wayout = c.box(1545, 505, ["Way Out: Return to", "Track View (S2)"], "out", min_w=165, min_h=54, pill=True, bold=True)

    d_auth = c.diamond(1540, 210, ["Signed", "in?"], "dec", min_w=135, min_h=86)
    auth = c.box(1540, 345, ["Sub-flow · Auth Modal (UFD-4)", "Sign in · draft kept"], "screen_auth", min_w=205, left_stripe="#D97706", bold_first=True)
    wayout_auth = c.box(1815, 420, ["Way Out: Stay guest", "(return to S4 with draft)"], "out", min_w=215, min_h=54, pill=True, bold=True)
    success = c.box(1815, 210, ["Success: Passage", "saved in Crate (S5)"], "ok", min_w=155, min_h=54, pill=True, bold=True)

    c.edge([start["right"], s4["left"]])
    c.edge([s4["right"], edit["left"]])
    c.edge([edit["right"], d_act["left"]])

    c.edge([d_act["top"], (d_act["cx"], crate["cy"]), crate["left"]], label="Crate only", label_pos=(1035, 145))
    c.edge([d_act["right"], (1035, d_act["cy"]), (1035, pub["cy"]), pub["left"]], dashed=True, color="#4F46E5", marker="arrowIndigo", label="Publish too", label_pos=(1065, 275), label_color="#4F46E5")
    c.edge([d_act["bottom"], (d_act["cx"], cancel["cy"]), cancel["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="Cancel", label_pos=(1035, 505))
    c.edge([cancel["right"], wayout["left"]], dashed=True, color="#64748B", marker="arrowMuted")

    # Merge Crate and Publish cleanly at diamond's exact left vertex (y = d_auth["cy"])
    c.edge([crate["right"], (1415, crate["cy"]), (1415, d_auth["cy"]), d_auth["left"]])
    c.edge([pub["right"], (1415, pub["cy"]), (1415, d_auth["cy"])], dashed=True, color="#4F46E5", arrow=False)

    c.edge([d_auth["right"], success["left"]], color="#16A34A", marker="arrowGreen", label="Yes", label_pos=(1665, 182), label_color="#16A34A")
    c.edge([d_auth["bottom"], auth["top"]], dashed=True, color="#D97706", marker="arrowAmber", label="No", label_pos=(1540, 276), label_color="#92400E")
    c.edge([auth["right"], (success["cx"], auth["cy"]), success["bottom"]], color="#16A34A", marker="arrowGreen", label="Signed in", label_pos=(1815, 295), label_color="#16A34A")
    c.edge([auth["bottom"], (auth["cx"], wayout_auth["cy"]), wayout_auth["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="Cancel", label_pos=(1622, wayout_auth["cy"]))
    return c


# =========================================================================
# 13. UFD-4: Sign-In, Sign-Up & Draft Preservation Flow
# =========================================================================
def build_ufd_4() -> SvgCanvas:
    c = SvgCanvas(1610, 560, "UFD-4: Sign-In, Sign-Up & Draft Preservation Flow (Auth Modal -> S5 / S2)", "UFD-4 · Auth")
    start = c.box(145, 265, ["Start: Guest clicks Save (S4),", "Crate (S1), or Report (S3)"], "start", min_w=205, min_h=54, pill=True, bold=True)
    auth = c.box(425, 265, ["Screen · Auth Modal", "Sign In / Sign Up · draft kept"], "screen_auth", min_w=210, left_stripe="#D97706", bold_first=True)
    d_choice = c.diamond(655, 265, ["Choice in", "Auth Modal?"], "dec", min_w=155, min_h=92)

    signin = c.box(905, 200, ["Enter email & password,", "click \"Sign In\""], "action", min_w=195, bold=True)
    signup = c.box(905, 325, ["Switch to \"Sign Up\",", "enter details & submit"], "action_pub", min_w=195, bold=True)
    cancel = c.box(905, 465, ["Click \"Cancel\" / close"], "action_alt", min_w=175, bold=True)
    wayout = c.box(1235, 465, ["Way Out: Stay guest", "(return to S1, S3, or S4 with draft)"], "out", min_w=230, min_h=54, pill=True, bold=True)

    err = c.box(1170, 95, ["Fix inline error", "(wrong password / email taken)"], "action_err", min_w=215, bold=True)
    d_ok = c.diamond(1170, 262, ["Auth", "succeeds?"], "dec", min_w=145, min_h=88)
    success = c.box(1445, 262, ["Success: Signed in & pending", "action completed (S5 or S2)"], "ok", min_w=225, min_h=54, pill=True, bold=True)

    c.edge([start["right"], auth["left"]])
    c.edge([auth["right"], d_choice["left"]])

    c.edge([d_choice["top"], (d_choice["cx"], signin["cy"]), signin["left"]], label="Sign in", label_pos=(755, 200))
    c.edge([d_choice["right"], (760, d_choice["cy"]), (760, signup["cy"]), signup["left"]], dashed=True, color="#4F46E5", marker="arrowIndigo", label="Sign up", label_pos=(760, 325), label_color="#4F46E5")
    c.edge([d_choice["bottom"], (d_choice["cx"], cancel["cy"]), cancel["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="Cancel", label_pos=(755, 465))
    c.edge([cancel["right"], wayout["left"]], dashed=True, color="#64748B", marker="arrowMuted")

    # Merge Sign In and Sign Up cleanly at diamond's exact left vertex
    c.edge([signin["right"], (1050, signin["cy"]), (1050, d_ok["cy"]), d_ok["left"]])
    c.edge([signup["right"], (1050, signup["cy"]), (1050, d_ok["cy"])], dashed=True, color="#4F46E5", arrow=False)

    c.edge([d_ok["right"], success["left"]], color="#16A34A", marker="arrowGreen", label="Yes", label_pos=(1285, 236), label_color="#16A34A")
    c.edge([d_ok["top"], err["bottom"]], dashed=True, color="#DC2626", marker="arrowRed", label="No", label_pos=(1170, 172), label_color="#DC2626")
    # Retry routed cleanly across the top lane above Sign In (zero crossings!)
    c.edge(
        [err["left"], (auth["cx"], err["cy"]), auth["top"]],
        dashed=True, color="#DC2626", marker="arrowRed",
        label="retry or switch tab", label_pos=(740, err["cy"]), label_color="#DC2626",
    )
    return c


# =========================================================================
# 14. UFD-5: Issue Reporting Flow
# =========================================================================
def build_ufd_5() -> SvgCanvas:
    c = SvgCanvas(1955, 575, "UFD-5: Issue Reporting Flow (S2 -> S3 · User Perspective)", "UFD-5 · Report Issue")
    start = c.box(125, 245, ["Start: Click \"Report Issue\"", "in Track View (S2)"], "start", min_w=185, min_h=54, pill=True, bold=True)
    s3 = c.box(420, 245, ["Screen · Report Modal (S3)", "Tagging error · Spam / broken · note"], "screen_empty", min_w=215, left_stripe="#334155", bold_first=True)
    d_type = c.diamond(695, 245, ["Report choice", "in S3?"], "dec", min_w=155, min_h=92)

    tag_err = c.box(1065, 145, ["Select wrong tag or bound", "& add optional note"], "action", min_w=215, bold=True)
    spam = c.box(1065, 265, ["Flag as spam or broken source", "& add optional note"], "action", min_w=225, bold=True)
    cancel = c.box(1065, 505, ["Click \"Cancel\""], "action_alt", min_w=155, bold=True)
    wayout = c.box(1355, 505, ["Way Out: Discard &", "return to Track View (S2)"], "out", min_w=195, min_h=54, pill=True, bold=True)

    sub = c.box(1345, 205, ["Click \"Submit Report\""], "action", min_w=165, bold=True)
    d_auth = c.diamond(1535, 205, ["Signed", "in?"], "dec", min_w=130, min_h=84)
    auth = c.box(1535, 345, ["Sub-flow · Auth Modal (UFD-4)", "Sign in · report kept"], "screen_auth", min_w=205, left_stripe="#D97706", bold_first=True)
    wayout_auth = c.box(1810, 420, ["Way Out: Stay guest", "(return to S3 with draft)"], "out", min_w=215, min_h=54, pill=True, bold=True)
    success = c.box(1810, 205, ["Success: Report sent", "(return to Track View S2)"], "ok", min_w=175, min_h=54, pill=True, bold=True)

    c.edge([start["right"], s3["left"]])
    c.edge([s3["right"], d_type["left"]])

    c.edge([d_type["top"], (d_type["cx"], tag_err["cy"]), tag_err["left"]], label="Tagging error", label_pos=(845, 145))
    c.edge([d_type["right"], (820, d_type["cy"]), (820, spam["cy"]), spam["left"]], label="Spam / broken", label_pos=(875, 265))
    c.edge([d_type["bottom"], (d_type["cx"], cancel["cy"]), cancel["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="Cancel", label_pos=(845, 505))
    c.edge([cancel["right"], wayout["left"]], dashed=True, color="#64748B", marker="arrowMuted")

    # Merge Tagging error and Spam / broken cleanly at sub["left"]
    c.edge([tag_err["right"], (1220, tag_err["cy"]), (1220, sub["cy"]), sub["left"]])
    c.edge([spam["right"], (1220, spam["cy"]), (1220, sub["cy"])], arrow=False)
    c.edge([sub["right"], d_auth["left"]])

    c.edge([d_auth["right"], success["left"]], color="#16A34A", marker="arrowGreen", label="Yes", label_pos=(1655, 182), label_color="#16A34A")
    c.edge([d_auth["bottom"], auth["top"]], dashed=True, color="#D97706", marker="arrowAmber", label="No", label_pos=(1535, 276), label_color="#92400E")
    c.edge([auth["right"], (success["cx"], auth["cy"]), success["bottom"]], color="#16A34A", marker="arrowGreen", label="Signed in", label_pos=(1810, 295), label_color="#16A34A")
    c.edge([auth["bottom"], (auth["cx"], wayout_auth["cy"]), wayout_auth["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="Cancel", label_pos=(1618, wayout_auth["cy"]))
    return c


# =========================================================================
# 15. UFD-6: Issue Moderation Flow
# =========================================================================
def build_ufd_6() -> SvgCanvas:
    c = SvgCanvas(1825, 580, "UFD-6: Issue Moderation Flow (S6 · Moderator Perspective)", "UFD-6 · Moderation")
    start = c.box(115, 260, ["Start: Select report", "in Queue (S6)"], "start", min_w=160, min_h=54, pill=True, bold=True)
    s6 = c.box(375, 260, ["Screen · Report Review (S6)", "Player · reported type · note"], "screen_mod", min_w=205, left_stripe="#1E293B", bold_first=True)
    aud = c.box(635, 260, ["Audition passage &", "inspect reported tags"], "action", min_w=185, bold=True)
    d_act = c.diamond(845, 260, ["Action on", "report?"], "dec", min_w=145, min_h=90)

    # 3 branches from d_act
    d_res = c.diamond(1080, 160, ["Fix or", "remove?"], "dec", min_w=135, min_h=86)
    fix = c.box(1395, 105, ["Edit tags / bounds &", "click \"Apply Fix\""], "action", min_w=185, bold=True)
    rem = c.box(1395, 225, ["Confirm & click", "\"Remove Passage\""], "action", min_w=185, bold=True)

    dismiss = c.box(1225, 335, ["Click \"Dismiss Report\""], "action", min_w=185, bold=True)
    back = c.box(1085, 465, ["Click \"Back to Queue\""], "action_alt", min_w=185, bold=True)
    wayout = c.box(1435, 465, ["Way Out: Leave pending", "(return to Queue S6)"], "out", min_w=185, min_h=54, pill=True, bold=True)
    success = c.box(1685, 225, ["Success: Report resolved", "(return to Queue S6)"], "ok", min_w=175, min_h=54, pill=True, bold=True)

    c.edge([start["right"], s6["left"]])
    c.edge([s6["right"], aud["left"]])
    c.edge([aud["right"], d_act["left"]])

    c.edge([d_act["top"], (d_act["cx"], d_res["cy"]), d_res["left"]], label="Valid issue", label_pos=(935, 160))
    c.edge([d_act["right"], (955, d_act["cy"]), (955, dismiss["cy"]), dismiss["left"]], label="Dismiss (false)", label_pos=(965, 355))
    c.edge([d_act["bottom"], (d_act["cx"], back["cy"]), back["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="Skip / back", label_pos=(935, 465))
    c.edge([back["right"], wayout["left"]], dashed=True, color="#64748B", marker="arrowMuted")

    c.edge([d_res["top"], (d_res["cx"], fix["cy"]), fix["left"]], label="Fix tags / bounds", label_pos=(1192, 105))
    c.edge([d_res["bottom"], (d_res["cx"], rem["cy"]), rem["left"]], label="Remove (spam / broken)", label_pos=(1192, 225))

    c.edge([fix["right"], (success["cx"], fix["cy"]), success["top"]], color="#16A34A", marker="arrowGreen")
    c.edge([rem["right"], success["left"]], color="#16A34A", marker="arrowGreen")
    c.edge([dismiss["right"], (success["cx"], dismiss["cy"]), success["bottom"]], color="#16A34A", marker="arrowGreen")
    return c


# =========================================================================
# 16. UFD-7: Personal Crate Management Flow
# =========================================================================
def build_ufd_7() -> SvgCanvas:
    c = SvgCanvas(1960, 620, "UFD-7: Personal Crate Management Flow (S5 · User Perspective)", "UFD-7 · Crate Management")
    start = c.box(115, 270, ["Start: Open Personal", "Crate (S5)"], "start", min_w=165, min_h=54, pill=True, bold=True)
    s5 = c.box(385, 270, ["Screen · Personal Crate (S5)", "Passages, crates & private notes"], "screen", min_w=215, left_stripe="#1D4ED8", bold_first=True)
    d_empty = c.diamond(645, 270, ["Saved items", "exist?"], "dec", min_w=145, min_h=90)

    browse = c.box(865, 205, ["Browse crates or", "select passage"], "action", min_w=180, bold=True)
    d_act = c.diamond(1090, 205, ["Action in", "Crate (S5)?"], "dec", min_w=145, min_h=90)
    d_edit = c.diamond(1345, 155, ["Edit or", "remove?"], "dec", min_w=135, min_h=84)
    edit = c.box(1595, 105, ["Create / rename crate or", "edit private note & save"], "action", min_w=195, bold=True)
    rem = c.box(1595, 205, ["Confirm & click", "\"Remove from Crate\""], "action", min_w=185, bold=True)
    success = c.box(1845, 155, ["Success: Crate updated", "(stay in S5)"], "ok", min_w=155, min_h=54, pill=True, bold=True)

    open_item = c.box(1400, 315, ["Click saved passage card"], "action", min_w=190, bold=True)
    out_s2 = c.box(1825, 315, ["Way Out: Open", "Track View (S2)"], "out", min_w=150, min_h=54, pill=True, bold=True)

    back = c.box(1400, 420, ["Click \"Back to Discovery\""], "action_alt", min_w=190, bold=True)
    empty = c.box(865, 515, ["Screen · Empty Crate", "No saved passages yet"], "screen_empty", min_w=195, left_stripe="#334155", bold_first=True)
    explore = c.box(1145, 515, ["Click \"Browse Discovery\""], "action_alt", min_w=185, bold=True)
    out_s1 = c.box(1825, 468, ["Way Out: Open", "Discovery (S1)"], "out", min_w=150, min_h=54, pill=True, bold=True)

    c.edge([start["right"], s5["left"]])
    c.edge([s5["right"], d_empty["left"]])

    # Yes
    c.edge([d_empty["top"], (d_empty["cx"], browse["cy"]), browse["left"]], label="Yes", label_pos=(695, 205))
    c.edge([browse["right"], d_act["left"]])

    c.edge([d_act["top"], (d_act["cx"], d_edit["cy"]), d_edit["left"]], label="Manage crate", label_pos=(1225, 155))
    c.edge([d_edit["top"], (d_edit["cx"], edit["cy"]), edit["left"]], label="Edit", label_pos=(1435, 105))
    c.edge([d_edit["bottom"], (d_edit["cx"], rem["cy"]), rem["left"]], label="Remove", label_pos=(1435, 222))
    c.edge([edit["right"], (success["cx"], edit["cy"]), success["top"]], color="#16A34A", marker="arrowGreen")
    c.edge([rem["right"], (success["cx"], rem["cy"]), success["bottom"]], color="#16A34A", marker="arrowGreen")

    c.edge([d_act["right"], (1220, d_act["cy"]), (1220, open_item["cy"]), open_item["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="Audition item", label_pos=(1225, 290))
    c.edge([open_item["right"], out_s2["left"]], dashed=True, color="#64748B", marker="arrowMuted")

    c.edge([d_act["bottom"], (d_act["cx"], back["cy"]), back["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="Leave crate", label_pos=(1215, 420))
    c.edge([back["right"], (1635, back["cy"]), (1635, 456), (out_s1["left"][0], 456)], dashed=True, color="#64748B", marker="arrowMuted")

    # No -> Empty Crate
    c.edge([d_empty["bottom"], (d_empty["cx"], empty["cy"]), empty["left"]], dashed=True, color="#64748B", marker="arrowMuted", label="No", label_pos=(695, 515))
    c.edge([empty["right"], explore["left"]], dashed=True, color="#64748B", marker="arrowMuted")
    c.edge([explore["right"], (1635, explore["cy"]), (1635, 480), (out_s1["left"][0], 480)], dashed=True, color="#64748B", marker="arrowMuted")
    return c


# =========================================================================
# Registry, SVG/PNG Export, and Standalone HTML Generation
# =========================================================================
DIAGRAMS = [
    ("01", "UML", "uml/01_uml_activity_1_discovery", "UML Activity-1: Passage Discovery & Filtering", "Main Process M1 (System Only): query normalization, Tier-1/Tier-2 filtering, sorting, and empty-state handling.", build_uml_activity_1),
    ("02", "UML", "uml/02_uml_activity_2_playback", "UML Activity-2: Sub-Track Playback & Auto-Looping", "Main Process M2 (System Only): metadata fetch, YouTube IFrame setup, unavailability notice, and boundary loop.", build_uml_activity_2),
    ("03", "UML", "uml/03_uml_activity_3_save_publish", "UML Activity-3: Save & Publish Passage", "Main Process M3 (System Only · Model A): auth gate, 4–30 s validation, Personal Crate storage with private note, optional Public Catalog indexing.", build_uml_activity_3),
    ("04", "UML", "uml/04_uml_activity_4_moderation", "UML Activity-4: Issue Moderation", "Secondary Process S3 (System Only): executes moderator decision (dismiss vs fix tags/bounds vs remove spam/broken source) and resolves report.", build_uml_activity_4),
    ("05", "UML", "uml/05_uml_use_case", "UML Use Case Diagram — Sample Browser", "3 actors on left (Unauthorized User, Authorized User, Moderator --|> Authorized User), YouTube IFrame API on right, «include» and «extend» links.", build_uml_use_case),
    ("06", "UML", "uml/06_uml_sequence_1_search", "UML Sequence-1: Passage Search & Filtering", "Discovery UI -> Backend API -> Database with p95 <= 200 ms SLA, activation bars, and matches/empty alt fragment.", build_uml_sequence_1),
    ("07", "UML", "uml/07_uml_sequence_2_playback", "UML Sequence-2: Cue Seeking & Auto-Loop", "Client-side YouTube IFrame API init YT.Player handshake, async onReady/onError events, user playback feedback, polling loop, and activation bars.", build_uml_sequence_2),
    ("08", "UML", "uml/08_uml_sequence_3_save_publish", "UML Sequence-3: Save & Publish Passage", "Authenticated Model A save (precondition note) to Personal Crate with optional public catalog publish (private note excluded).", build_uml_sequence_3),
    ("09", "UFD", "ufd/09_ufd_0_wireflow", "UFD-0: End-to-End Product Wireflow", "Screen wireflow S1 -> S2 -> S4 + Signed in? -> Auth Modal -> S5 -> Exit (4–30 s bounds, Report Issue).", build_ufd_0),
    ("10", "UFD", "ufd/10_ufd_1_discovery", "UFD-1: Discovery & Search Flow (S1)", "Tag folders & query, Results found?, empty-state refinement/reset loop, Browse/Sort vs Shuffle -> Track View (S2).", build_ufd_1),
    ("11", "UFD", "ufd/11_ufd_2_audition", "UFD-2: Track Audition & Auto-Loop Flow (S2)", "Stream availability branch, auto-loop & 4–30 s bounds adjustment loop, Passage fits? -> Save/Tag (S4) or Discovery (S1).", build_ufd_2),
    ("12", "UFD", "ufd/12_ufd_3_tagging_save", "UFD-3: Passage Tagging, Crate Save & Publishing (S4 -> S5)", "Save choice (Crate only / Publish too / Cancel) merging into Signed in? -> Sub-flow Auth Modal (UFD-4) -> Crate (S5) or Cancel -> S2.", build_ufd_3),
    ("13", "UFD", "ufd/13_ufd_4_auth", "UFD-4: Sign-In, Sign-Up & Draft Preservation", "Choice in Auth Modal (Sign in / Sign up / Cancel, no Forgot Password in MVP) -> Auth succeeds? -> S5/S2 or top-lane retry/stay guest.", build_ufd_4),
    ("14", "UFD", "ufd/14_ufd_5_report_issue", "UFD-5: Issue Reporting Flow (S2 -> S3)", "Tagging error vs Spam / broken vs Cancel merging into Submit Report -> Signed in? -> Sub-flow Auth Modal (UFD-4) -> S2.", build_ufd_5),
    ("15", "UFD", "ufd/15_ufd_6_moderation", "UFD-6: Issue Moderation Flow (S6)", "Moderator review: Valid issue (nested Fix tags/bounds vs Remove spam/broken) / Dismiss (false) / Skip -> Queue (S6).", build_ufd_6),
    ("16", "UFD", "ufd/16_ufd_7_crate_management", "UFD-7: Personal Crate Management Flow (S5)", "Saved items exist? -> Browse crates or select passage -> Manage crate (Edit vs Remove) / Audition item (S2) / Leave crate (S1), plus Empty Crate path.", build_ufd_7),
]


def export_svg_and_png(rel_path: str, svg_str: str, target_w: int = 3200):
    svg_path = os.path.join(DIAG_ROOT, rel_path + ".svg")
    png_path = os.path.join(DIAG_ROOT, rel_path + ".png")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg_str)
    res = subprocess.run(
        ["inkscape", svg_path, "-o", png_path, f"--export-width={target_w}"],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Inkscape failed for {svg_path}: {res.stderr}")
    print(f"Exported {rel_path}.svg & .png")


def build_html(legend_svg: str, rendered_items: List[Tuple[str, str, str, str, str, str]]) -> str:
    nav_links = ['<a class="nav-item" href="#legend"><span class="nav-num">00</span><span class="nav-lbl">Notation Legend</span></a>']
    sections = [
        f'''
        <section id="legend" class="diag-card">
          <div class="diag-head">
            <div>
              <div class="diag-kicker">00 / LEGEND</div>
              <h2>Notation &amp; Visual Hierarchy Legend</h2>
              <p>UFD user-centered rules (Follow the user only, max 3 branches) and UML 2.5 quick reference.</p>
            </div>
            <button class="btn-export" onclick="exportSvg('legend', '00_legend.svg')">Export SVG</button>
          </div>
          <div class="svg-wrap" data-svg-id="legend">{legend_svg}</div>
        </section>
        '''
    ]
    for num, group, rel_path, title, desc, svg_str in rendered_items:
        sec_id = f"diag-{num}"
        fname = os.path.basename(rel_path) + ".svg"
        nav_links.append(
            f'<a class="nav-item" href="#{sec_id}">'
            f'<span class="nav-num">{num}/16</span>'
            f'<span class="nav-tag {group.lower()}">{group}</span>'
            f'<span class="nav-lbl">{esc(title.replace("UML ", "").replace("UFD-", "F"))}</span></a>'
        )
        sections.append(
            f'''
            <section id="{sec_id}" class="diag-card">
              <div class="diag-head">
                <div>
                  <div class="diag-kicker">{num}/16 · {group}</div>
                  <h2>{esc(title)}</h2>
                  <p>{esc(desc)}</p>
                </div>
                <button class="btn-export" onclick="exportSvg('{sec_id}', '{fname}')">Export SVG</button>
              </div>
              <div class="svg-wrap" data-svg-id="{sec_id}">{svg_str}</div>
            </section>
            '''
        )

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Sample Browser — Normalized Diagrams Suite (16/16)</title>
  <style>
    :root {{
      --bg: #F1F5F9;
      --surface: #FFFFFF;
      --border: #E2E8F0;
      --text: #0F172A;
      --muted: #475569;
      --accent: #1D4ED8;
      --indigo: #4F46E5;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      font-family: {FONT_SANS};
      background: var(--bg);
      color: var(--text);
      display: grid;
      grid-template-columns: 300px 1fr;
      min-height: 100vh;
    }}
    aside.sidebar {{
      position: sticky;
      top: 0;
      height: 100vh;
      overflow-y: auto;
      background: #0F172A;
      color: #F8FAFC;
      padding: 22px 16px;
      border-right: 1px solid #1E293B;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }}
    .brand h1 {{
      margin: 0;
      font-size: 16px;
      font-weight: 700;
      letter-spacing: -0.01em;
    }}
    .brand p {{
      margin: 4px 0 0;
      font-size: 12px;
      color: #94A3B8;
      line-height: 1.4;
    }}
    .nav-list {{
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .nav-item {{
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 7px 10px;
      border-radius: 8px;
      color: #CBD5E1;
      text-decoration: none;
      font-size: 12.5px;
      transition: background 0.15s, color 0.15s;
    }}
    .nav-item:hover {{
      background: #1E293B;
      color: #FFFFFF;
    }}
    .nav-num {{
      font-family: {FONT_MONO};
      font-size: 11px;
      color: #94A3B8;
      min-width: 36px;
    }}
    .nav-tag {{
      font-family: {FONT_MONO};
      font-size: 10px;
      font-weight: 700;
      padding: 2px 5px;
      border-radius: 4px;
    }}
    .nav-tag.uml {{ background: #312E81; color: #C7D2FE; }}
    .nav-tag.ufd {{ background: #1E3A8A; color: #BFDBFE; }}
    .nav-lbl {{
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    main.content {{
      padding: 28px 34px 64px;
      display: flex;
      flex-direction: column;
      gap: 28px;
      max-width: 1600px;
    }}
    .diag-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 20px 22px 22px;
      box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
      break-inside: avoid;
    }}
    .diag-head {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 16px;
      margin-bottom: 14px;
    }}
    .diag-kicker {{
      font-family: {FONT_MONO};
      font-size: 11px;
      font-weight: 700;
      color: var(--accent);
      letter-spacing: 0.06em;
    }}
    .diag-head h2 {{
      margin: 3px 0 4px;
      font-size: 18px;
      font-weight: 700;
    }}
    .diag-head p {{
      margin: 0;
      font-size: 13px;
      color: var(--muted);
    }}
    .btn-export {{
      flex-shrink: 0;
      background: #EFF6FF;
      color: #1D4ED8;
      border: 1px solid #BFDBFE;
      border-radius: 8px;
      padding: 7px 12px;
      font-family: {FONT_SANS};
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
    }}
    .btn-export:hover {{ background: #DBEAFE; }}
    .svg-wrap {{
      overflow-x: auto;
      border: 1px solid #E2E8F0;
      border-radius: 12px;
      background: #FFFFFF;
    }}
    .svg-wrap svg {{
      display: block;
      width: 100%;
      height: auto;
    }}
    @media print {{
      body {{ display: block; background: #FFFFFF; }}
      aside.sidebar, .btn-export {{ display: none !important; }}
      main.content {{ padding: 0; gap: 18px; }}
      .diag-card {{
        border: none;
        box-shadow: none;
        padding: 0;
        page-break-after: always;
      }}
    }}
  </style>
</head>
<body>
  <aside class="sidebar">
    <div class="brand">
      <h1>Sample Browser Diagrams</h1>
      <p>Normalized UML (01–08) &amp; UFD (09–16)<br/>Model A · 4–30 s passages</p>
    </div>
    <nav class="nav-list">
      {"".join(nav_links)}
    </nav>
  </aside>
  <main class="content">
    {"".join(sections)}
  </main>
  <script>
    function exportSvg(secId, filename) {{
      const wrap = document.querySelector(`[data-svg-id="${{secId}}"]`);
      const svg = wrap && wrap.querySelector('svg');
      if (!svg) return;
      const serializer = new XMLSerializer();
      const source = '<?xml version="1.0" encoding="UTF-8"?>\\n' + serializer.serializeToString(svg);
      const blob = new Blob([source], {{ type: 'image/svg+xml;charset=utf-8' }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    }}
  </script>
</body>
</html>
'''


def main():
    all_warnings = []
    legend_c = build_legend()
    all_warnings.extend(legend_c.check_overlaps())
    legend_svg = legend_c.render()
    export_svg_and_png("00_legend", legend_svg, target_w=3000)

    rendered = []
    for num, group, rel_path, title, desc, builder in DIAGRAMS:
        canvas = builder()
        all_warnings.extend(canvas.check_overlaps())
        svg_str = canvas.render()
        export_svg_and_png(rel_path, svg_str, target_w=3200)
        rendered.append((num, group, rel_path, title, desc, svg_str))

    html_str = build_html(legend_svg, rendered)
    with open(HTML_OUT, "w", encoding="utf-8") as f:
        f.write(html_str)
    print(f"Wrote standalone HTML: {HTML_OUT}")
    if all_warnings:
        print("OVERLAP WARNINGS:")
        for w in all_warnings:
            print("  !", w)
    else:
        print("OVERLAP CHECK: 0 overlaps across all 17 diagrams!")


if __name__ == "__main__":
    main()
