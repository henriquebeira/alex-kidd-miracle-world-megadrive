import os
import glob
import gzip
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

# 2. Grava WAV PCM 8-bit Signed (-128 a +127) a 13300Hz Mono (formato nativo XGM2)
def salvar_wav_signed_8bit(caminho, amostras_int8, taxa=13300):
    num_amostras = len(amostras_int8)
    tamanho_dados = num_amostras
    tamanho_riff = 36 + tamanho_dados

    cabecalho = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", tamanho_riff, b"WAVE",
        b"fmt ", 16, 1, 1, taxa, taxa, 1, 8,
        b"data", tamanho_dados
    )
    with open(caminho, "wb") as f:
        f.write(cabecalho)
        f.write(struct.pack(f"<{num_amostras}b", *amostras_int8))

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
        salvar_wav_signed_8bit(destino, [0] * 1330, TAXA_XGM2)
        return

    media = sum(amostras_mono) / len(amostras_mono)
    centradas = [x - media for x in amostras_mono]
    pico = max(abs(x) for x in centradas)
    ganho = (0.90 / pico) if pico > 0.0001 else 1.0

    nova_qtd = max(1, int(len(centradas) * TAXA_XGM2 / taxa))
    saida_signed = []
    for j in range(nova_qtd):
        idx_orig = min(len(centradas) - 1, int(j * taxa / TAXA_XGM2))
        v8 = int((centradas[idx_orig] * ganho) * 120)
        saida_signed.append(max(-127, min(127, v8)))

    salvar_wav_signed_8bit(destino, saida_signed, TAXA_XGM2)

for nome_sfx in ["pulo_curto", "pulo_longo", "soco", "quebrar"]:
    arq_orig = f"res/sfx_{nome_sfx}_orig.wav"
    arq_dest = f"res/sfx_{nome_sfx}.wav"
    if os.path.exists(arq_orig):
        converter_wav_para_xgm2(arq_orig, arq_dest)
    else:
        salvar_wav_signed_8bit(arq_dest, [0] * 1330, 13300)
