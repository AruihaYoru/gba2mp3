#include <gba.h>
#include "sound_data.h"
#include "image_data.h"

#define GBA_REG_SOUNDCNT_X    *(volatile u16*)(0x04000084)
#define GBA_REG_SOUNDCNT_H    *(volatile u16*)(0x04000082)
#define GBA_REG_DMA1SAD       *(volatile u32*)(0x040000BC)
#define GBA_REG_DMA1DAD       *(volatile u32*)(0x040000C0)
#define GBA_REG_DMA1CNT       *(volatile u32*)(0x040000C4)
#define GBA_REG_TM0D          *(volatile u16*)(0x04000100)
#define GBA_REG_TM0CNT        *(volatile u16*)(0x04000102)

#define GBA_MEM_VRAM          ((volatile u16*)0x06000000)
#define GBA_MEM_PALETTE       ((volatile u16*)0x05000000)
#define GBA_REG_DISPCNT       *(volatile u16*)(0x04000000)
#define GBA_REG_VCOUNT        *(volatile u16*)(0x04000006)

#define GBA_REG_DMA3SAD       *(volatile u32*)(0x040000D4)
#define GBA_REG_DMA3DAD       *(volatile u32*)(0x040000D8)
#define GBA_REG_DMA3CNT       *(volatile u32*)(0x040000DC)

#define DMA_ENABLE 0x80000000
#define DMA_SRC_INC 0x00000000 
#define DMA_DST_INC 0x00000000 
#define DMA_16BIT 0x00000000


void play_mimi_sound() {
    GBA_REG_SOUNDCNT_X = 0x80;

    GBA_REG_SOUNDCNT_H = 0x0B00;

    GBA_REG_TM0D = 65536 - 2097;
    GBA_REG_TM0CNT = 0x0080;

    GBA_REG_DMA1SAD = (u32)sound_data;
    GBA_REG_DMA1DAD = 0x040000A0;
	
    GBA_REG_DMA1CNT = 0xB6400000;
}

void show_cd_jacket() {
    GBA_REG_DISPCNT = 0x0404;

    GBA_REG_DMA3SAD = (u32)image_dataPal;
    GBA_REG_DMA3DAD = (u32)GBA_MEM_PALETTE;
    GBA_REG_DMA3CNT = DMA_ENABLE | DMA_16BIT | 256;

    GBA_REG_DMA3SAD = (u32)image_dataBitmap;
    GBA_REG_DMA3DAD = (u32)GBA_MEM_VRAM;
    GBA_REG_DMA3CNT = DMA_ENABLE | DMA_16BIT | (image_dataWidth * image_dataHeight / 2);
}

int main(void) {
    show_cd_jacket();

    play_mimi_sound();

    while (1) {
        while(GBA_REG_VCOUNT >= 160);
        while(GBA_REG_VCOUNT < 160);
    }

    return 0;
}