// Standalone, stdin-only next-token scorer for the pinned Dory GGUF.
#include "llama.h"
#include <algorithm>
#include <chrono>
#include <cstring>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

int main(int argc, char **argv) {
    if (argc != 3) return 1;
    int k = std::stoi(argv[2]);
    if (k != 1 && k != 2 && k != 4) return 2;
    llama_backend_init();
    llama_model_kv_override change[2]{};
    std::strcpy(change[0].key, "dory2.num_loops");
    change[0].tag = LLAMA_KV_OVERRIDE_TYPE_INT;
    change[0].val_i64 = k;
    auto mp = llama_model_default_params();
    mp.kv_overrides = change;
    mp.n_gpu_layers = 0;
    auto model = llama_model_load_from_file(argv[1], mp);
    if (!model) return 3;
    auto vocab = llama_model_get_vocab(model);
    auto cp = llama_context_default_params();
    cp.n_ctx = cp.n_batch = cp.n_ubatch = 512;
    cp.n_threads = cp.n_threads_batch = 4;
    cp.flash_attn_type = LLAMA_FLASH_ATTN_TYPE_DISABLED;
    auto ctx = llama_init_from_model(model, cp);
    if (!ctx) return 4;
    llama_token candidates[4];
    for (int i = 0; i < 4; ++i) {
        std::string choice = std::string(" ") + char('A'+i);
        if (llama_tokenize(vocab, choice.data(), 2, candidates+i, 1, false, false) != 1) return 5;
    }
    std::cout << std::setprecision(9);
    std::string prompt;
    while (std::getline(std::cin, prompt)) {
        auto start = std::chrono::steady_clock::now();
        llama_memory_clear(llama_get_memory(ctx), true);
        std::vector<llama_token> ids(512);
        int n = llama_tokenize(vocab, prompt.data(), prompt.size(), ids.data(), ids.size(), true, true);
        if (n <= 0 || llama_decode(ctx, llama_batch_get_one(ids.data(), n))) return 6;
        auto scores = llama_get_logits_ith(ctx, -1);
        if (!scores) return 7;
        auto best = std::max_element(scores, scores+llama_vocab_n_tokens(vocab)) - scores;
        auto seconds = std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        std::cout << llama_model_n_layer(model) << " " << n << " " << seconds << " " << best;
        for (auto id : candidates) std::cout << " " << id << " " << scores[id];
        std::cout << std::endl;
    }
    llama_free(ctx);
    llama_model_free(model);
    llama_backend_free();
}
