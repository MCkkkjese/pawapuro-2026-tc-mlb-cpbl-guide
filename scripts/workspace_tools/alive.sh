kill -0 $(cat /Volumes/威中Mac/實況野球2026/工作區/host.pid) 2>/dev/null && ! grep -q "崩溃原始现场" /Volumes/威中Mac/實況野球2026/工作區/host.log && echo 活著 || echo 當了
