#include "h.h"
// 休賽季隨機挑聯盟：中職只有第一聯盟，固定挑它（≥51），免得抽到空聯盟當機
extern int lgk(void);extern int RND(void*);
int rl(void*a){return lgk()==1?99:RND(a);}
