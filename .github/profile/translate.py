"""Refresh the English copy by source text, independently of project order."""

from pathlib import Path
import json
import os
import re
import subprocess
import sys

CACHE = Path(".github/profile/translations.json")
HAN = re.compile(r"[\u3400-\u9fff]")
TERMS = re.compile(
    r"云台|[A-Za-z][a-zA-Z0-9]*(?:[./_-][a-zA-Z0-9]+)*(?:\+\+|#)?|\d+(?:\.\d+)?[a-zA-Z]*"
)
STYLE = {
    "intro": "a personal bio in the first person",
    "title": "a short project title in title case, without a final period",
    "description": "a concise project description starting with an action verb",
}


def read_cache(root):
    path = root / CACHE
    return json.loads(path.read_text()) if path.exists() else {}


def fields(cfg):
    # Translate the introduction as a paragraph so that pronouns retain context.
    yield "intro", "".join(cfg["intro"])
    for _, title, description in cfg["projects"]:
        yield "title", title
        yield "description", description


def english(cfg, cache):
    from render import text

    def get(kind, source):
        if source not in cache.get(kind, {}):
            raise ValueError(f"缺少 {kind} 的英文版本，请先运行 translate.py")
        return text(cache[kind][source], kind)

    return {
        **cfg,
        "intro": [get("intro", "".join(cfg["intro"]))],
        "projects": [
            (icon, get("title", title), get("description", desc))
            for icon, title, desc in cfg["projects"]
        ],
    }


def refresh(cfg, cache, translate):
    new = {k: {} for k in STYLE}
    for kind, source in fields(cfg):
        if source in new[kind]:
            continue
        if source in cache.get(kind, {}):
            value = cache[kind][source]
        elif HAN.search(source):
            value = translate(kind, source)
        else:
            value = source
        new[kind][source] = value
    english(cfg, new)
    return new


def generate(kind, source):
    directory = Path(os.environ["TRANSLATOR_DIR"]).resolve()
    system = (
        "Translate Chinese into natural, concise English for a robotics GitHub profile. "
        "The input is "
        + STYLE[kind]
        + ". Preserve all technical names, numbers and capitalization exactly. "
        "Return only the translation. Do not add facts, notes, quotes or Markdown."
    )
    prompt = (
        f"<|im_start|>system\n{system}<|im_end|>\n"
        f"<|im_start|>user\n{source}<|im_end|>\n"
        "<|im_start|>assistant\n<think>\n\n</think>\n\n"
    )
    result = subprocess.run(
        [
            str(directory / "llama-b13409/llama-completion"),
            "-m",
            str(directory / "qwen.gguf"),
            "--no-conversation",
            "--no-warmup",
            "--no-display-prompt",
            "--no-escape",
            "--no-perf",
            "--color",
            "off",
            "-t",
            "4",
            "-c",
            "4096",
            "-n",
            "512",
            "--temp",
            "0",
            "-p",
            prompt,
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=120,
        stdin=subprocess.DEVNULL,
    )
    return result.stdout.strip().removesuffix("[end of text]").strip().strip('"')


def translate(kind, source):
    if "<|" in source:
        raise ValueError("请移除特殊控制标记。")
    value = generate(kind, source)
    terms = {
        term: "gimbal" if term == "云台" else term for term in TERMS.findall(source)
    }
    if any(term not in value for term in terms.values()):
        # Mask technical names on retry and restore their exact spelling.
        aliases = {term: f"TECH{i}X" for i, term in enumerate(terms)}
        masked = TERMS.sub(lambda m: aliases[m.group()], source)
        alternative = generate(kind, masked)
        if all(alias in alternative for alias in aliases.values()):
            for term, alias in aliases.items():
                alternative = alternative.replace(alias, terms[term])
            value = alternative
    missing = [term for term in terms.values() if term not in value]
    if missing:
        raise ValueError(f"英文缺少原文中的术语或数字 {missing}，停止发布。")
    if (
        not value
        or HAN.search(value)
        or not re.search(r"[a-zA-Z]", value)
        or "<|" in value
        or "<think>" in value
        or "\n" in value
        or len(value) > max(150, len(source) * 8)
    ):
        raise ValueError(f"{kind} 翻译不完整，停止发布。")
    return re.sub(
        r"\b(control|aim|steer) gimbal\b", r"\1 the gimbal", value, flags=re.I
    )


def main():
    import render

    cfg = render.load_config()
    cache = read_cache(render.ROOT)
    if "--check" in sys.argv:
        needed = any(
            HAN.search(s) and s not in cache.get(k, {}) for k, s in fields(cfg)
        )
        print("true" if needed else "false")
        return
    new = refresh(cfg, cache, translate)
    (render.ROOT / CACHE).write_text(
        json.dumps(new, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
