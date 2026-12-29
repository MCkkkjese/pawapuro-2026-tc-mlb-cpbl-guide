#include <stdint.h>
/* LZ4 區塊解壓，可接續前面已解出的內容；o=目前輸出位置，回傳新的位置，錯誤回 -1 */
long lz4h(const uint8_t*s,long n,uint8_t*d,long o,long cap){long i=0;while(i<n){int k=s[i++];long l=k>>4;if(l==15){int v;do{if(i>=n)return -1;v=s[i++];l+=v;}while(v==255);}if(i+l>n||o+l>cap)return -1;while(l--)d[o++]=s[i++];if(i>=n)break;if(i+2>n)return -1;long f=s[i]|s[i+1]<<8;i+=2;long m=k&15;if(m==15){int v;do{if(i>=n)return -1;v=s[i++];m+=v;}while(v==255);}m+=4;if(!f||f>o||o+m>cap)return -1;while(m--){d[o]=d[o-f];o++;}}return o;}
