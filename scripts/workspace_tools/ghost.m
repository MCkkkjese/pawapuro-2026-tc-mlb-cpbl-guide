// 測試用：視窗永遠在螢幕外、透明度不變、不進 Dock、不搶焦點
#import <AppKit/AppKit.h>
#import <objc/runtime.h>
#import <Metal/Metal.h>
#import <QuartzCore/CAMetalLayer.h>
#define P NSMakePoint(-20000,-20000)
static void sw(Class c,SEL a,id blk,IMP*old){Method m=class_getInstanceMethod(c,a);if(!m)return;IMP n=imp_implementationWithBlock(blk);*old=method_getImplementation(m);if(!class_addMethod(c,a,n,method_getTypeEncoding(m)))method_setImplementation(m,n);}
static id<MTLTexture> T[3];static int ti;static volatile long NF;static id AC;static IMP o9,o10,o11;static NSString*Z=@"/Volumes/威中Mac/實況野球2026/工作區/";
static void shot(void){NSString*r=[Z stringByAppendingString:@"shot.req"];if(access(r.UTF8String,0))return;id<MTLTexture>t;@synchronized(Z){t=T[(ti+1)%3];}if(!t)return;unlink(r.UTF8String);
 static id<MTLCommandQueue>q;if(!q)q=[t.device newCommandQueue];NSUInteger w=t.width,h=t.height,b=w*8;id<MTLBuffer>u=[t.device newBufferWithLength:b*h options:MTLResourceStorageModeShared];id<MTLCommandBuffer>c=[q commandBuffer];id<MTLBlitCommandEncoder>e=[c blitCommandEncoder];
 [e copyFromTexture:t sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0) sourceSize:MTLSizeMake(w,h,1) toBuffer:u destinationOffset:0 destinationBytesPerRow:b destinationBytesPerImage:b*h];[e endEncoding];[c commit];[c waitUntilCompleted];
 FILE*f=fopen([Z stringByAppendingString:@"shot.tmp"].UTF8String,"wb");unsigned H[4]={(unsigned)w,(unsigned)h,(unsigned)t.pixelFormat,0};fwrite(H,1,16,f);fwrite(u.contents,1,b*h,f);fclose(f);rename([Z stringByAppendingString:@"shot.tmp"].UTF8String,[Z stringByAppendingString:@"shot.raw"].UTF8String);}
static IMP o1,o2,o3,o4,o5,o6,o7,o8;
__attribute__((constructor)) static void go(void){
  if(!strstr(getprogname(),"s2arm-host"))return;
  sw(CAMetalLayer.class,@selector(nextDrawable),^id(CAMetalLayer*l){if(l.framebufferOnly)l.framebufferOnly=NO;id<CAMetalDrawable>d=((id(*)(id,SEL))o9)(l,@selector(nextDrawable));if(d&&d.texture.width>400)@synchronized(Z){NF++;ti=(ti+1)%3;T[ti]=d.texture;}return d;},&o9);
  Class U=NSClassFromString(@"CAMetalDisplayLinkUpdate");sw(U,@selector(drawable),^id(id l){id<CAMetalDrawable>d=((id(*)(id,SEL))o10)(l,@selector(drawable));if(d&&d.texture.width>400)@synchronized(Z){NF++;id<MTLTexture>x=d.texture;if(T[ti]!=x){ti=(ti+1)%3;T[ti]=x;}}return d;},&o10);
  sw(CAMetalLayer.class,@selector(setFramebufferOnly:),^(CAMetalLayer*l,BOOL v){((void(*)(id,SEL,BOOL))o11)(l,@selector(setFramebufferOnly:),NO);},&o11);
  AC=[NSProcessInfo.processInfo beginActivityWithOptions:NSActivityUserInitiated|NSActivityLatencyCritical reason:@"test"];
  dispatch_async(dispatch_get_global_queue(0,0),^{for(;;){usleep(100000);@autoreleasepool{shot();static int k;static long pf;if(++k%20==0){FILE*f=fopen([Z stringByAppendingString:@"fps.txt"].UTF8String,"w");fprintf(f,"%.1f\n",(NF-pf)/2.0);fclose(f);pf=NF;}}}});
  Class W=NSWindow.class,A=NSApplication.class;
  sw(W,@selector(constrainFrameRect:toScreen:),^NSRect(id s,NSRect r,id sc){return r;},&o1);
  sw(W,@selector(setFrame:display:),^(id s,NSRect r,BOOL d){r.origin=P;((void(*)(id,SEL,NSRect,BOOL))o2)(s,@selector(setFrame:display:),r,d);},&o2);
  sw(W,@selector(setFrameOrigin:),^(id s,NSPoint p){((void(*)(id,SEL,NSPoint))o3)(s,@selector(setFrameOrigin:),P);},&o3);
  sw(W,@selector(orderWindow:relativeTo:),^(id s,NSWindowOrderingMode m,NSInteger n){[s setFrameOrigin:P];[(NSWindow*)s setCollectionBehavior:NSWindowCollectionBehaviorCanJoinAllSpaces|NSWindowCollectionBehaviorStationary|NSWindowCollectionBehaviorIgnoresCycle|NSWindowCollectionBehaviorFullScreenAuxiliary];((void(*)(id,SEL,NSWindowOrderingMode,NSInteger))o4)(s,@selector(orderWindow:relativeTo:),m==NSWindowOut?m:NSWindowBelow,0);},&o4);
  static IMP o12;sw(W,@selector(occlusionState),^NSUInteger(id s){return 0x2002;},&o12);
  sw(A,@selector(setActivationPolicy:),^BOOL(id s,NSInteger p){return ((BOOL(*)(id,SEL,NSInteger))o5)(s,@selector(setActivationPolicy:),NSApplicationActivationPolicyAccessory);},&o5);
  sw(A,@selector(activateIgnoringOtherApps:),^(id s,BOOL f){},&o6);
  sw(W,@selector(toggleFullScreen:),^(id s,id x){},&o7);
  sw(W,@selector(makeKeyAndOrderFront:),^(id s,id x){[s setFrameOrigin:P];[s orderWindow:NSWindowBelow relativeTo:0];},&o8);
}
