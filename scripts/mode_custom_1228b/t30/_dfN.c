#include "h.h"
// 選秀名冊：0～2399 原版、2400～4799 英文、4800～7199 中文
extern int lgk(void);
int dfN(int i){int k=lgk();return k==2?i+2400:k?i+4800:i;}
