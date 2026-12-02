#!/usr/bin/env bash
# build_report.sh — Regenerates full.tex (optional), compiles the LaTeX report,
# and updates both conceptual_design/report/main.pdf and conceptual_design/FAF.PCAS25.1_Team16_Report.pdf.
#
# Usage:
#   ./scripts/build_report.sh            # Compile main.tex twice and update both PDFs
#   ./scripts/build_report.sh --full     # Rebuild full.tex from main.tex + \input files and compile full.tex
#   ./scripts/build_report.sh --install  # Install missing TeX Live packages (prompts for sudo password)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
CONCEPTUAL_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
REPORT_DIR="$CONCEPTUAL_DIR/report"
FINAL_PDF="$CONCEPTUAL_DIR/FAF.PCAS25.1_Team16_Report.pdf"

USE_FULL=false
INSTALL_DEPS=false

for arg in "$@"; do
    case "$arg" in
        --full) USE_FULL=true ;;
        --install) INSTALL_DEPS=true ;;
        -h|--help)
            echo "Usage: $0 [--full] [--install]"
            echo "  --full     Regenerate full.tex and compile it instead of main.tex"
            echo "  --install  Run sudo apt update && sudo apt install -y texlive-latex-extra texlive-fonts-extra"
            exit 0
            ;;
        *)
            echo "Unknown argument: $arg" >&2
            exit 1
            ;;
    esac
done

if [ "$INSTALL_DEPS" = true ]; then
    sudo apt update && sudo apt install -y texlive-latex-extra texlive-fonts-extra
fi

if ! command -v pdflatex >/dev/null 2>&1; then
    echo "Error: pdflatex not found. Install TeX Live (texlive-latex-base texlive-latex-extra texlive-fonts-extra)." >&2
    exit 1
fi

REQUIRED_STYS=(csquotes enumitem multirow mwe titlesec tocloft newtxtext newtxmath)
MISSING_STYS=()
for sty in "${REQUIRED_STYS[@]}"; do
    if ! kpsewhich "${sty}.sty" >/dev/null 2>&1; then
        MISSING_STYS+=("${sty}.sty")
    fi
done

if [ "${#MISSING_STYS[@]}" -gt 0 ]; then
    echo "Missing LaTeX packages: ${MISSING_STYS[*]}" >&2
    echo "Run: sudo apt update && sudo apt install -y texlive-latex-extra texlive-fonts-extra" >&2
    echo "Or run this script with: $0 --install" >&2
    exit 1
fi

cd "$REPORT_DIR"

# Keep full.tex in sync with main.tex and its \input{...} files
python3 - << 'EOF'
import re
with open("main.tex", "r", encoding="utf-8") as f:
    main_lines = f.readlines()
out = []
for line in main_lines:
    m = re.match(r'^(\s*)\\input\{([^}]+)\}\s*$', line)
    if m:
        fname = m.group(2)
        with open(fname, "r", encoding="utf-8") as sub:
            content = sub.read().rstrip("\n")
        out.append("    % =========================================================================\n")
        out.append(f"    % BEGIN {fname}\n")
        out.append("    % =========================================================================\n")
        out.append(content + "\n")
        out.append("    % =========================================================================\n")
        out.append(f"    % END {fname}\n")
        out.append("    % =========================================================================\n")
    else:
        out.append(line)
with open("full.tex", "w", encoding="utf-8") as f:
    f.writelines(out)
EOF

TARGET_TEX="main.tex"
TARGET_PDF="main.pdf"
if [ "$USE_FULL" = true ]; then
    TARGET_TEX="full.tex"
    TARGET_PDF="full.pdf"
fi

echo "Compiling $TARGET_TEX (pass 1/2)..."
pdflatex -interaction=nonstopmode "$TARGET_TEX"
echo "Compiling $TARGET_TEX (pass 2/2)..."
pdflatex -interaction=nonstopmode "$TARGET_TEX"

if [ "$TARGET_PDF" != "main.pdf" ]; then
    cp -f "$TARGET_PDF" "main.pdf"
fi
cp -f "main.pdf" "$FINAL_PDF"

# Clean intermediate LaTeX build artifacts
rm -f main.aux main.log main.out main.toc full.aux full.log full.out full.toc

echo "Updated:"
echo "  - $REPORT_DIR/main.pdf"
echo "  - $FINAL_PDF"
