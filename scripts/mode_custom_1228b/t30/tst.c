extern void fill30(unsigned char**c);
void tst(unsigned char**c){unsigned*id=(unsigned*)(c[2]+4);for(int i=0;i<16;i++){id[i]=i<11?0xfb+i:0x112+i-11;id[i+16]=0x4d;}fill30(c);}
