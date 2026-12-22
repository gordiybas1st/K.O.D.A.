#include <assert.h>
#include "src/control.h"
// Synthetic fixtures only. Never include these values in a device build.
int main(){
    Axis a[12]={};
    Pose poses[]={{"stand",{},true},{"sit",{},false}};
    for(unsigned n=1;n<=12;n=n==1?3:n*4){
        Control c(a,n);
        a[n-1]={};
        assert(!c.calibrated());
        for(unsigned i=0;i<n;i++){
            a[i]={1100,1500,1900,i%2?-1:1,5};
            poses[0].offset[i]=10+i;
        }
        auto send=[&](const char *s,uint32_t t){return c.command(s,t,poses,2,true);};
        auto enable=[&](){c.poll(false,true,1);c.poll(true,true,2);assert(send("arm",3));};
        assert(!send("arm",0));
        enable();
        if(n==12){
            assert(send("stand",4));
            c.advance();
            for(unsigned i=0;i<n;i++) assert(c.actual[i]==1500+5*a[i].sign);
            for(int j=0;j<5;j++) c.advance();
            for(unsigned i=0;i<n;i++) assert(c.actual[i]==1500+int(10+i)*a[i].sign);
            assert(!send("sit",5));
            enable();poses[0].offset[11]=401;
            assert(!send("stand",4));
            Pose frames[]={{"step_forward",{5},true},{"step_forward",{0},true}};
            enable();assert(c.command("step_forward",4,frames,2,false));
            c.advance();assert(c.actual[0]==1505);
            c.advance();assert(c.actual[0]==1500);
            frames[1].approved=false;
            assert(!c.command("step_forward",5,frames,2,false));
        }else{
            assert(send("jog 0 +",4));c.advance();assert(c.actual[0]==1505);
            assert(!send("jog 3 +",5));
        }
        enable();assert(!send("arm",4));
        enable();assert(!send("invalid",4));
        enable();c.poll(true,true,182);assert(c.active);
        c.poll(true,true,183);assert(!c.active && !send("arm",184));
        enable();c.poll(true,false,4);assert(!c.active && !c.released);
        enable();c.poll(false,true,4);assert(!c.active);
        assert(send("arm",UINT32_MAX-10));c.poll(true,true,169);assert(!c.active);
        a[0].sign=0;assert(!c.calibrated());
    }
}
