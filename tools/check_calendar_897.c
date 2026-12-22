#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "pk_voxel_calendar.h"
int main(void){
    unsigned events=0, snow=0, changes=0;
    for(time_t start=1767225600;start<1798761600;start+=10800){
        struct VoxelCalendarSample a[12];
        for(int pass=0;pass<2;pass++){
            _putenv(pass?"TZ=JST-9":"TZ=PST8PDT");
            _tzset();
            for(int i=0;i<12;i++){
                time_t now=start+i*900;
                struct VoxelCalendarSample x=voxelCalendarReference(now,1);
                assert(x.valid && x.weatherBlend<=256 && x.snowCover<=256);
                if(!pass){
                    a[i]=x;
                    events+=x.passing;
                    snow+=x.snowCover>0;
                    struct VoxelCalendarSample local=voxelCalendarAtSystemTime(now);
                    changes+=local.season!=x.season;
                }else assert(!memcmp(&a[i],&x,sizeof x));
            }
        }
    }
    assert(events && snow && changes);
    printf("35040 UTC samples across two timezones. Passing events %u, snow cover %u, local season differences %u\n",events,snow,changes);
}
