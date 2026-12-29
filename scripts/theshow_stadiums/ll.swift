import VideoToolbox
import Foundation
// ll in.raw out.raw w h n : n 張 8 位元灰階，放大 2 倍
@available(macOS 26.0,*) func go() async throws {
 let a=CommandLine.arguments,w=Int(a[3])!,h=Int(a[4])!,n=Int(a[5])!;let d=[UInt8](try Data(contentsOf:URL(fileURLWithPath:a[1])))
 let c=VTLowLatencySuperResolutionScalerConfiguration(frameWidth:w,frameHeight:h,scaleFactor:2)
 let p=VTFrameProcessor();try p.startSession(configuration:c)
 func mk(_ at:[String:any Sendable],_ W:Int,_ H:Int)->CVPixelBuffer{var b:CVPixelBuffer?;var f=(at[kCVPixelBufferPixelFormatTypeKey as String] as? OSType) ?? kCVPixelFormatType_420YpCbCr8BiPlanarFullRange
  if let l=at[kCVPixelBufferPixelFormatTypeKey as String] as? [OSType]{f=l.contains(kCVPixelFormatType_420YpCbCr8BiPlanarFullRange) ? kCVPixelFormatType_420YpCbCr8BiPlanarFullRange:l[0]}
  var t=at as [String:Any];t[kCVPixelBufferPixelFormatTypeKey as String]=f;CVPixelBufferCreate(nil,W,H,f,t as CFDictionary,&b);return b!}
 var out=Data()
 for i in 0..<n{
  let s=mk(c.sourcePixelBufferAttributes,w,h),o=mk(c.destinationPixelBufferAttributes,w*2,h*2)
  if i==0{let f=CVPixelBufferGetPixelFormatType(s);print("fmt",String(format:"%08x",f))}
  let full=CVPixelBufferGetPixelFormatType(s)==kCVPixelFormatType_420YpCbCr8BiPlanarFullRange
  CVPixelBufferLockBaseAddress(s,[]);let y=CVPixelBufferGetBaseAddressOfPlane(s,0)!.assumingMemoryBound(to:UInt8.self),r=CVPixelBufferGetBytesPerRowOfPlane(s,0)
  for j in 0..<h{for k in 0..<w{let v=Int(d[i*w*h+j*w+k]);y[j*r+k]=UInt8(full ? v:16+v*219/255)}}
  memset(CVPixelBufferGetBaseAddressOfPlane(s,1)!,128,CVPixelBufferGetBytesPerRowOfPlane(s,1)*CVPixelBufferGetHeightOfPlane(s,1));CVPixelBufferUnlockBaseAddress(s,[])
  let P=VTLowLatencySuperResolutionScalerParameters(sourceFrame:VTFrameProcessorFrame(buffer:s,presentationTimeStamp:CMTime(value:CMTimeValue(i),timescale:30))!,destinationFrame:VTFrameProcessorFrame(buffer:o,presentationTimeStamp:CMTime(value:CMTimeValue(i),timescale:30))!)
  _=try await p.process(parameters:P)
  CVPixelBufferLockBaseAddress(o,.readOnly);let q=CVPixelBufferGetBaseAddressOfPlane(o,0)!.assumingMemoryBound(to:UInt8.self),R=CVPixelBufferGetBytesPerRowOfPlane(o,0)
  for j in 0..<h*2{if full{out.append(q+j*R,count:w*2)}else{out.append(contentsOf:(0..<w*2).map{UInt8(max(0,min(255,(Int(q[j*R+$0])-16)*255/219)))})}}
  CVPixelBufferUnlockBaseAddress(o,.readOnly)
 }
 p.endSession();try out.write(to:URL(fileURLWithPath:a[2]))
}
if #available(macOS 26.0,*){try await go()}
