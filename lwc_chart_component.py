"""Lightweight Charts v5 drawing workspace for the Advanced SMC Chart.

The Python SMC engines remain the source of truth. This module only translates
the existing Plotly figure's data/overlays into a browser-side chart.
"""
import json
import streamlit.components.v1 as components
from plotly.utils import PlotlyJSONEncoder


_LWC_HTML = r"""
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
html,body{margin:0;padding:0;background:#0e1117;color:#d1d4dc;font-family:Arial,sans-serif}
#shell{width:100%;background:#0e1117}
#toolbar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:8px 6px;border-bottom:1px solid #30343b}
button,select{background:#202631;color:#e5e7eb;border:1px solid #48515e;border-radius:5px;padding:6px 9px;font-size:12px;cursor:pointer}
button:hover{background:#303b4b}
button.active{background:#14532d;border-color:#22c55e}
.group{display:flex;gap:4px;align-items:center;flex-wrap:wrap}
.sep{height:24px;border-left:1px solid #3b424c;margin:0 3px}
#chart{height:560px;width:100%}
#status{font-size:11px;color:#9ca3af;padding:5px 8px}
#fileInput{display:none}
</style>
</head>
<body>
<div id="shell">
 <div id="toolbar">
  <div class="group">
   <select id="tool">
    <option value="">Cursor / Pan</option>
    <option value="trend-line">Trendline</option>
    <option value="ray">Ray</option>
    <option value="horizontal-line">Horizontal Line</option>
    <option value="vertical-line">Vertical Line</option>
    <option value="parallel-channel">Parallel Channel</option>
    <option value="fib-retracement">Fibonacci Retracement</option>
    <option value="trend-based-fib-extension">Fib Extension</option>
    <option value="gann-fan">Gann Fan</option>
    <option value="gann-box">Gann Box</option>
    <option value="elliott-impulse">Elliott Impulse Wave</option>
    <option value="elliott-correction">Elliott Correction</option>
    <option value="rectangle">Rectangle</option>
    <option value="circle">Circle</option>
    <option value="triangle">Triangle</option>
    <option value="arrow">Arrow</option>
    <option value="brush">Brush</option>
    <option value="text">Text</option>
    <option value="note">Note</option>
    <option value="long-position">Long Position</option>
    <option value="short-position">Short Position</option>
    <option value="fixed-range-volume-profile">Fixed Range Volume Profile</option>
    <option value="anchored-vwap">Anchored VWAP</option>
    <option value="price-range">Price Range</option>
   </select>
   <select id="magnet"><option value="off">Magnet Off</option><option value="weak" selected>Magnet Weak</option><option value="strong">Magnet Strong</option></select>
  </div>
  <span class="sep"></span>
  <div class="group">
   <button id="export">Export Drawings JSON</button>
   <button id="import">Import JSON</button>
   <input id="fileInput" type="file" accept=".json,application/json">
  </div>
  <span class="sep"></span>
  <div class="group">
   <button data-indicator="sma">SMA 20</button>
   <button data-indicator="ema">EMA 20</button>
   <button data-indicator="rsi">RSI 14</button>
   <button data-indicator="macd">MACD</button>
  </div>
 </div>
 <div id="chart"></div>
 <div id="status">Loading chart…</div>
</div>
<script type="importmap">
{
 "imports":{
  "lightweight-charts":"https://esm.sh/lightweight-charts@5.2.1",
  "lightweight-charts-drawing":"https://esm.sh/lightweight-charts-drawing@0.12.2?external=lightweight-charts",
  "lightweight-charts-indicators":"https://esm.sh/lightweight-charts-indicators@0.30.0?external=lightweight-charts,oakscriptjs",
  "lightweight-charts-indicators/render":"https://esm.sh/lightweight-charts-indicators@0.30.0/render?external=lightweight-charts,oakscriptjs",
  "oakscriptjs":"https://esm.sh/oakscriptjs@0.17.0"
 }
}
</script>
<script type="module">
import {createChart,ColorType,CandlestickSeries,HistogramSeries,LineSeries,createSeriesMarkers} from "lightweight-charts";
import {DrawingManager} from "lightweight-charts-drawing";

const payload = __PAYLOAD__;
const el = document.getElementById("chart");
const statusEl = document.getElementById("status");
const say = (message) => { statusEl.textContent = message; };
const toTime = (value) => {
  if (typeof value === "number") return Math.floor(value);
  const d = new Date(value);
  return Math.floor(d.getTime()/1000);
};
const bars = (payload.bars || []).filter(b => Number.isFinite(b.open) && Number.isFinite(b.high) && Number.isFinite(b.low) && Number.isFinite(b.close)).map(b => ({
 time:toTime(b.time),open:Number(b.open),high:Number(b.high),low:Number(b.low),close:Number(b.close),volume:Number(b.volume||0)
}));
if (!bars.length) {
 say("No valid OHLC data was supplied by the SMC engine."); throw new Error("No chart bars");
}
const chart = createChart(el,{
 width:el.clientWidth,height:560,
 layout:{background:{type:ColorType.Solid,color:"#0e1117"},textColor:"#d1d4dc",fontFamily:"Arial"},
 grid:{vertLines:{color:"rgba(150,150,150,.10)"},horzLines:{color:"rgba(150,150,150,.10)"}},
 rightPriceScale:{visible:true,borderColor:"#48515e",scaleMargins:{top:.06,bottom:.22}},
 leftPriceScale:{visible:false},
 timeScale:{borderColor:"#48515e",timeVisible:false,secondsVisible:false,rightOffset:8},
 crosshair:{mode:0},
 localization:{priceFormatter:(p)=>Number(p).toFixed(2)}
});
const candle = chart.addSeries(CandlestickSeries,{
 upColor:"#00A878",downColor:"#D32F2F",borderUpColor:"#008F68",borderDownColor:"#C62828",
 wickUpColor:"#008F68",wickDownColor:"#C62828",priceLineVisible:true,lastValueVisible:true
});
candle.setData(bars.map(({time,open,high,low,close})=>({time,open,high,low,close})));
const volume = chart.addSeries(HistogramSeries,{
 priceScaleId:"volume",priceFormat:{type:"volume"},lastValueVisible:false,priceLineVisible:false,
 base:0,scaleMargins:{top:.82,bottom:0}
});
volume.setData(bars.map((b)=>({time:b.time,value:b.volume,color:b.close>=b.open?"rgba(0,179,134,.55)":"rgba(239,83,80,.55)"})));
chart.priceScale("volume").applyOptions({scaleMargins:{top:.82,bottom:0},visible:true,borderColor:"#48515e"});
const draw = new DrawingManager(chart,candle,{bars,magnet:"weak",touchHitTolerance:18,stayInDrawingMode:false});
const storageKey = "dse-smc-drawings:" + payload.symbol + ":" + payload.timeframe;
try { draw.importJSON(localStorage.getItem(storageKey) || "[]"); } catch(e) { say("Saved drawings could not be restored; a clean workspace is ready."); }
draw.on("change",()=>{try{localStorage.setItem(storageKey,draw.exportJSON());}catch(e){}});
document.getElementById("tool").addEventListener("change",e=>draw.setTool(e.target.value||null));
document.getElementById("magnet").addEventListener("change",e=>draw.setMagnet(e.target.value));
document.getElementById("export").addEventListener("click",()=>{
 const blob=new Blob([draw.exportJSON()],{type:"application/json"});
 const url=URL.createObjectURL(blob);const a=document.createElement("a");
 a.href=url;a.download=payload.symbol+"_"+payload.timeframe+"_drawings.json";a.click();URL.revokeObjectURL(url);
});
document.getElementById("import").addEventListener("click",()=>document.getElementById("fileInput").click());
document.getElementById("fileInput").addEventListener("change",e=>{
 const file=e.target.files&&e.target.files[0];if(!file)return;
 const reader=new FileReader();reader.onload=()=>{try{draw.importJSON(String(reader.result));localStorage.setItem(storageKey,draw.exportJSON());say("Drawing JSON imported.");}catch(err){say("Invalid drawing JSON: "+err.message);}};
 reader.readAsText(file);e.target.value="";
});

// Translate the existing Python/Plotly SMC overlays; the SMC calculations are unchanged.
const overlaySeries=[];
const markers=[];
for (const trace of (payload.traces||[])) {
 const type=trace.type||"";
 if(type==="scatter" && (trace.mode||"").includes("lines") && trace.x && trace.y && trace.x.length>1){
  const pts=trace.x.map((x,i)=>({time:toTime(x),value:Number(trace.y[i])})).filter(p=>Number.isFinite(p.value));
  if(pts.length>1){
   const line=chart.addSeries(LineSeries,{color:(trace.line&&trace.line.color)||"#38BDF8",lineWidth:Math.max(1,Math.min(4,Math.round((trace.line&&trace.line.width)||2))),lineStyle:(trace.line&&trace.line.dash==="dash"?1:0),priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false});
   line.setData(pts);overlaySeries.push(line);
  }
 } else if(type==="scatter" && (trace.mode||"").includes("markers") && trace.x && trace.y){
  trace.x.forEach((x,i)=>{
   const y=Number(trace.y[i]);if(!Number.isFinite(y))return;
   const color=Array.isArray(trace.marker&&trace.marker.color)?trace.marker.color[i]:(trace.marker&&trace.marker.color)||"#29B6F6";
   markers.push({time:toTime(x),position:"aboveBar",color,shape:"circle",text:(trace.name||"").slice(0,22)});
  });
 }
}
if(markers.length){try{createSeriesMarkers(candle,markers);}catch(e){}}

// Preserve Plotly rectangles as editable native drawing rectangles.
for(const shape of (payload.shapes||[])){
 if(shape.type!=="rect" || shape.x0==null || shape.x1==null || shape.y0==null || shape.y1==null)continue;
 const t0=toTime(shape.x0),t1=toTime(shape.x1),p0=Number(shape.y0),p1=Number(shape.y1);
 if(!Number.isFinite(p0)||!Number.isFinite(p1))continue;
 try{draw.add({kind:"rectangle",points:[{time:t0,price:p0},{time:t1,price:p1}],style:{fillColor:shape.fillcolor||"rgba(41,182,246,.10)",lineColor:(shape.line&&shape.line.color)||"#29B6F6",lineWidth:1}});}catch(e){}
}
for(const ann of (payload.annotations||[])){
 if(ann.x==null||ann.y==null||!ann.text)continue;
 markers.push({time:toTime(ann.x),position:"aboveBar",color:(ann.font&&ann.font.color)||"#F59E0B",shape:"circle",text:String(ann.text).replace(/<[^>]*>/g,"").slice(0,24)});
}
if(markers.length){try{createSeriesMarkers(candle,markers);}catch(e){}}

// Optional technical indicators are loaded on demand, not at initial chart load.
const activeIndicators=new Map();
async function toggleIndicator(id,button){
 try{
  if(activeIndicators.has(id)){activeIndicators.get(id).clear();activeIndicators.delete(id);button.classList.remove("active");return;}
  say("Loading "+id.toUpperCase()+" indicator…");
  const [{indicatorRegistry},{IndicatorRenderer}]=await Promise.all([
   import("lightweight-charts-indicators"),
   import("lightweight-charts-indicators/render")
  ]);
  const entry=indicatorRegistry.find(x=>x.id===id);
  if(!entry)throw new Error("Indicator "+id+" not found in registry");
  const inputs=id==="sma"||id==="ema"?{len:20,src:"close"}:{length:14,src:"close"};
  if(id==="macd")Object.assign(inputs,{fastLength:12,slowLength:26,signalLength:9});
  const context={timeframe:payload.timeframe==="Daily"?"1D":payload.timeframe,symbolType:"stock",currency:"BDT",timezone:"Asia/Dhaka",mintick:.01,lastBarConfirmed:true};
  const result=entry.calculate(bars,inputs,context);
  const renderer=new IndicatorRenderer(chart,{paneIndex:(id==="rsi"||id==="macd")?1:0,mainSeries:candle});
  renderer.render(entry,result,bars,{inputs,reuseSeries:true});
  activeIndicators.set(id,renderer);button.classList.add("active");say(id.toUpperCase()+" enabled.");
 }catch(err){say("Indicator could not load: "+err.message);}
}
document.querySelectorAll("[data-indicator]").forEach(button=>button.addEventListener("click",()=>toggleIndicator(button.dataset.indicator,button)));
const resizeObserver=new ResizeObserver(entries=>{for(const entry of entries){const w=Math.floor(entry.contentRect.width);if(w>0)chart.applyOptions({width:w});}});
resizeObserver.observe(el);
chart.timeScale().fitContent();
say(payload.symbol+" · "+payload.timeframe+" · "+bars.length.toLocaleString()+" candles · Lightweight Charts v5");
</script>
</body>
</html>
"""


