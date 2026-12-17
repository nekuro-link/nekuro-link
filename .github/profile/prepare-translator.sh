#!/usr/bin/env bash
# Download only public, fixed versions. Verify restored cache entries as well.
set -euo pipefail
mkdir -p "${TRANSLATOR_DIR:?}"
cd "$TRANSLATOR_DIR"

fetch() {
    local name=$1 sha=$2 url=$3
    if ! echo "$sha  $name" | sha256sum --check --status 2>/dev/null; then
        for attempt in 1 2 3; do
            if curl --fail --silent --show-error --location --continue-at - --connect-timeout 20 --max-time 420 "$url" -o "$name.part"; then
                if echo "$sha  $name.part" | sha256sum --check; then
                    mv "$name.part" "$name"
                    return 0
                fi
                # Restart a corrupt transfer from byte zero.
                : > "$name.part"
            fi
            sleep "$((attempt * 3))"
        done
        echo "Failed to fetch verified $name" >&2
        return 1
    fi
}

fetch llama.tar.gz a5afc157199b214862230d39b6e9bb66e5401e66e7bf021ed34fa817eed5f67d \
  https://github.com/ggml-org/llama.cpp/releases/download/b13409/llama-b13409-bin-ubuntu-x64.tar.gz
fetch qwen.gguf 061b54daade076b5d3362dac252678d17da8c68f07560be70818cace6590cb1a \
  'https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/resolve/90862c4b9d2787eaed51d12237eafdfe7c5f6077/Qwen3-1.7B-Q8_0.gguf?download=true'
tar -xzf llama.tar.gz
