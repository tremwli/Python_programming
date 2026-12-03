# =====================================
# TUTLE Colab 시작 코드
# =====================================

import json
import os
import re
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

# 1. zstd 준비
print("[1/5] 필요한 도구 확인 중...")

if shutil.which("zstd") is None:
    print("zstd 설치 중...")
    subprocess.run(["apt-get", "update", "-qq"], check=True)
    subprocess.run(["apt-get", "install", "-y", "zstd"], check=True)

# 2. Ollama 준비
print("[2/5] Ollama 확인 중...")

if shutil.which("ollama") is None:
    print("Ollama 설치 중...")
    subprocess.run(
        [
            "bash",
            "-o", "pipefail",
            "-c", "curl -fsSL https://ollama.com/install.sh | sh",
        ],
        check=True,
    )

if shutil.which("ollama") is None:
    raise RuntimeError("Ollama 설치에 실패했습니다.")

# 3. Ollama 서버 준비
print("[3/5] Ollama 서버 확인 중...")

os.environ["OLLAMA_HOST"] = "127.0.0.1:11434"

def ollama_모델_목록():
    try:
        with urllib.request.urlopen(
            "http://127.0.0.1:11434/api/tags",
            timeout=3,
        ) as response:
            return json.load(response).get("models", [])
    except Exception:
        return None

if ollama_모델_목록() is None:
    ollama_server = subprocess.Popen(
        ["ollama", "serve"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    for _ in range(30):
        if ollama_모델_목록() is not None:
            break
        time.sleep(1)

models = ollama_모델_목록()

if models is None:
    raise RuntimeError("Ollama 서버를 시작하지 못했습니다.")

# 4. AI 모델 준비
print("[4/5] AI 모델 확인 중...")

model_name = "qwen2.5-coder:7b"
installed_names = [model.get("name", "") for model in models]

if model_name not in installed_names:
    print("AI 모델을 다운로드합니다. 처음에는 약 4.7GB를 받아요.")
    subprocess.run(["ollama", "pull", model_name], check=True)
else:
    print("AI 모델이 이미 준비되어 있어요.")

# 5. TUTLE 파일 업로드
print("[5/5] 파일을 선택해 주세요.")
print("필수: tutle_colab.py")
print("선택: 13차시와 14차시 노트북 파일")

from google.colab import files

uploaded = files.upload()

# Colab이 중복 파일에 붙인 ' (1)', ' (2)' 등을 원래 이름으로 되돌림
def 원래_파일_이름(filename):
    name = Path(filename).name
    return re.sub(r" \(\d+\)(?=\.[^.]+$)", "", name)

tutle_업로드됨 = False

for filename, content in uploaded.items():
    original_name = 원래_파일_이름(filename)

    if original_name == "tutle_colab.py":
        Path("/content/tutle_colab.py").write_bytes(content)
        tutle_업로드됨 = True

    elif original_name.endswith(".ipynb"):
        Path("/content", original_name).write_bytes(content)
        print(f"참고 노트북 업로드 완료: {original_name}")

if not tutle_업로드됨:
    raise FileNotFoundError(
        "tutle_colab.py를 선택하지 않았어요. "
        "파일 선택 창에서 이 파일을 선택해 주세요."
    )

# TUTLE 켜기
get_ipython().run_line_magic("run", "/content/tutle_colab.py")