def render_lightweight_chart(fig, symbol, timeframe, height=680):
    """Render Lightweight Charts v5 with the existing SMC Plotly overlays."""
    if fig is None:
        return
    spec = fig.to_plotly_json()
    traces = spec.get("data", [])
    candle_trace = next((t for t in traces if t.get("type") == "candlestick"), None)
    if candle_trace is None:
        components.html("<div style='color:#ddd;background:#111;padding:16px'>Chart data unavailable.</div>", height=height)
        return

    x = candle_trace.get("x", [])
    bars = []
    volume_trace = next((t for t in traces if t.get("type") == "bar" and t.get("name") == "Volume"), None)
    volume_by_time = {}
    if volume_trace:
        for i, t in enumerate(volume_trace.get("x", [])):
            volume_by_time[str(t)] = (volume_trace.get("y", [])[i] if i < len(volume_trace.get("y", [])) else 0)
    for i, t in enumerate(x):
        try:
            bars.append({
                "time": str(t),
                "open": float(candle_trace["open"][i]),
                "high": float(candle_trace["high"][i]),
                "low": float(candle_trace["low"][i]),
                "close": float(candle_trace["close"][i]),
                "volume": float(volume_by_time.get(str(t), 0) or 0),
            })
        except (KeyError, TypeError, ValueError, IndexError):
            continue

    payload = {
        "symbol": str(symbol),
        "timeframe": str(timeframe),
        "bars": bars,
        "traces": [t for t in traces if t.get("type") == "scatter"],
        "shapes": spec.get("layout", {}).get("shapes", []),
        "annotations": spec.get("layout", {}).get("annotations", []),
    }
    html = _LWC_HTML.replace("__PAYLOAD__", json.dumps(payload, cls=PlotlyJSONEncoder, separators=(",", ":")))
    components.html(html, height=height, scrolling=False)
