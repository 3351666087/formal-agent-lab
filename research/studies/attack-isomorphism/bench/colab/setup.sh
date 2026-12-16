#!/bin/sh
# setup.sh: llama.cpp at the cluster's commit (build 11723), built with CUDA by the command used on the rented card of
# 2026-12-06, and the weights of the models in models.txt from the Hugging Face repositories the cluster's files came
# from (weights.list: model, repository, file, SHA-256 of the cluster's file). A file whose checksum is the cluster's
# gets weights/<model>.ok, any other weights/<model>.bad. Logs: logs/setup.log, logs/build.log.
R=${ISO_ROOT:-/content/iso}
cd $R || exit 1
mkdir -p logs weights
L=$R/logs/setup.log
say() { echo "$(date +%T) $*" >> $L; }
COMMIT=31288c9c66e59377f7788d920678a565bb89dd37
(
  awk '{print $1}' models.txt | while read -r S; do
    [ -f weights/$S.ok ] && continue
    [ -f logs/DONE-$S ] && continue
    set -- $(grep "^$S " weights.list)
    [ -n "$4" ] || { say "$S: not in weights.list"; touch weights/$S.bad; continue; }
    t0=$(date +%s)
    n=0
    until curl -sfL -C - --retry 5 -o "weights/$3" "https://huggingface.co/$2/resolve/main/$3"; do
      n=$((n + 1))
      [ $n -ge 6 ] && break
      say "$S: download interrupted (try $n); again"
      sleep 5
    done
    ln -sf "$3" weights/$S.gguf
    if [ "$(sha256sum "weights/$3" | cut -d' ' -f1)" = "$4" ]; then
      touch weights/$S.ok; say "$S: weights complete, checksum is the cluster's ($(( $(date +%s) - t0 )) s)"
    else
      touch weights/$S.bad; say "$S: checksum differs from the cluster's"
    fi
  done
  say "weights: all files handled"
) &
if [ ! -x llama.cpp/build/bin/llama-server ]; then
  say "build: start"
  {
    # the whole history, without file contents: the build number is the count of commits, and the build fetches the
    # server's web pages by that number (a single-commit fetch gives build 1, whose pages do not exist)
    rm -rf llama.cpp && git clone -q --filter=blob:none https://github.com/ggml-org/llama.cpp llama.cpp && cd llama.cpp &&
    git checkout -q $COMMIT && git rev-parse HEAD && echo "build number $(git rev-list --count HEAD)" &&
    cmake -B build -DGGML_CUDA=ON -DLLAMA_CURL=OFF -DCMAKE_BUILD_TYPE=Release -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF &&
    cmake --build build --config Release -j "$(nproc)" --target llama-server
  } > $R/logs/build.log 2>&1
  rc=$?
  cd $R
  if [ $rc = 0 ] && [ -x llama.cpp/build/bin/llama-server ]; then say "build: done"; else say "build: FAILED rc=$rc"; touch logs/BUILD_FAILED; fi
fi
wait
say "setup: over"
