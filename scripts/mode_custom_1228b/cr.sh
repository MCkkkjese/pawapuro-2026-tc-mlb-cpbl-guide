grep -a "【红】崩溃原始现场" host.log | tail -1 | cut -c1-200
grep -a "【红】CRASH 信号\|^\[s2a\]   #[0-9]* main" host.log | sed 's/（_ZN[^）]*）//g' | tail -12 | cut -c1-160
grep -a -A9 "【红】崩溃原始现场" host.log | sed -n 2,10p | cut -c1-90
