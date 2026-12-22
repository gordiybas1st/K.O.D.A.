#include <Arduino.h>
#include <soc/esp32s3/spiram.h>
#include <Wire.h>
#include <WiFi.h>
#include <WiFiUdp.h>
#include <Adafruit_PWMServoDriver.h>
#include "config.h"
#include "face.h"

constexpr int OE=17, PERMIT=42, POWER_OK=47, LED=18;
Adafruit_PWMServoDriver pwm(0x40,Wire);
Control motor(axes,AXES);
WiFiUDP udp;
bool ready=false, radio=false, fault=false;
float roll=0,pitch=0;
int packMv=0;
bool imuValid=false;
uint32_t token=0, issued=0;
const char *state="BOOT";

void off(){
    digitalWrite(OE,HIGH);
    motor.stop();
    token=0;
}
bool writeReg(byte reg,byte value){
    Wire.beginTransmission(0x68);
    Wire.write(reg); Wire.write(value);
    return Wire.endTransmission()==0;
}
bool tiltOK(){
    Wire.beginTransmission(0x68); Wire.write(0x3B);
    if(Wire.endTransmission(false)!=0 || Wire.requestFrom(0x68,6)!=6) return false;
    auto readAxis=[](){ int h=Wire.read(); return float(int16_t((h<<8)|Wire.read()))/16384; };
    float x=readAxis(),y=readAxis(),z=readAxis();
    float g2=x*x+y*y+z*z;
    roll=atan2f(y,z)*RAD_TO_DEG-rollZero;
    pitch=atan2f(-x,hypotf(y,z))*RAD_TO_DEG-pitchZero;
    return g2>0.49f && g2<1.69f && fabsf(roll)<maxTiltDeg && fabsf(pitch)<maxTiltDeg;
}
void setup(){
    digitalWrite(OE,HIGH); pinMode(OE,OUTPUT); off();
    pinMode(PERMIT,INPUT_PULLUP); pinMode(POWER_OK,INPUT_PULLUP);
    pinMode(LED,OUTPUT);
    Serial.begin(115200);
    if(useDisplay) initFace();
    if(ESP.getFlashChipSize()!=8388608 || !psramFound() || esp_spiram_get_size()!=2097152) return;
    if(!Wire.begin(8,9,400000)) return;
    Wire.setTimeOut(5);
    if(!pwm.begin()) return;
    Wire.setClock(400000);
    pwm.setPWMFreq(50);
    if(pwm.readPrescale()!=121) return;
    for(int i=0;i<16;i++) if(pwm.setPWM(i,0,4096)) return;
    if(AXES==12){
        if(!writeReg(0x6B,0) || !writeReg(0x1C,0)) return;
        delay(100);
        if(useWifi){
            char pass[20];
            snprintf(pass,sizeof(pass),"%08lx%08lx",(unsigned long)esp_random(),(unsigned long)esp_random());
            WiFi.mode(WIFI_AP);
            if(!WiFi.softAP("KODA-Mini",pass,1,0,1) || !udp.begin(4210)) return;
            Serial.printf("AP password: %s\n",pass);
            radio=true;
        }
    }
    ready=motor.calibrated() && (AXES!=12 || (powerTestPassed && maxTiltDeg>0 && maxTiltDeg<90))
        && (!useBattery || (AXES==12 && dividerRatio>1 && minPackMv>0 && minPackMv<12600));
}

// A one-use challenge limits queued commands to the current permission window.
void receive(char *s,bool local){
    if(!strcmp(s,"stop")) {off();return;}
    if(!token || millis()-issued>=100 || digitalRead(PERMIT)!=LOW || local==radio){off();return;}
    char prefix[12];
    snprintf(prefix,sizeof(prefix),"%08lx ",(unsigned long)token);
    token=0;
    if(strncmp(s,prefix,9) || !motor.command(s+9,millis(),poses,sizeof(poses)/sizeof(*poses),local)) off();
}
void input(){
    static char line[48];
    static size_t n=0;
    for(int i=0;i<48 && Serial.available();i++){
        char c=Serial.read();
        if(c=='\n'){line[n]=0;receive(line,true);n=0;}
        else if(c!='\r'){
            if(c<32 || c>126 || n>=sizeof(line)-1){n=0;off();return;}
            line[n++]=c;
        }
    }
    if(!radio) return;
    int len=udp.parsePacket();
    if(len<=0) return;
    char data[48];
    if(len>=sizeof(data) || udp.read(data,len)!=len || memchr(data,0,len)){
        udp.flush();off();return;
    }
    data[len]=0; receive(data,false);
}
bool supplyOK(){return !useBattery || (digitalRead(POWER_OK)==LOW && packMv>=minPackMv);}
void loop(){
    static uint32_t step=0,report=0;
    if(useBattery && millis()-step>=20)
        packMv=int(analogReadMilliVolts(1)*dividerRatio);
    bool permit=digitalRead(PERMIT)==LOW;
    bool power=supplyOK();
    if(!permit || !power || fault || !ready || (motor.active && millis()-motor.last>=180)){
        digitalWrite(OE,HIGH);
        token=0;
    }
    motor.poll(permit,ready && power && !fault,millis());
    input();
    if(millis()-step>=20){
        step=millis();
        if(AXES==12 && ready){
            imuValid=tiltOK();
            if(motor.active && !imuValid){fault=true;off();}
        }
        if(motor.active){
            motor.advance();
            for(unsigned i=0;i<AXES;i++){
                if(digitalRead(PERMIT)!=LOW || !supplyOK() || millis()-motor.last>=180){off();break;}
                if(pwm.setPWM(i,0,(motor.actual[i]*4096UL+10000)/20000)){fault=true;off();break;}
            }
            if(motor.active && digitalRead(PERMIT)==LOW && supplyOK() && millis()-motor.last<180)
                digitalWrite(OE,LOW);
            else off();
        }
    }
    state=!power?"LOW_BATTERY":fault?"FAULT":!ready?"LOCKED":motor.active?"ACTIVE":motor.released?"SAFE":"STOP";
    digitalWrite(LED,motor.active || ((!ready || fault || !power) && millis()/250%2));
    if(useDisplay) drawFace(motor.active,!ready || fault || !power);
    if(millis()-report>=50){
        report=millis();
        if(permit && motor.released && (!token || report-issued>=100)){
            token=esp_random();issued=report;
        }
        char msg[110];
        int len=snprintf(msg,sizeof(msg),"%lu,%s,%08lx,%.2f,%.2f,%d,%d,%d,%d\n",
            (unsigned long)report,state,(unsigned long)token,roll,pitch,AXES,digitalRead(OE),packMv,imuValid);
        if(len<=0 || len>=sizeof(msg)){off();return;}
        if(Serial.availableForWrite()>=len) Serial.write((uint8_t*)msg,len);
        if(radio && WiFi.softAPgetStationNum() && udp.beginPacket(IPAddress(192,168,4,255),4211)){
            udp.write((uint8_t*)msg,len); udp.endPacket();
        }
    }
    delay(1);
}
