#!/usr/bin/env bash
# render_mermaid.sh - Reproducible Mermaid diagram renderer for UFD and UML diagrams
# Primary Engine: mermaid-cli via npx (@mermaid-js/mermaid-cli)
# Fallback Engine: Kroki HTTP API (https://kroki.io/mermaid/png)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
LOG_FILE="$SCRIPT_DIR/render_mermaid.log.md"

TARGET_DIRS=(
    "$REPO_ROOT/conceptual_design/report/images/ufd"
    "$REPO_ROOT/conceptual_design/report/images/uml"
)

# Initialize log file if not existing
if [ ! -f "$LOG_FILE" ]; then
    cat << 'EOF' > "$LOG_FILE"
# Mermaid Diagram Render Log

| File | Date | Engine | Result | Details |
|---|---|---|---|---|
EOF
fi

get_image_width() {
    local file="$1"
    if command -v identify >/dev/null 2>&1; then
        identify -format "%w" "$file" 2>/dev/null || echo "0"
    else
        python3 -c "
import struct
with open('$file', 'rb') as f:
    f.seek(16)
    w, h = struct.unpack('>II', f.read(8))
    print(w)
" 2>/dev/null || echo "0"
    fi
}

get_image_dimensions() {
    local file="$1"
    if command -v identify >/dev/null 2>&1; then
        identify -format "%wx%h" "$file" 2>/dev/null || echo "unknown"
    else
        python3 -c "
import struct
with open('$file', 'rb') as f:
    f.seek(16)
    w, h = struct.unpack('>II', f.read(8))
    print(f'{w}x{h}')
" 2>/dev/null || echo "unknown"
    fi
}

echo "=== Starting Mermaid Diagram Rendering Pipeline ==="
TOTAL_FILES=0
SUCCESS_COUNT=0
FAILURE_COUNT=0

for dir in "${TARGET_DIRS[@]}"; do
    if [ ! -d "$dir" ]; then
        echo "Directory not found: $dir"
        continue
    fi

    # Sort .mmd files deterministically
    MMD_FILES=$(find "$dir" -maxdepth 1 -name "*.mmd" | sort)

    for mmd_path in $MMD_FILES; do
        TOTAL_FILES=$((TOTAL_FILES + 1))
        png_path="${mmd_path%.mmd}.png"
        rel_mmd="${mmd_path#$REPO_ROOT/}"
        rel_png="${png_path#$REPO_ROOT/}"
        timestamp="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

        echo "----------------------------------------------------"
        echo "Processing: $rel_mmd"

        ENGINE_USED=""
        RENDER_SUCCESS=false
        CURRENT_SCALE=3

        # Try Engine 1: mermaid-cli
        # Try with -w 1600 first; if unsupported by current mmdc version, try without -w
        if npx -y @mermaid-js/mermaid-cli -i "$mmd_path" -o "$png_path" -b white -s "$CURRENT_SCALE" -w 1600 >/dev/null 2>&1; then
            ENGINE_USED="mermaid-cli"
            RENDER_SUCCESS=true
        elif npx -y @mermaid-js/mermaid-cli -i "$mmd_path" -o "$png_path" -b white -s "$CURRENT_SCALE" >/dev/null 2>&1; then
            ENGINE_USED="mermaid-cli"
            RENDER_SUCCESS=true
        else
            echo "Engine 1 (mermaid-cli) failed. Attempting Engine 2 (Kroki API fallback)..."
        fi

        # If Engine 1 succeeded, check if width >= 2000px, otherwise re-render with higher scale
        if [ "$RENDER_SUCCESS" = true ]; then
            w=$(get_image_width "$png_path")
            if [ -n "$w" ] && [ "$w" -gt 0 ] && [ "$w" -lt 2000 ]; then
                # Calculate scale required to achieve >= 2000px
                TARGET_SCALE=$(( (2000 * CURRENT_SCALE + w - 1) / w ))
                if [ "$TARGET_SCALE" -lt 4 ]; then
                    TARGET_SCALE=4
                fi
                echo "Image width ($w px) < 2000px. Re-rendering with scale=$TARGET_SCALE..."
                if npx -y @mermaid-js/mermaid-cli -i "$mmd_path" -o "$png_path" -b white -s "$TARGET_SCALE" >/dev/null 2>&1; then
                    CURRENT_SCALE="$TARGET_SCALE"
                fi
            fi
        fi

        # If Engine 1 failed, try Engine 2: Kroki HTTP API fallback
        if [ "$RENDER_SUCCESS" = false ]; then
            echo "Running Engine 2: Kroki HTTP POST..."
            if curl -s -f -X POST https://kroki.io/mermaid/png \
                -H "Content-Type: text/plain; charset=utf-8" \
                -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64)" \
                --data-binary @"$mmd_path" \
                -o "$png_path" 2>/dev/null; then
                ENGINE_USED="kroki.io"
                RENDER_SUCCESS=true

                # Composite over solid white background for print and viewer consistency
                python3 -c "
import gi, sys
gi.require_version('GdkPixbuf', '2.0')
from gi.repository import GdkPixbuf

path = sys.argv[1]
try:
    pb = GdkPixbuf.Pixbuf.new_from_file(path)
    if pb.get_has_alpha():
        w, h = pb.get_width(), pb.get_height()
        bg = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, w, h)
        bg.fill(0xFFFFFFFF)
        pb.composite(bg, 0, 0, w, h, 0, 0, 1.0, 1.0, GdkPixbuf.InterpType.BILINEAR, 255)
        bg.savev(path, 'png', [], [])
except Exception:
    pass
" "$png_path" 2>/dev/null || true
            fi
        fi

        # Verification of generated PNG
        if [ "$RENDER_SUCCESS" = true ] && [ -s "$png_path" ]; then
            file_type="$(file -b "$png_path")"
            if [[ "$file_type" =~ PNG[[:space:]]image[[:space:]]data ]]; then
                dims="$(get_image_dimensions "$png_path")"
                width="$(get_image_width "$png_path")"
                file_size="$(stat -c%s "$png_path")"

                echo "Success: $rel_png [$dims, $file_size bytes, Engine: $ENGINE_USED]"
                echo "| \`$rel_png\` | $timestamp | $ENGINE_USED (scale=$CURRENT_SCALE) | SUCCESS | Dimensions: $dims, Size: $file_size bytes |" >> "$LOG_FILE"
                SUCCESS_COUNT=$((SUCCESS_COUNT + 1))

                if [ "$width" -lt 2000 ]; then
                    echo "Warning: Image width $width px is below 2000px threshold."
                fi
            else
                echo "Error: Output file is not a valid PNG image data ($file_type)."
                echo "| \`$rel_png\` | $timestamp | $ENGINE_USED | FAILED | Invalid PNG data ($file_type) |" >> "$LOG_FILE"
                FAILURE_COUNT=$((FAILURE_COUNT + 1))
            fi
        else
            echo "Error: Failed to render $rel_mmd with both engines."
            echo "| \`$rel_png\` | $timestamp | none | FAILED | Both mermaid-cli and Kroki failed |" >> "$LOG_FILE"
            FAILURE_COUNT=$((FAILURE_COUNT + 1))
        fi
    done
done

echo "===================================================="
echo "Rendering Complete. Total: $TOTAL_FILES, Success: $SUCCESS_COUNT, Failed: $FAILURE_COUNT"

if [ "$FAILURE_COUNT" -gt 0 ]; then
    echo "Rendering pipeline encountered $FAILURE_COUNT failure(s)."
    exit 1
fi

exit 0
