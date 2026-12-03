#include "sfx_fm.h"

static u16 sfx_duracao_total = 0;
static u16 sfx_tempo_atual = 0;
static u16 sfx_fnum_inicio = 0;
static u16 sfx_fnum_fim = 0;
static u8 sfx_bloco_oitava = 4;
static u8 sfx_modo_dinheiro = 0;

static void escreverFM(u8 reg, u8 val)
{
    YM2612_writeReg(0, reg, val);
}

static void tocarNotaFM(u16 fnum, u8 oitava)
{
    u8 byte_alto = ((oitava & 7) << 3) | ((fnum >> 8) & 0x07);
    u8 byte_baixo = fnum & 0xFF;

    escreverFM(0x28, 0x00);
    escreverFM(0xA4, byte_alto);
    escreverFM(0xA0, byte_baixo);
    escreverFM(0x28, 0xF0);
}

static void iniciarSlideFM(u16 fnum_ini, u16 fnum_fim, u8 oitava, u16 frames)
{
    sfx_modo_dinheiro = 0;
    sfx_fnum_inicio = fnum_ini;
    sfx_fnum_fim = fnum_fim;
    sfx_bloco_oitava = oitava & 7;
    sfx_duracao_total = frames;
    sfx_tempo_atual = 0;

    tocarNotaFM(fnum_ini, oitava);
}

void iniciarSfxFM(void)
{
    escreverFM(0x22, 0x00);
    escreverFM(0xB0, 0x07);
    escreverFM(0xB4, 0xC0);

    for (u8 op = 0; op < 4; op++)
    {
        u8 off = op * 4;
        escreverFM(0x30 + off, 0x01);
        escreverFM(0x40 + off, 0x0A);
        escreverFM(0x50 + off, 0x1F);
        escreverFM(0x60 + off, 0x02);
        escreverFM(0x70 + off, 0x01);
        escreverFM(0x80 + off, 0x1F);
    }
}

void tocarSfxPuloCurto(void)
{
    iniciarSlideFM(620, 980, 4, 7);
}

void tocarSfxPuloLongo(void)
{
    iniciarSlideFM(980, 1650, 4, 12);
}

void tocarSfxDinheiro(void)
{
    sfx_modo_dinheiro = 1;
    sfx_duracao_total = 14;
    sfx_tempo_atual = 0;
    tocarNotaFM(1140, 5);
}

void atualizarSfxFM(void)
{
    if (sfx_duracao_total == 0) return;

    if (sfx_tempo_atual >= sfx_duracao_total)
    {
        escreverFM(0x28, 0x00);
        sfx_duracao_total = 0;
        sfx_modo_dinheiro = 0;
        return;
    }

    if (sfx_modo_dinheiro == 1)
    {
        if (sfx_tempo_atual == 4)
        {
            tocarNotaFM(1612, 5);
        }
    }
    else
    {
        s32 diff = (s32)sfx_fnum_fim - (s32)sfx_fnum_inicio;
        u16 fnum = (u16)((s32)sfx_fnum_inicio + (diff * sfx_tempo_atual) / sfx_duracao_total);

        u8 byte_alto = (sfx_bloco_oitava << 3) | ((fnum >> 8) & 0x07);
        u8 byte_baixo = fnum & 0xFF;

        escreverFM(0xA4, byte_alto);
        escreverFM(0xA0, byte_baixo);
    }

    sfx_tempo_atual++;
}
