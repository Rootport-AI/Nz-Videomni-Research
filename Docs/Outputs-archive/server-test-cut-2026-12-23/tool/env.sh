export CUT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -W)"      # このフォルダの 1 つ上
: "${REPO:?本体 (Nz-Videomni) のフォルダを、ドライブ名から / 区切りで REPO に入れてから読み込む}"
export REPO
export PY="$REPO/.venv/Scripts/python.exe"
export PATH="$(cygpath -u "$REPO")/tools/ffmpeg/bin:$PATH"
export CUDA_VISIBLE_DEVICES="" PYTHONUTF8=1 PYTHONNOUSERSITE=1 GRADIO_ANALYTICS_ENABLED=False HF_HUB_OFFLINE=1
