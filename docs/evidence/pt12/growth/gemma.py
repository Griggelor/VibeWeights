"""Frozen offline scoring after anonymous downloads. Ubuntu x64, Python 3.12."""
import hashlib
import math
import os
from pathlib import Path
import platform
import subprocess
import tempfile
import tarfile
import time

MODEL = "google/gemma-4-E2B-it-qat-q4_0-gguf"
FILE = "gemma-4-E2B_q4_0-it.gguf"
REV = "347eef722ec7f151f37d1ef0b5c7c77d8de4efcb"
SHA = "fa401b55b07ee70a54c6dae3903c783a6e65064312529ea57175cb5f8dec6634"
# ggml-org/llama.cpp b13895
COMMIT = "af9545a50850bd6ccde01ff25f4b419139dacd29"
CONTEXT = 512

HELPER = r"""
#include "llama.h"
#include <algorithm>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

int main(int argc, char **argv) {
    if (argc != 4) return 1;
    ggml_backend_load_all_from_path(".");
    llama_backend_init();
    auto mp = llama_model_default_params();
    mp.n_gpu_layers = 0;
    auto model = llama_model_load_from_file(argv[1], mp);
    if (!model) return 2;
    auto vocab = llama_model_get_vocab(model);
    auto cp = llama_context_default_params();
    cp.n_ctx = cp.n_batch = cp.n_ubatch = std::stoi(argv[2]);
    cp.n_threads = cp.n_threads_batch = std::stoi(argv[3]);
    auto ctx = llama_init_from_model(model, cp);
    if (!ctx) return 3;
    using Tokens = std::vector<llama_token>;
    auto encode = [&](const std::string &s) {
        Tokens ids(cp.n_ctx + 1);
        int n = llama_tokenize(vocab, s.data(), s.size(), ids.data(), ids.size(), true, false);
        if (n <= 0) return Tokens{};
        ids.resize(n);
        return ids;
    };
    std::cout << std::setprecision(17);
    size_t size;
    while (std::cin >> size) {
        std::string s(size, ' ');
        if (std::cin.get() != '\n' || !std::cin.read(s.data(), size)) return 4;
        auto p = encode(s), a = encode(s+" A"), b = encode(s+" B");
        auto extends = [&](const Tokens &x) {
            return x.size() == p.size()+1 && std::equal(p.begin(), p.end(), x.begin());
        };
        if (p.empty() || !extends(a) || !extends(b) || a.back() == b.back()) {
            std::cerr << "Context overflow or non-atomic A/B suffix\n";
            return 5;
        }
        llama_memory_clear(llama_get_memory(ctx), true);
        if (llama_decode(ctx, llama_batch_get_one(p.data(), p.size()))) return 6;
        auto logits = llama_get_logits_ith(ctx, -1);
        if (!logits) return 7;
        std::cout << p.size() << ' ' << a.back() << ' ' << b.back() << ' '
                  << double(logits[b.back()]) - double(logits[a.back()]) << '\n';
    }
    llama_free(ctx);
    llama_model_free(model);
    llama_backend_free();
}
"""


def _parse(output, count):
    rows = output.decode("ascii").splitlines()
    if len(rows) != count:
        raise ValueError("Missing or extra scores")
    counts, deltas, labels = [], [], set()
    for row in rows:
        n, a, b, delta = row.split()
        counts.append(int(n))
        deltas.append(float(delta))
        labels.add((int(a), int(b)))
        if not (0 < counts[-1] <= CONTEXT and math.isfinite(deltas[-1])):
            raise ValueError("Invalid token count or score")
    if len(labels) != 1:
        raise ValueError("Inconsistent label tokens")
    a, b = labels.pop()
    if min(a, b) < 0 or a == b:
        raise ValueError("Invalid label tokens")
    return counts, {" A": a, " B": b}, deltas


def collect(prompts):
    if not prompts or any(not isinstance(s, str) or not s.endswith("Answer:") for s in prompts):
        raise ValueError("Expected raw prompts ending with Answer:")
    data = b"".join(str(len(s)).encode() + b"\n" + s for s in map(str.encode, prompts))
    threads = min(4, len(os.sched_getaffinity(0)))
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        env = dict(PATH=os.environ["PATH"], HOME=tmp, GIT_CONFIG_NOSYSTEM="1",
                   GIT_TERMINAL_PROMPT="0", LC_ALL="C", OMP_NUM_THREADS=str(threads))

        def run(*cmd, stdin=None, capture=False):
            return subprocess.run(cmd, cwd=root, env=env, input=stdin, check=True,
                                  stdout=subprocess.PIPE if capture else None).stdout

        run("git", "init", "-q")
        run("git", "fetch", "--depth=1", "--no-tags",
            "https://github.com/ggml-org/llama.cpp.git", COMMIT)
        run("git", "checkout", "--detach", COMMIT)
        if run("git", "rev-parse", "HEAD", capture=True).decode().strip() != COMMIT:
            raise RuntimeError("Unexpected llama.cpp revision")
        asset = "llama-b13895-bin-ubuntu-x64.tar.gz"
        digest = "81ceae9d635a396eb11a4e4d57249a70f5a59861aa32b8f43ff191abae753ae3"
        run("curl", "-q", "--proto", "=https", "-fsSL", "--retry", "3", "--max-time", "180",
            "-o", asset, "https://github.com/ggml-org/llama.cpp/releases/download/b13895/"+asset)
        with (root/asset).open('rb') as stream:
            if hashlib.file_digest(stream,'sha256').hexdigest()!=digest:
                raise RuntimeError('Unexpected runtime SHA-256')
        with tarfile.open(root/asset) as archive:
            archive.extractall(root/'dist',filter='data')
        lib = next((root/'dist').rglob('libllama.so*')).parent
        for f in lib.glob('*.so*'):
            (root/f.name).symlink_to(f.resolve())
        (root / "score.cpp").write_text(HELPER)
        env["LD_LIBRARY_PATH"] = str(root)
        llama = next(lib.glob('libllama.so*'))
        ggml = next(lib.glob('libggml.so*'))
        run("g++", "-std=c++17", "-Iinclude", "-Iggml/include", "score.cpp",
            str(llama),str(ggml),"-Wl,-rpath-link,.", "-o", "score")
        built = time.monotonic()
        run("curl", "-q", "--proto", "=https", "-fsSL", "--retry", "3",
            "--max-time", "600", "-o", FILE,
            f"https://huggingface.co/{MODEL}/resolve/{REV}/{FILE}")
        with (root / FILE).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
                raise RuntimeError("Unexpected Gemma SHA-256")
        ready = time.monotonic()
        output = run("./score", FILE, str(CONTEXT), str(threads), stdin=data, capture=True)
        counts, labels, deltas = _parse(output, len(prompts))
        elapsed = time.monotonic() - ready
    return dict(model=MODEL, revision=REV, filename=FILE, sha256=SHA,
                runtime="ggml-org/llama.cpp", runtime_revision=COMMIT,
                platform=platform.platform(), device="cpu", threads=threads,
                context=CONTEXT, batch=CONTEXT, add_special=True, parse_special=False,
                chat_template=False, label_tokens=labels, score="logit( B) - logit( A)",
                token_count=sum(counts), token_counts=counts, prompts=len(prompts),
                prompt_stream_sha256=hashlib.sha256(data).hexdigest(),
                build_seconds=built-start, download_verify_seconds=ready-built,
                load_and_score_seconds=elapsed), deltas
