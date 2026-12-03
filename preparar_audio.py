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

TAXA_XGM2 = 13300

def salvar_wav_unsigned(destino, amostras_0_a_255):
    with wave.open(destino, "wb") as wout:
        wout.setnchannels(1)
        wout.setsampwidth(1)
        wout.setframerate(TAXA_XGM2)
        wout.writeframes(bytes(amostras_0_a_255))

# 2. Gera pulos e coleta de dinheiro em PCM limpo (nunca trava nota no chip)
def gerar_sfx_pcm_limpos():
    # Pulo Curto (0.08s)
    qtd_c = int(TAXA_XGM2 * 0.08)
    buf_c = bytearray(qtd_c)
    fase = 0.0
    for i in range(qtd_c):
        t = i / qtd_c
        freq = 300.0 + 240.0 * t
        fase += freq / TAXA_XGM2
        onda = 1 if (fase % 1.0) < 0.5 else -1
        env = (1.0 - t) ** 0.8
        buf_c[i] = int(128 + onda * 75 * env)
    salvar_wav_unsigned("res/sfx_pulo_curto.wav", buf_c)

    # Pulo Longo (0.14s)
    qtd_l = int(TAXA_XGM2 * 0.14)
    buf_l = bytearray(qtd_l)
    fase = 0.0
    for i in range(qtd_l):
        t = i / qtd_l
        freq = 390.0 + 290.0 * t
        fase += freq / TAXA_XGM2
        onda = 1 if (fase % 1.0) < 0.5 else -1
        env = (1.0 - t) ** 1.1
        buf_l[i] = int(128 + onda * 75 * env)
    salvar_wav_unsigned("res/sfx_pulo_longo.wav", buf_l)

    # Dinheiro: duas notas agudas rapidas (plim-plim!)
    qtd_m = int(TAXA_XGM2 * 0.18)
    buf_m = bytearray(qtd_m)
    fase = 0.0
    for i in range(qtd_m):
        t = i / qtd_m
        freq = 880.0 if t < 0.35 else 1245.0
        fase += freq / TAXA_XGM2
        onda = 1 if (fase % 1.0) < 0.5 else -1
        env = 1.0 - (t * 0.6)
        buf_m[i] = int(128 + onda * 75 * env)
    salvar_wav_unsigned("res/sfx_dinheiro.wav", buf_m)

gerar_sfx_pcm_limpos()

# 3. Converte os WAV originais do soco e quebra de bloco
def converter_wav_para_xgm2(origem, destino):
    with open(origem, "rb") as f:
        dados = f.read()

    pos = 12
    fmt_tag, canais, taxa, bits = 1, 1, TAXA_XGM2, 8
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

    if not amostras_mono:
        salvar_wav_unsigned(destino, [128] * 1330)
        return

    media = sum(amostras_mono) / len(amostras_mono)
    centradas = [x - media for x in amostras_mono]
    pico = max(abs(x) for x in centradas)
    ganho = (0.95 / pico) if pico > 0.0001 else 1.0

    nova_qtd = max(1, int(len(centradas) * TAXA_XGM2 / taxa))
    saida = bytearray(nova_qtd)
    for j in range(nova_qtd):
        idx_orig = min(len(centradas) - 1, int(j * taxa / TAXA_XGM2))
        v8 = int(128 + (centradas[idx_orig] * ganho) * 126)
        saida[j] = max(1, min(254, v8))

    salvar_wav_unsigned(destino, saida)

for nome_sfx in ["soco", "quebrar"]:
    arq_orig = f"res/sfx_{nome_sfx}_orig.wav"
    arq_dest = f"res/sfx_{nome_sfx}.wav"
    if os.path.exists(arq_orig):
        converter_wav_para_xgm2(arq_orig, arq_dest)
    else:
        salvar_wav_unsigned(arq_dest, [128] * 1330)
