# -*- coding: utf-8 -*-
"""Local CTranslate2 translation helper (HPLT en->ar models)."""
import os, glob, sys, time
import ctranslate2
import sentencepiece as spm

HOME = os.path.expanduser("~")
_CANDS = glob.glob(os.path.join(HOME, "OneDrive", "*", "Local Translation Models"))
if not _CANDS:
    raise RuntimeError("Local Translation Models folder not found")
MODELS_BASE = _CANDS[0]


class LocalMT:
    def __init__(self, model="hplt-game-en-ar-ct2", intra_threads=None, inter_threads=1):
        cwd = os.getcwd()
        try:
            os.chdir(MODELS_BASE)
            spm_dir = os.path.join("_hf", "hplt-game-best")
            self.sp_src = spm.SentencePieceProcessor(model_file=os.path.join(spm_dir, "source.spm"))
            self.sp_tgt = spm.SentencePieceProcessor(model_file=os.path.join(spm_dir, "target.spm"))
            self.tr = ctranslate2.Translator(
                model, device="cpu", compute_type="auto",
                inter_threads=inter_threads, intra_threads=intra_threads or (os.cpu_count() or 4),
            )
        finally:
            os.chdir(cwd)

    def translate(self, texts, beam_size=4, batch=64, max_decoding_length=200):
        """Return list of (arabic, avg_score)."""
        out = []
        texts = list(texts)
        for i in range(0, len(texts), batch):
            chunk = texts[i:i + batch]
            toks = [self.sp_src.encode((t or "").strip()[:600], out_type=str) for t in chunk]
            # CTranslate2 rejects empty source; substitute a neutral token
            empty_idx = [j for j, t in enumerate(toks) if not t]
            for j in empty_idx:
                toks[j] = self.sp_src.encode("...", out_type=str)
            res = self.tr.translate_batch(
                toks, beam_size=beam_size, max_batch_size=batch // 2 + 1,
                max_decoding_length=max_decoding_length, return_scores=True,
            )
            for j, r in enumerate(res):
                if j in empty_idx:
                    out.append(("", 0.0))
                    continue
                hyp = r.hypotheses[0]
                txt = self.sp_tgt.decode(hyp).strip()
                sc = getattr(r, "scores", None) or []
                flat = []
                for item in sc:
                    if isinstance(item, (list, tuple)):
                        flat.extend(float(x) for x in item)
                    elif isinstance(item, (int, float)):
                        flat.append(float(item))
                avg = float(sum(flat) / len(flat)) if flat else 0.0
                out.append((txt, avg))
        return out


if __name__ == "__main__":
    # smoke test
    sys.stdout.reconfigure(encoding="utf-8")
    m = LocalMT()
    t0 = time.time()
    res = m.translate(["Hello world!", "Oh no, I'm late!", "Save", "Loading..."])
    for x in res:
        print(x, round(time.time() - t0, 2))
