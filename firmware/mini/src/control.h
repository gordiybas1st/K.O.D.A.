#pragma once
#include <stdint.h>
#include <string.h>
#include <stdlib.h>

struct Axis {
    int low, center, high, sign, step; // µs, step per 20 ms
    bool valid() const {
        return low > 0 && low < center && center < high && high < 20000 &&
            (sign == 1 || sign == -1) && step > 0 && step <= high-low;
    }
};
struct Pose {
    const char *name;
    int offset[12]; // signed µs relative to neutral, before mounting sign
    bool approved;
};

struct Control {
    const Axis *axes;
    const unsigned count;
    bool active=false, released=false;
    int actual[12]={}, target[12]={};
    uint32_t last=0;
    Control(const Axis *a, unsigned n): axes(a), count(n) {}
    bool calibrated() const {
        if (count!=1 && count!=3 && count!=12) return false;
        for(unsigned i=0;i<count;i++) if(!axes[i].valid()) return false;
        return true;
    }
    const Pose *next=nullptr;
    unsigned remaining=0;
    void loadFrame(const Pose &p){
        for(unsigned i=0;i<count;i++) target[i]=axes[i].center+axes[i].sign*p.offset[i];
    }
    bool stop() { remaining=0; active=released=false; return false; }
    void poll(bool permit, bool healthy, uint32_t now) {
        if (!healthy) stop();
        else if (!permit) { stop(); released=true; }
        else if (active && now-last>=180) stop();
    }
    bool command(const char *msg, uint32_t now, const Pose *poses, unsigned size, bool local) {
        if (!released || !calibrated() || (active && now-last>=180)) return stop();
        if (!strcmp(msg,"arm") && !active) {
            for(unsigned i=0;i<count;i++) actual[i]=target[i]=axes[i].center;
            active=true;
        } else if (!active) return stop();
        else if (!strcmp(msg,"neutral")) {
            if(remaining) return stop();
            for(unsigned i=0;i<count;i++) target[i]=axes[i].center;
        } else if (local && count<12 && !strncmp(msg,"jog ",4)) {
            if (strlen(msg)<7 || msg[4]<'0' || msg[4]>='0'+int(count) ||
                msg[5]!=' ' || (msg[6]!='+' && msg[6]!='-') || msg[7]) return stop();
            unsigned i=msg[4]-'0';
            int p=target[i]+(msg[6]=='+'?1:-1)*axes[i].sign*axes[i].step;
            if(p<axes[i].low || p>axes[i].high) return stop();
            target[i]=p;
        } else if (strcmp(msg,"hold")) {
            if(count!=12 || remaining) return stop();
            for(unsigned i=0;i<count;i++)
                if(actual[i]!=axes[i].center || target[i]!=axes[i].center) return stop();
            unsigned start=0;
            while(start<size && strcmp(poses[start].name,msg)) start++;
            if(start==size) return stop();
            unsigned end=start;
            while(end<size && !strcmp(poses[end].name,msg)){
                if(!poses[end].approved) return stop();
                for(unsigned i=0;i<count;i++) {
                    int64_t v=axes[i].center+int64_t(axes[i].sign)*poses[end].offset[i];
                    if(v<axes[i].low || v>axes[i].high) return stop();
                }
                end++;
            }
            loadFrame(poses[start]);
            next=poses+start+1;
            remaining=end-start-1;
        }
        last=now;
        return true;
    }
    void advance() {
        if(!active) return;
        bool reached=true;
        for(unsigned i=0;i<count;i++){
            int d=target[i]-actual[i], s=axes[i].step;
            actual[i]+=d>s?s:(d< -s?-s:d);
            if(actual[i]!=target[i]) reached=false;
        }
        if(reached && remaining){loadFrame(*next++);remaining--;}
    }
};
