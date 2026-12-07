"""Chép lời có mốc thời gian — chạy bằng Python của runtime video-edit (~/.video-agent), không chạy bằng python hệ thống.

python phien_am.py <audio.wav> <ra.json> [--ngon-ngu vi] [--model auto] [--cho-tai]
Ghi JSON: {"status": "ok" | "chua_co_model" | "khong_co_thu_vien" | "loi", "engine", "model", "segments": [...], "loi": "..."}
"""
import json
import os
import platform
import sys
from pathlib import Path

HF = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
MLX = [("large-v3-turbo", "mlx-community/whisper-large-v3-turbo"), ("large-v3", "mlx-community/whisper-large-v3-mlx"),
       ("medium", "mlx-community/whisper-medium-mlx"), ("small", "mlx-community/whisper-small-mlx")]
FW = [("large-v3-turbo", "mobiuslabsgmbh/faster-whisper-large-v3-turbo"), ("large-v3", "Systran/faster-whisper-large-v3"),
      ("medium", "Systran/faster-whisper-medium"), ("small", "Systran/faster-whisper-small")]


def cached(repo):
    return (HF / ("models--" + repo.replace("/", "--"))).exists()


def pick(table, want, allow_download):
    if want != "auto":
        for name, repo in table:
            if name == want:
                return name, repo if (cached(repo) or allow_download) else None
        return want, want
    for name, repo in table:
        if cached(repo):
            return name, repo
    return (table[0][0], table[0][1]) if allow_download else (None, None)


def main():
    a = sys.argv[1:]
    wav, out = a[0], a[1]
    lang = a[a.index("--ngon-ngu") + 1] if "--ngon-ngu" in a else "vi"
    want = a[a.index("--model") + 1] if "--model" in a else "auto"
    allow = "--cho-tai" in a
    res = {"status": "loi", "engine": "", "model": "", "segments": []}
    try:
        use_mlx = platform.system() == "Darwin" and platform.machine() == "arm64"
        if use_mlx:
            try:
                import mlx_whisper  # noqa: F401
            except ImportError:
                use_mlx = False
        if use_mlx:
            import mlx_whisper
            name, repo = pick(MLX, want, allow)
            if not repo:
                res.update(status="chua_co_model", engine="mlx-whisper")
            else:
                r = mlx_whisper.transcribe(wav, path_or_hf_repo=repo, language=lang, word_timestamps=False,
                                           condition_on_previous_text=False)
                res.update(status="ok", engine="mlx-whisper", model=name,
                           segments=[{"start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"].strip()}
                                     for s in r["segments"] if s["text"].strip()])
        else:
            try:
                from faster_whisper import WhisperModel
            except ImportError:
                res.update(status="khong_co_thu_vien", loi="Không có mlx-whisper / faster-whisper trong runtime.")
                raise SystemExit
            name, repo = pick(FW, want, allow)
            if not repo:
                res.update(status="chua_co_model", engine="faster-whisper")
            else:
                import wave
                import numpy as np
                m = WhisperModel(repo, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
                with wave.open(wav) as f:
                    audio = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
                segs, _ = m.transcribe(audio, language=lang, beam_size=5, condition_on_previous_text=False, vad_filter=True)
                res.update(status="ok", engine="faster-whisper", model=name,
                           segments=[{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()} for s in segs if s.text.strip()])
    except SystemExit:
        pass
    except Exception as e:  # ghi lỗi thật, không bịa lời thoại
        res.update(status="loi", loi=f"{type(e).__name__}: {e}")
    Path(out).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
