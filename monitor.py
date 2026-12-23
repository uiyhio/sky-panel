#!/usr/bin/env python3
import json, os
from http.server import HTTPServer, BaseHTTPRequestHandler

Q = chr(39)

def stats():
    try:
        with open('/proc/stat') as f:
            cpu = [int(x) for x in f.readline().split()[1:]]
        with open('/proc/meminfo') as f:
            mem = {l.split(':')[0]: int(l.split()[1]) for l in f if 'MemTotal' in l or 'MemAvailable' in l}
        up = float(open('/proc/uptime').readline().split()[0])
        return {
            'cpu_pct': round(100 - (cpu[4] + cpu[5]) / (sum(cpu) + 1) * 100, 1),
            'mem_total': round(mem.get('MemTotal', 0) / 1024),
            'mem_used': round((mem.get('MemTotal', 0) - mem.get('MemAvailable', 0)) / 1024),
            'up': int(up), 'load': os.getloadavg(),
        }
    except Exception:
        return {'cpu_pct': 0, 'mem_total': 0, 'mem_used': 0, 'up': 0, 'load': [0, 0, 0]}

PAGE = (
    "<!DOCTYPE html><html lang=" + Q + "fa" + Q + " dir=" + Q + "rtl" + Q + ">"
    "<head><meta charset=" + Q + "utf-8" + Q + ">"
    "<meta name=" + Q + "viewport" + Q + " content=" + Q + "width=device-width,initial-scale=1" + Q + ">"
    "<title>Cyber Monitor</title><style>"
    "body{margin:0;background:#030a08;color:#0f8;font-family:Consolas,monospace;overflow:hidden}"
    "canvas{position:fixed;top:0;right:0;opacity:.28;z-index:0}"
    ".wrap{position:relative;z-index:1;padding:24px}"
    "h1{color:#0fa;text-shadow:0 0 18px #0fa;font-size:24px}"
    ".box{border:1px solid #0fa5;border-radius:12px;padding:16px 20px;margin:12px 0;background:#041712cc;max-width:560px}"
    ".big{font-size:32px;color:#7fffd4;text-shadow:0 0 12px #0fa}"
    ".bar{height:12px;background:#05251d;border-radius:6px;overflow:hidden;margin-top:6px}"
    ".bar i{display:block;height:100%;background:linear-gradient(90deg,#0fa,#7fffd4);box-shadow:0 0 10px #0fa;transition:width .6s}"
    ".k{color:#9fdfc9;font-size:14px}.g{color:#0fa}"
    "</style></head><body><canvas id=" + Q + "c" + Q + "></canvas><div class=" + Q + "wrap" + Q + ">"
    "<h1>&#128421; CYBER MONITOR &mdash; LIVE</h1>"
    "<div class=" + Q + "box" + Q + "><div class=" + Q + "k" + Q + ">CPU</div><div class=" + Q + "big" + Q + " id=" + Q + "cpu" + Q + ">&ndash;</div>"
    "<div class=" + Q + "bar" + Q + "><i id=" + Q + "cpub" + Q + "></i></div></div>"
    "<div class=" + Q + "box" + Q + "><div class=" + Q + "k" + Q + ">MEMORY</div><div class=" + Q + "big" + Q + " id=" + Q + "mem" + Q + ">&ndash;</div>"
    "<div class=" + Q + "bar" + Q + "><i id=" + Q + "memb" + Q + "></i></div></div>"
    "<div class=" + Q + "box" + Q + "><span class=" + Q + "k" + Q + ">UPTIME: </span><span class=" + Q + "g" + Q + " id=" + Q + "up" + Q + ">&ndash;</span><br>"
    "<span class=" + Q + "k" + Q + ">LOAD: </span><span class=" + Q + "g" + Q + " id=" + Q + "load" + Q + ">&ndash;</span></div>"
    "<div class=" + Q + "k" + Q + " style=" + Q + "opacity:.6" + Q + ">Made with Perch Desktop &mdash; refreshes every second</div>"
    "</div><script>"
    "const cv=document.getElementById(" + Q + "c" + Q + "),x=cv.getContext(" + Q + "2d" + Q + ");"
    "cv.width=innerWidth;cv.height=innerHeight;"
    "const cols=Math.floor(cv.width/14),drops=Array(cols).fill(1);"
    "const chars=" + Q + "01++<>*#$%&/@|ABCDEF" + Q + ";"
    "function rain(){x.fillStyle=" + Q + "rgba(3,10,8,.08)" + Q + ";x.fillRect(0,0,cv.width,cv.height);"
    "x.fillStyle=" + Q + "#0fa" + Q + ";x.font=" + Q + "14px monospace" + Q + ";"
    "drops.forEach((d,i)=>{x.fillText(chars[Math.random()*chars.length|0],i*14,d*14);"
    "drops[i]=d*14>cv.height&&Math.random()>.975?1:d+1});}"
    "setInterval(rain,45);"
    "async function tick(){try{const s=await(await fetch(" + Q + "/stats.json" + Q + ")).json();"
    "document.getElementById(" + Q + "cpu" + Q + ").textContent=s.cpu_pct+" + Q + "%" + Q + ";"
    "document.getElementById(" + Q + "cpub" + Q + ").style.width=s.cpu_pct+" + Q + "%" + Q + ";"
    "document.getElementById(" + Q + "mem" + Q + ").textContent=s.mem_used+" + Q + " / " + Q + "+s.mem_total+" + Q + " MB" + Q + ";"
    "document.getElementById(" + Q + "memb" + Q + ").style.width=(s.mem_used/Math.max(1,s.mem_total)*100)+" + Q + "%" + Q + ";"
    "const h=Math.floor(s.up/3600),m=Math.floor(s.up%3600/60);"
    "document.getElementById(" + Q + "up" + Q + ").textContent=h+" + Q + "h " + Q + "+m+" + Q + "m" + Q + ";"
    "document.getElementById(" + Q + "load" + Q + ").textContent=s.load.map(v=>v.toFixed(2)).join(" + Q + " | " + Q + ");}catch(e){}}"
    "tick();setInterval(tick,1000);"
    "</script></body></html>"
).encode()


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/stats.json':
            body = json.dumps(stats()).encode()
            self.send_response(200); self.send_header('Content-Type', 'application/json')
        else:
            body = PAGE
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass


HTTPServer(('0.0.0.0', 8000), H).serve_forever()