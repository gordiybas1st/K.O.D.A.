#pragma once
#include <SPI.h>
constexpr int CS_TFT=10, DC_TFT=13, RESET_TFT=14;
void tftCmd(uint8_t cmd){
    digitalWrite(DC_TFT,LOW); SPI.write(cmd); digitalWrite(DC_TFT,HIGH);
}
void initFace(){
    pinMode(CS_TFT,OUTPUT);digitalWrite(CS_TFT,HIGH);
    pinMode(DC_TFT,OUTPUT);pinMode(RESET_TFT,OUTPUT);
    SPI.begin(12,-1,11,CS_TFT);
    digitalWrite(RESET_TFT,LOW);delay(20);digitalWrite(RESET_TFT,HIGH);delay(150);
    SPI.beginTransaction(SPISettings(16000000,MSBFIRST,SPI_MODE0));
    digitalWrite(CS_TFT,LOW);
    tftCmd(0x11);delay(120);tftCmd(0x3A);SPI.write(0x55);
    tftCmd(0x36);SPI.write(0);tftCmd(0x29);
    digitalWrite(CS_TFT,HIGH); SPI.endTransaction();
}
// One scanline per loop, no framebuffer or motion-time delay.
void drawFace(bool active,bool error){
    static int row=0;
    uint16_t pixels[240];
    int half=millis()%3600<180?2:24;
    for(int x=0;x<240;x++)
        pixels[x]=(abs(row-160)<half && (abs(x-65)<22 || abs(x-175)<22)) ?
            (error?0xf800:active?0x07e0:0xfd20):0;
    SPI.beginTransaction(SPISettings(16000000,MSBFIRST,SPI_MODE0));
    digitalWrite(CS_TFT,LOW);
    tftCmd(0x2A); SPI.write16(0); SPI.write16(239);
    tftCmd(0x2B); SPI.write16(row); SPI.write16(row);
    tftCmd(0x2C); SPI.writePixels(pixels,sizeof(pixels));
    digitalWrite(CS_TFT,HIGH);SPI.endTransaction();
    row=(row+1)%320;
}
