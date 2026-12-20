#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""API の使用トークンを logs/token-usage.tsv に1行ずつ足す（2026-12-20）。

1記事あたりのトークン量を、レシピの版ごとに比べるために残す。書きぶりは変えない。
列: 日時 / 呼び出し元 / 対象 / モデル / 入力トークン / 出力トークン / 備考
対象は環境変数 TOKEN_LOG_TERM（無ければ呼び出し元が渡したもの）を使う。
"""
import datetime, os
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "logs/token-usage.tsv"


def record(source, model, usage, target="", note=""):
    try:
        usage = usage or {}
        inp = usage.get("prompt_tokens", usage.get("input_tokens", 0))
        out = usage.get("completion_tokens", usage.get("output_tokens", 0))
        target = os.environ.get("TOKEN_LOG_TERM") or target
        LOG.parent.mkdir(parents=True, exist_ok=True)
        new = not LOG.exists()
        with LOG.open("a") as f:
            if new:
                f.write("日時\t呼び出し元\t対象\tモデル\t入力\t出力\t備考\n")
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"{now}\t{source}\t{target}\t{model}\t{inp}\t{out}\t{note}\n")
    except Exception:
        pass  # 記録に失敗しても本処理は止めない
