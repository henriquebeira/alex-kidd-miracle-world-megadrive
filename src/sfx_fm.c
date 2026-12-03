#include "sfx_fm.h"
#include "resources.h"

void iniciarSfxFM(void)
{
}

void tocarSfxPuloCurto(void)
{
    XGM2_playPCM(sfx_pulo_curto, sizeof(sfx_pulo_curto), SOUND_PCM_CH2);
}

void tocarSfxPuloLongo(void)
{
    XGM2_playPCM(sfx_pulo_longo, sizeof(sfx_pulo_longo), SOUND_PCM_CH2);
}

void tocarSfxDinheiro(void)
{
    XGM2_playPCM(sfx_dinheiro, sizeof(sfx_dinheiro), SOUND_PCM_CH2);
}

void atualizarSfxFM(void)
{
}
