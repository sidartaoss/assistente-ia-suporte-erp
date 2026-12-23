from pathlib import Path
import hashlib
import urllib.request
import shutil
from http.client import HTTPException

ROOT = Path(__file__).resolve().parent
MODELS = ROOT / ".models"
REV = "761b726dd34fb83930e26aab4e9ac3899aa1fa78"
FILES = {
    "onnx/model_quantized.onnx": "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193",
    "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
}


def valid(file, digest):
    if not file.exists():
        return False
    with file.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest() == digest


def preparar():
    MODELS.mkdir(exist_ok=True)
    for name, digest in FILES.items():
        target = MODELS / Path(name).name
        if not valid(target, digest):
            url = f"https://huggingface.co/Xenova/multilingual-e5-small/resolve/{REV}/{name}"
            temp = target.with_suffix(".part")
            try:
                with urllib.request.urlopen(url, timeout=25) as origem, temp.open("wb") as destino:
                    shutil.copyfileobj(origem, destino)
            except HTTPException as erro:
                raise OSError("Download interrompido") from erro
            if not valid(temp, digest):
                raise ValueError(f"Arquivo inválido: {name}")
            temp.replace(target)


if __name__ == "__main__":
    preparar()
