#include "sfx_fm.h"

static u16 sfx_duracao_total = 0;
static u16 sfx_tempo_atual = 0;
static u16 sfx_fnum_inicio = 0;
static u16 sfx_fnum_fim = 0;
static u8 sfx_bloco_oitava = 4;
static u8 sfx_modo_dinheiro = 0;

static void desligarCanalFM0(void)
{
    SYS_disableInts();
    Z80_requestBus(TRUE);

    // Envia Key Off no canal 0
    YM2612_writeReg(0, 0x28, 0x00);

    // Zera o volume (Total Level = 0x7F) dos 4 operadores do canal 0 para cortar qualquer apito residual
    YM2612_writeReg(0, 0x40, 0x7F);
    YM2612_writeReg(0, 0x44, 0x7F);
    YM2612_writeReg(0, 0x48, 0x7F);
    YM2612_writeReg(0, 0x4C, 0x7F);

    Z80_releaseBus();
    SYS_enableInts();
}

static void tocarNotaFM(u16 fnum, u8 oitava)
{
    u8 byte_alto = ((oitava & 7) << 3) | ((fnum >> 8) & 0x07);
    u8 byte_baixo = fnum & 0xFF;

    SYS_disableInts();
    Z80_requestBus(TRUE);

    YM2612_writeReg(0, 0x28, 0x00); // Garante Key Off antes de reconfigurar

    // Restaura o instrumento e o volume (Total Level = 0x0A) caso o XGM2 tenha sobrescrito
    YM2612_writeReg(0, 0xB0, 0x07);
    YM2612_writeReg(0, 0xB4, 0xC0);
    for (u8 op = 0; op < 4; op++)
    {
        u8 off = op * 4;
        YM2612_writeReg(0, 0x30 + off, 0x01);
        YM2612_writeReg(0, 0x40 + off, 0x0A); // Volume ativo
        YM2612_writeReg(0, 0x50 + off, 0x1F);
        YM2612_writeReg(0, 0x60 + off, 0x02);
        YM2612_writeReg(0, 0x70 + off, 0x01);
        YM2612_writeReg(0, 0x80 + off, 0x1F);
    }

    YM2612_writeReg(0, 0xA4, byte_alto);
    YM2612_writeReg(0, 0xA0, byte_baixo);
    YM2612_writeReg(0, 0x28, 0xF0); // Key On

    Z80_releaseBus();
    SYS_enableInts();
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
    desligarCanalFM0();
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
        desligarCanalFM0();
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

        SYS_disableInts();
        Z80_requestBus(TRUE);
        YM2612_writeReg(0, 0xA4, byte_alto);
        YM2612_writeReg(0, 0xA0, byte_baixo);
        Z80_releaseBus();
        SYS_enableInts();
    }

    sfx_tempo_atual++;
}
