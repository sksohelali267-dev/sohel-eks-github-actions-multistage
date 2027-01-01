import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pathnex Travel</title>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600&family=Barlow:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{--ink:#10284b;--sky:#eaf2fa;--card:#fff;--sun:#ffc830;--line:#c5d5e8}
*{box-sizing:border-box}
body{margin:0;background:var(--sky);color:var(--ink);font:16px/1.5 Barlow,system-ui,sans-serif}
header{background:var(--ink);color:#fff;padding:32px 20px 72px}
main,header div{max-width:760px;margin:auto}
h1,h2{font-family:"Barlow Condensed",sans-serif;line-height:1.05;margin:0}
h1{font-size:clamp(40px,8vw,64px)}
h2{font-size:30px;margin:36px 0 8px}
main{padding:0 20px 48px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:20px}
.search{margin-top:-44px;border-top:6px solid var(--sun)}
.fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
label{font-weight:600;display:block}
input,select{width:100%;padding:10px;margin-top:4px;font:inherit;color:var(--ink);border:1px solid var(--line);border-radius:6px;background:#fff}
ul{list-style:none;margin:0;padding:0}
li{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:14px 0;border-bottom:1px solid var(--line)}
li strong{font:600 26px "Barlow Condensed",sans-serif;display:block}
button{font:600 15px Barlow,sans-serif;background:var(--sun);color:var(--ink);border:0;border-radius:6px;padding:10px 18px;cursor:pointer}
button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #2d7ff9;outline-offset:2px}
#status{min-height:24px;font-weight:600}
</style>
</head>
<body>
<header><div><h1>Where are you headed?</h1><p>Book a short break with Pathnex Travel.</p></div></header>
<main>
<section class="panel search">
  <div class="fields">
    <label>Your name<input id="name" autocomplete="name"></label>
    <label>Travel date<input id="date" type="date"></label>
    <label>Travellers<select id="people"><option>1</option><option>2</option><option>3</option><option>4</option></select></label>
  </div>
  <p id="status" role="status"></p>
</section>
<h2>Trips</h2>
<ul id="trips"></ul>
<h2>Your bookings</h2>
<ul id="bookings"></ul>
</main>
<script>
const trips=[["Goa","4 days by the sea",12500],["Darjeeling","3 days in tea country",8900],["Jaipur","3 days of forts and markets",9800],["Kerala","5 days on the backwaters",18400]];
const $=id=>document.getElementById(id);
const money=n=>"\\u20b9"+n.toLocaleString("en-IN");
const today=new Date();
$("date").min=new Date(today-today.getTimezoneOffset()*60000).toISOString().slice(0,10);
let saved=[];
try{saved=JSON.parse(localStorage.getItem("bookings"))||[]}catch(e){}
function row(list,title,detail,label,action){
  const li=document.createElement("li"),text=document.createElement("div");
  const head=document.createElement("strong"),sub=document.createElement("span"),btn=document.createElement("button");
  head.textContent=title;sub.textContent=detail;btn.textContent=label;btn.onclick=action;
  text.append(head,sub);li.append(text,btn);list.append(li);
}
function store(){try{localStorage.setItem("bookings",JSON.stringify(saved))}catch(e){}show()}
function show(){
  $("bookings").textContent=saved.length?"":"No bookings yet. Choose a trip above.";
  saved.forEach((b,i)=>row($("bookings"),b.place,b.detail,"Cancel booking",()=>{saved.splice(i,1);$("status").textContent="Booking cancelled.";store()}));
}
trips.forEach(([place,about,price])=>row($("trips"),place,about+", "+money(price)+" per person","Book trip",()=>{
  const name=$("name").value.trim(),date=$("date").value,people=Number($("people").value);
  if(!name||!date||date<$("date").min){$("status").textContent="Enter your name and a travel date from today onwards.";$(name?"date":"name").focus();return}
  saved.push({place,detail:name+", "+date+", travellers: "+people+", total "+money(price*people)});
  $("status").textContent="Booked "+place+".";store();
}));
show();
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.send(200, "text/html; charset=utf-8", PAGE.encode())
        elif self.path == "/api/info":
            self.respond(200, {"service": "pathnex", "version": os.getenv("PATHNEX_VERSION", "local")})
        elif self.path in ("/healthz", "/readyz"):
            self.respond(200, {"status": "ok"})
        else:
            self.respond(404, {"error": "not found"})

    def respond(self, status, body):
        self.send(status, "application/json", json.dumps(body).encode())

    def send(self, status, content_type, payload):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 8080), Handler) as server:
        server.serve_forever()
