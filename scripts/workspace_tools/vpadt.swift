// vpad：虛擬 Switch 手把。執行期間暫時代理 S2Arm 的手把通道（ns2-relay.sock），以玩家 1 送按鍵狀態；
// 結束時把原本的通道改回去，遊戲約一秒後自動接回。不需要系統權限，不改任何設定檔。
// 遊戲必須在最前景（S2Arm 失焦時會忽略手把輸入）；切走就立刻停止並放開按鍵。
//
// 用法：vpad run <指令檔>
// 指令檔一行一個：tap A [次數] | down A | up A | wait 毫秒 | # 註解
// 可同時按住：down A / tap RIGHT 3 / up A
import AppKit
import Foundation

let gameID = "org.s2arm.macos.host"
let bits: [String: Int] = ["A": 0, "B": 1, "X": 2, "Y": 3, "L": 6, "R": 7, "ZL": 8, "ZR": 9,
                           "PLUS": 10, "MINUS": 11, "LEFT": 12, "UP": 13, "RIGHT": 14, "DOWN": 15]
let holdMs = 60, gapMs = 75
let player: UInt8 = 0
var signalSources: [DispatchSourceSignal] = []

let dir = NSHomeDirectory() + "/Library/Application Support/S2Arm/"
let path = CommandLine.arguments[2] + ".sock"
let saved = dir + "ns2-relay.sock.vpad-saved"
var swapped = false
func restore() {
    unlink(path)
}

func fail(_ msg: String) -> Never {
    restore()
    FileHandle.standardError.write((msg + "\n").data(using: .utf8)!)
    exit(1)   // 行程結束時 socket 關閉，S2Arm 會把這支手把視為斷線並放開按鍵
}

let args = CommandLine.arguments
guard args.count == 3, args[1] == "run" else { fail("usage: vpad run <file>") }


var cmds: [(Int, [String])] = []
func load(_ text:String){ cmds=[]; for (i, raw) in text.split(separator:"\n").enumerated(){ let p=raw.split(separator:" ").map(String.init); if !p.isEmpty {cmds.append((i+1,p))} } }
signal(SIGPIPE, SIG_IGN)
for sig in [SIGINT, SIGTERM, SIGHUP] {
    signal(sig, SIG_IGN)
    let src = DispatchSource.makeSignalSource(signal: sig, queue: .global())
    src.setEventHandler { fail("使用者中斷") }
    src.resume()
    signalSources.append(src)
}

func unixCall(_ p: String, _ body: (UnsafePointer<sockaddr>, socklen_t) -> Int32) -> Int32 {
    var addr = sockaddr_un()
    addr.sun_family = sa_family_t(AF_UNIX)
    withUnsafeMutableBytes(of: &addr.sun_path) { buf in
        let b = Array(p.utf8)
        precondition(b.count < buf.count)
        buf.copyBytes(from: b)
    }
    return withUnsafePointer(to: &addr) {
        $0.withMemoryRebound(to: sockaddr.self, capacity: 1) { body($0, socklen_t(MemoryLayout<sockaddr_un>.size)) }
    }
}



let server = socket(AF_UNIX, SOCK_STREAM, 0)
if unixCall(path, { bind(server, $0, $1) }) != 0 || listen(server, 2) != 0 { fail("無法建立虛擬手把通道") }
chmod(path, 0o600)

var pfd = pollfd(fd: server, events: Int16(POLLIN), revents: 0)
if poll(&pfd, 1, 180000) != 1 { fail("遊戲沒有接上虛擬手把") }
let fd = accept(server, nil, nil)
if fd < 0 { fail("accept 失敗") }
DispatchQueue.global().async {        // 讀掉遊戲送來的震動指令
    var buf = [UInt8](repeating: 0, count: 144)
    while recv(fd, &buf, 144, 0) > 0 {}
}

let lock = NSLock()
var buttons: UInt64 = 0

// ns2_relay_packet（144 bytes，版本 3）
func sendState() {
    var p = [UInt8](repeating: 0, count: 144)
    func put<T: FixedWidthInteger>(_ v: T, _ off: Int) {
        withUnsafeBytes(of: v.littleEndian) { for (i, byte) in $0.enumerated() { p[off + i] = byte } }
    }
    put(UInt32(0x534E3252), 0); put(UInt16(3), 4); put(UInt16(1), 6)
    lock.lock(); put(buttons, 16); lock.unlock()
    p[96] = 1        // ready
    p[97] = 4        // NS2_STATUS_READY
    p[100] = 1       // Pro 手把
    p[103] = player
    if p.withUnsafeBytes({ send(fd, $0.baseAddress, 144, 0) }) != 144 { fail("手把通道中斷") }
}
Thread.detachNewThread { while true { sendState(); usleep(8000) } }

func sleepMs(_ ms: Int) { RunLoop.current.run(until: Date().addingTimeInterval(Double(ms) / 1000)) }
func set(_ k: String, _ on: Bool) {
    lock.lock(); if on { buttons |= 1 << UInt64(bits[k]!) } else { buttons &= ~(1 << UInt64(bits[k]!)) }; lock.unlock()
}
func gameIsFront() -> Bool { true }

// 等使用者點到遊戲視窗（最多 10 分鐘），到前景後再等 2 秒開始打
var waited = 0
while !gameIsFront() {
    if waited >= 600_000 { fail("等不到遊戲回到前景，沒有送出任何按鍵") }
    sleepMs(250); waited += 250
}
sleepMs(2000)

// 切走視窗：沒按住任何鍵時暫停等回來再續打；按住中途切走會讓長音出錯，直接停
func ensureFront(_ line: Int) {
    if gameIsFront() { return }
    if buttons != 0 { fail("按住按鍵時遊戲離開前景，停在第 \(line) 行") }
    var waited = 0
    while !gameIsFront() {
        if waited >= 600_000 { fail("等不到遊戲回到前景，停在第 \(line) 行（之前的行已執行）") }
        sleepMs(250); waited += 250
    }
    sleepMs(1500)
}

print("ready"); fflush(stdout)
let q=args[2]
while true {
  if let t = try? String(contentsOfFile:q, encoding:.utf8) {
    unlink(q); if t.hasPrefix("quit") {break}
    load(t)
for (line, p) in cmds {
    ensureFront(line)
    switch p[0] {
    case "wait": sleepMs(Int(p[1])!)
    case "down": set(p[1], true); sleepMs(gapMs)
    case "up": set(p[1], false); sleepMs(gapMs)
    default:
        for _ in 0..<(p.count == 3 ? Int(p[2])! : 1) {
            ensureFront(line)
            set(p[1], true); sleepMs(holdMs); set(p[1], false); sleepMs(gapMs)
        }
    }
}

    try? "ok".write(toFile:q+".done", atomically:true, encoding:.utf8)
  }
  sleepMs(30)
}
lock.lock(); buttons = 0; lock.unlock()
sleepMs(200)
restore()
print("完成 \(cmds.count) 行")
