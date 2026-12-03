import os
import glob
import gzip
import wave
import struct

os.makedirs("res", exist_ok=True)

# 1. Descompacta arquivos .vgm que vierem em GZip (.vgz)
for caminho_vgm in glob.glob("res/*.vgm"):
    with open(caminho_vgm, "rb") as f:
        cabecalho = f.read(2)
    if cabecalho == b"\x1f\x8b":
        with gzip.open(caminho_vgm, "rb") as fg:
            dados_descomprimidos = fg.read()
        with open(caminho_vgm, "wb") as fout:
            fout.write(dados_descomprimidos)

# 2. Converte WAV (PCM ou IEEE Float 32-bit) sem distorcao para 13300Hz 8-bit Mono (nativo XGM2)
def converter_wav_para_xgm2(origem, destino):
    with open(origem, "rb") as f:
        dados = f.read()

    pos = 12
    fmt_tag, canais, taxa, bits = 1, 1, 13300, 8
    raw = b""

    while pos + 8 <= len(dados):
        chunk_id = dados[pos:pos+4]
        chunk_size = struct.unpack("<I", dados[pos+4:pos+8])[0]
        chunk_data = dados[pos+8 : pos+8+chunk_size]
        if chunk_id == b"fmt ":
            fmt_tag, canais, taxa, _, _, bits = struct.unpack("<HHIIHH", chunk_data[:16])
        elif chunk_id == b"data":
            raw = chunk_data
            break
        pos += 8 + chunk_size + (chunk_size % 2)

    largura = max(1, bits // 8)
    passo_quadro = canais * largura
    amostras_mono = []

    for i in range(0, len(raw) - passo_quadro + 1, passo_quadro):
        soma = 0.0
        for c in range(canais):
            p = i + c * largura
            if fmt_tag == 3 and largura == 4:
                val = struct.unpack("<f", raw[p:p+4])[0]
            elif largura == 1:
                val = (raw[p] - 128) / 128.0
            elif largura == 2:
                val = struct.unpack("<h", raw[p:p+2])[0] / 32768.0
            elif largura == 3:
                b = raw[p:p+3] + (b"\xff" if raw[p+2] & 0x80 else b"\x00")
                val = struct.unpack("<i", b)[0] / 8388608.0
            else:
                val = struct.unpack("<i", raw[p:p+4])[0] / 2147483648.0
            soma += val
        amostras_mono.append(soma / canais)

    TAXA_XGM2 = 13300

    if not amostras_mono:
        saida_bytes = bytes([128] * 1330)
    else:
        # Remove offset DC e normaliza suavemente para 85% do pico (som cristalino sem estourar)
        media = sum(amostras_mono) / len(amostras_mono)
        centradas = [x - media for x in amostras_mono]
        pico = max(abs(x) for x in centradas)
        ganho = (0.85 / pico) if pico > 0.0001 else 1.0

        nova_qtd = max(1, int(len(centradas) * TAXA_XGM2 / taxa))
        saida = bytearray(nova_qtd)
        for j in range(nova_qtd):
            idx_orig = min(len(centradas) - 1, int(j * taxa / TAXA_XGM2))
            v8 = int(128 + (centradas[idx_orig] * ganho) * 127)
            saida[j] = max(0, min(255, v8))
        saida_bytes = bytes(saida)

    with wave.open(destino, "wb") as wout:
        wout.setnchannels(1)
        wout.setsampwidth(1)
        wout.setframerate(TAXA_XGM2)
        wout.writeframes(saida_bytes)

def gerar_wav_silencio(caminho):
    with wave.open(caminho, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(1)
        wf.setframerate(13300)
        wf.writeframes(bytes([128] * 1330))

for nome_sfx in ["pulo_curto", "pulo_longo", "soco", "quebrar"]:
    arq_orig = f"res/sfx_{nome_sfx}_orig.wav"
    arq_dest = f"res/sfx_{nome_sfx}.wav"
    if os.path.exists(arq_orig):
        converter_wav_para_xgm2(arq_orig, arq_dest)
    else:
        gerar_wav_silencio(arq_dest)
