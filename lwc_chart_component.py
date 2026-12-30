import base64
import json
import os
import numpy as np
import pandas as pd
import streamlit.components.v1 as components
from plotly.utils import PlotlyJSONEncoder

_chart_component = components.declare_component(
    "dse_smc_lightweight_chart",
    path=os.path.join(os.path.dirname(__file__), "lwc_chart_frontend"),
)

_HTML = r"""
<div id="lwc" style="background:#ffffff;color:#222;height:100%">
<style>
#lwc{font-family:Arial,sans-serif;box-sizing:border-box}
#lwc #chart-toolbar{display:flex!important;visibility:visible!important;opacity:1!important;position:relative;z-index:30;width:100%;min-height:44px;box-sizing:border-box;align-items:center;gap:6px;flex-wrap:wrap;padding:8px;background:#fff;border-bottom:1px solid #d1d5db;overflow:visible}
#lwc #chart-toolbar select,#lwc #chart-toolbar button{display:inline-flex!important;visibility:visible!important;opacity:1!important;flex:0 0 auto}
#lwc #chart-toolbar optgroup{font-weight:700}
#lwc button{background:#202631;color:#eee;border:1px solid #465164;border-radius:4px;padding:6px 9px;cursor:pointer}
#lwc button.tf.active{background:#2563eb;border-color:#60a5fa}
#lwc:fullscreen{padding:8px;box-sizing:border-box;width:100vw;height:100vh;overflow:hidden}
#lwc .workspace{display:flex;min-width:0;width:100%;height:560px}
#lwc #chart-wrap{position:relative;flex:1;min-width:0;height:100%}
#lwc #chart-label-overlay{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:6;overflow:visible}
#lwc #chart{height:100%;width:100%}
#lwc .workspace{position:relative}
#lwc #performance-panel{display:none;position:absolute;z-index:12;top:8px;right:8px;width:270px;max-width:calc(100% - 16px);box-sizing:border-box;background:rgba(21,27,37,.97);color:#f3f4f6;border:1px solid #465164;border-radius:7px;padding:10px;box-shadow:0 8px 24px rgba(0,0,0,.35);font-size:12px}
#lwc #indicators-panel{display:none;position:absolute;z-index:13;top:8px;left:8px;width:245px;max-width:calc(100% - 16px);box-sizing:border-box;background:rgba(21,27,37,.97);color:#f3f4f6;border:1px solid #465164;border-radius:7px;padding:10px;box-shadow:0 8px 24px rgba(0,0,0,.35);font-size:12px}
#lwc #indicators-panel.open{display:block}
#lwc #indicators-panel header{display:flex;justify-content:space-between;align-items:center;font-weight:700;margin-bottom:8px}
#lwc .indicator-row{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:6px 2px;border-top:1px solid #303a49}
#lwc .indicator-row input{accent-color:#38bdf8;width:16px;height:16px}
#lwc #performance-panel.open{display:block}
#lwc #performance-panel header{display:flex;justify-content:space-between;align-items:center;font-weight:700;margin-bottom:8px}
#lwc .perf-row{display:flex;justify-content:space-between;gap:12px;padding:5px 0;border-top:1px solid #303a49}
#lwc .perf-row span:last-child{font-variant-numeric:tabular-nums;color:#dbeafe;text-align:right}
#lwc .perf-note{color:#9ca3af;font-size:10px;margin-top:7px;line-height:1.4}
#lwc #shares-panel{display:none;flex:0 0 285px;min-width:220px;max-width:36vw;box-sizing:border-box;background:#151b25;color:#f3f4f6;border:1px solid #394456;border-radius:6px;margin-left:8px;overflow:hidden;flex-direction:column}
#lwc #shares-panel.open{display:flex}
#lwc #shares-panel header{padding:10px;border-bottom:1px solid #394456;font-weight:700}
#lwc #share-search{box-sizing:border-box;width:calc(100% - 16px);margin:8px;padding:7px;background:#0e1117;color:#eee;border:1px solid #465164;border-radius:4px}
#lwc #share-list{overflow:auto;min-height:0;flex:1}
#lwc .share-row{display:grid;grid-template-columns:minmax(75px,1fr) 62px 58px;gap:5px;width:100%;text-align:right;border:0;border-bottom:1px solid #293241;border-radius:0;padding:9px 8px;background:transparent;font-size:12px}
#lwc .share-row span:first-child{text-align:left;font-weight:700}
#lwc .share-row:hover{background:#263244}
#lwc .share-positive{color:#22c55e}#lwc .share-negative{color:#f87171}
#lwc:fullscreen .workspace{height:calc(100vh - 64px)}
#lwc:fullscreen #chart{height:100%!important}
@media(max-width:700px){#lwc #shares-panel{flex-basis:220px;min-width:190px}#lwc .workspace{height:520px}}
</style>
<div id="chart-toolbar" class="chart-toolbar" role="toolbar" aria-label="Chart Drawing Tools">
<select id="tool" style="background:#202631;color:#eee;padding:6px"><option value="">Cursor / Pan</option><optgroup label="Trend / Lines"><option value="trend-line">Trendline</option><option value="ray">Ray</option><option value="info-line">Info line</option><option value="extended-line">Extended line</option><option value="trend-angle">Trend angle</option><option value="horizontal-line">Horizontal line</option><option value="horizontal-ray">Horizontal ray</option><option value="vertical-line">Vertical line</option><option value="cross-line">Crossline</option></optgroup><optgroup label="Trend / Channels"><option value="parallel-channel">Parallel channel</option><option value="regression-trend">Regression trend</option><option value="flat-top-bottom">Flat top / bottom</option><option value="disjoint-channel">Disjoint channel</option></optgroup><optgroup label="Trend / Pitchforks"><option value="pitchfork">Pitchfork</option><option value="schiff-pitchfork">Schiff pitchfork</option><option value="modified-schiff-pitchfork">Modified Schiff pitchfork</option><option value="inside-pitchfork">Inside pitchfork</option></optgroup><optgroup label="Fibonacci"><option value="fib-retracement">Fib retracement</option><option value="trend-based-fib-extension">Trend-based fib extension</option><option value="fib-channel">Fib channel</option><option value="fib-time-zone">Fib time zone</option><option value="fib-speed-resistance-fan">Fib speed resistance fan</option><option value="trend-based-fib-time">Trend-based fib time</option><option value="fib-circles">Fib circles</option><option value="fib-spiral">Fib spiral</option><option value="fib-speed-resistance-arcs">Fib speed resistance arcs</option><option value="fib-wedge">Fib wedge</option><option value="pitchfan">Pitchfan</option></optgroup><optgroup label="Gann"><option value="gann-box">Gann box</option><option value="gann-square-fixed">Gann square fixed</option><option value="gann-square">Gann square</option><option value="gann-fan">Gann fan</option></optgroup><optgroup label="Chart patterns"><option value="xabcd-pattern">XABCD pattern</option><option value="cypher-pattern">Cypher pattern</option><option value="head-and-shoulders">Head and shoulders</option><option value="abcd-pattern">ABCD pattern</option><option value="triangle-pattern">Triangle pattern</option><option value="three-drives-pattern">Three drives pattern</option></optgroup><optgroup label="Elliott waves"><option value="elliott-impulse">Elliott impulse</option><option value="elliott-correction">Elliott correction</option><option value="elliott-triangle">Elliott triangle</option><option value="elliott-double-combo">Elliott double combination</option><option value="elliott-triple-combo">Elliott triple combination</option></optgroup><optgroup label="Cycles"><option value="cyclic-lines">Cyclic lines</option><option value="time-cycles">Time cycles</option><option value="sine-line">Sine line</option></optgroup><optgroup label="Forecasting"><option value="long-position">Long position</option><option value="short-position">Short position</option><option value="position-forecast">Position forecast</option><option value="bar-pattern">Bars pattern</option><option value="ghost-feed">Ghost feed</option><option value="sector">Sector</option></optgroup><optgroup label="Volume tools"><option value="anchored-vwap">Anchored VWAP</option><option value="fixed-range-volume-profile">Fixed range volume profile</option><option value="anchored-volume-profile">Anchored volume profile</option></optgroup><optgroup label="Measurements"><option value="price-range">Price range</option><option value="date-range">Date range</option><option value="date-and-price-range">Date and price range</option></optgroup><optgroup label="Brushes"><option value="brush">Brush</option><option value="highlighter">Highlighter</option></optgroup><optgroup label="Arrows"><option value="arrow-marker">Arrow marker</option><option value="arrow">Arrow</option><option value="arrow-mark-up">Arrow mark up</option><option value="arrow-mark-down">Arrow mark down</option></optgroup><optgroup label="Shapes"><option value="rectangle">Rectangle</option><option value="rotated-rectangle">Rotated rectangle</option><option value="path">Path</option><option value="circle">Circle</option><option value="ellipse">Ellipse</option><option value="polyline">Polyline</option><option value="triangle">Triangle</option><option value="arc">Arc</option><option value="curve">Curve</option><option value="double-curve">Double curve</option></optgroup><optgroup label="Text / Annotations"><option value="text">Text</option><option value="note">Note</option><option value="price-note">Price note</option><option value="pin">Pin</option><option value="table">Table</option><option value="callout">Callout</option><option value="comment">Comment</option><option value="price-label">Price label</option><option value="signpost">Signpost</option><option value="flag-mark">Flag mark</option></optgroup><optgroup label="Content"><option value="image">Image</option><option value="font-icon">Font icon</option></optgroup></select>
 <button id="select-drawing" title="Select and move existing drawings">Select</button><button id="undo-drawing" title="Undo last drawing action" disabled>↶ Undo</button><button id="redo-drawing" title="Redo drawing action" disabled>↷ Redo</button><button id="delete-drawing" title="Delete selected drawing(s)" disabled>Delete selected</button><button id="clear-drawings" title="Remove all manual drawings">Clear all</button>
<span id="timeframe-tools" style="display:inline-flex;gap:3px;align-items:center;border-left:1px solid #596273;padding-left:7px">
<button class="tf active" data-tf="D">D</button><button class="tf" data-tf="W">W</button><button class="tf" data-tf="M">M</button><button class="tf" data-tf="6M">6M</button>
</span>
<button id="fullscreen" title="Toggle chart full screen">⛶ Full Screen</button>
<button id="all-shares" title="Show or hide All Shares">☷ All Shares</button>
<button id="performance-toggle" title="Show chart loading performance">◷ Performance</button><button id="indicators-toggle" title="Show or hide daily chart indicators">☷ Daily Indicators</button>
<select id="magnet"><option value="off">Magnet off</option><option value="weak" selected>Magnet weak</option><option value="strong">Magnet strong</option></select>
<button id="export">Export JSON</button><button id="import">Import JSON</button><input id="file" type="file" accept=".json" hidden>
<button data-i="sma">SMA 20</button><button data-i="ema">EMA 20</button><button data-i="rsi">RSI 14</button><button data-i="macd">MACD</button><input id="ind-search" placeholder="Search 1,869 indicators" style="width:170px;padding:6px"><select id="ind-list" style="max-width:230px;padding:6px"><option value="">Load indicator catalogue</option></select><button id="ind-load">Add selected</button>
</div>
<div class="workspace" id="workspace">
  <div id="chart-wrap"><div id="chart"></div></div>
  <aside id="shares-panel">
    <header>All Shares <span id="share-count" style="float:right;color:#9ca3af;font-weight:400"></span></header>
    <input id="share-search" type="search" placeholder="Search share code…">
    <div id="share-list"></div>
  </aside>
  <aside id="indicators-panel">
    <header><span>Daily Indicators — ON / OFF</span><button id="indicators-close" type="button">×</button></header>
    <label class="indicator-row">BOS <input type="checkbox" data-indicator="BOS" checked></label>
    <label class="indicator-row">CHoCH <input type="checkbox" data-indicator="CHoCH" checked></label>
    <label class="indicator-row">Demand / Supply Zones <input type="checkbox" data-indicator="zones" checked></label>
    <label class="indicator-row">Swing High / Low <input type="checkbox" data-indicator="swings"></label>
    <div style="padding:7px 2px 3px;border-top:1px solid #303a49;font-weight:700;color:#93c5fd">Zone Test Status</div>
    <div style="padding:4px 2px 1px;color:#86efac;font-weight:600">Demand Zone</div>
    <label class="indicator-row">Fresh <input type="checkbox" data-zone-type="Demand" data-zone-status="Fresh" checked></label>
    <label class="indicator-row">Tested Once <input type="checkbox" data-zone-type="Demand" data-zone-status="Tested Once" checked></label>
    <label class="indicator-row">Repeatedly Tested <input type="checkbox" data-zone-type="Demand" data-zone-status="Repeatedly Tested" checked></label>
    <label class="indicator-row">Pending Test <input type="checkbox" data-zone-type="Demand" data-zone-status="Pending Test" checked></label>
    <div style="padding:6px 2px 1px;color:#fca5a5;font-weight:600">Supply Zone</div>
    <label class="indicator-row">Fresh <input type="checkbox" data-zone-type="Supply" data-zone-status="Fresh" checked></label>
    <label class="indicator-row">Tested Once <input type="checkbox" data-zone-type="Supply" data-zone-status="Tested Once" checked></label>
    <label class="indicator-row">Repeatedly Tested <input type="checkbox" data-zone-type="Supply" data-zone-status="Repeatedly Tested" checked></label>
    <label class="indicator-row">Pending Test <input type="checkbox" data-zone-type="Supply" data-zone-status="Pending Test" checked></label>
    <label class="indicator-row">Fair Value Gaps (FVG) <input type="checkbox" data-indicator="fvg"></label>
    <label class="indicator-row">Liquidity Sweeps <input type="checkbox" data-indicator="liquidity"></label>
    <label class="indicator-row">Volume <input type="checkbox" data-indicator="volume" checked></label>
  </aside>
  <aside id="performance-panel">
    <header><span>Chart Performance</span><button id="performance-close" type="button">×</button></header>
    <div class="perf-row"><span>Historical Cache</span><span id="perf-cache">—</span></div>
    <div class="perf-row"><span>History Load</span><span id="perf-history">—</span></div>
    <div class="perf-row"><span>Validation / Audit</span><span id="perf-validation">—</span></div>
    <div class="perf-row"><span>SMC Engines</span><span id="perf-engine">—</span></div>
    <div class="perf-row"><span>Confluence</span><span id="perf-confluence">—</span></div>
    <div class="perf-row"><span>Multi-timeframe</span><span id="perf-mtf">—</span></div>
    <div class="perf-row"><span>Chart Build</span><span id="perf-build">—</span></div>
    <div class="perf-row"><span>Chart Init</span><span id="perf-init">—</span></div>
    <div class="perf-row"><strong>Server Total</strong><strong id="perf-total">—</strong></div>
    <div class="perf-note" id="perf-data-note"></div>
  </aside>
</div>
<small id="status">Loading…</small></div>
<script>
/* Keep this listener in the chart document so later Streamlit rerenders
   can refresh the chart without replacing the component iframe itself. */
window.addEventListener("message",event=>{
 const message=event.data||{};
 if(message.type==="streamlit:render"&&message.args&&typeof message.args.html==="string"){
  document.open();document.write(message.args.html);document.close();
 }
});
</script>
<script type="importmap">{"imports":{"lightweight-charts":"https://esm.sh/lightweight-charts@5.2.1","lightweight-charts-drawing":"https://esm.sh/lightweight-charts-drawing@0.12.2?external=lightweight-charts","lightweight-charts-indicators":"https://esm.sh/lightweight-charts-indicators@0.30.0?external=lightweight-charts,oakscriptjs","lightweight-charts-indicators/render":"https://esm.sh/lightweight-charts-indicators@0.30.0/render?external=lightweight-charts,oakscriptjs","oakscriptjs":"https://esm.sh/oakscriptjs@0.17.0","oakscriptjs/script":"https://esm.sh/oakscriptjs@0.17.0/script"}}</script>
<script type="module">
import {createChart,ColorType,CandlestickSeries,HistogramSeries,LineSeries,createSeriesMarkers} from "lightweight-charts";
import {DrawingManager} from "lightweight-charts-drawing";
const p=__PAYLOAD__, el=document.getElementById("chart"), status=document.getElementById("status");
const chartInitStarted=performance.now();
const shareRows=Array.isArray(p.shares)?p.shares:[];
const perf=p.performance||{};
const perfText=v=>Number.isFinite(Number(v))?Number(v).toFixed(2)+" s":"—";
const indicatorsPanel=document.getElementById("indicators-panel");
document.getElementById("indicators-toggle").onclick=()=>indicatorsPanel.classList.toggle("open");
document.getElementById("indicators-close").onclick=()=>indicatorsPanel.classList.remove("open");
document.getElementById("performance-toggle").onclick=()=>document.getElementById("performance-panel").classList.toggle("open");
document.getElementById("performance-close").onclick=()=>document.getElementById("performance-panel").classList.remove("open");
document.getElementById("perf-cache").textContent=perf.cache_policy||"Symbol cache enabled";
document.getElementById("perf-history").textContent=perfText(perf.history_load_seconds);
document.getElementById("perf-validation").textContent=perfText(perf.validation_seconds);
document.getElementById("perf-engine").textContent=perfText(perf.smc_engine_seconds);
document.getElementById("perf-confluence").textContent=perfText(perf.confluence_seconds);
document.getElementById("perf-mtf").textContent=perfText(perf.multi_timeframe_seconds);
document.getElementById("perf-build").textContent=perfText(perf.chart_build_seconds);
document.getElementById("perf-total").textContent=perfText(perf.server_total_seconds);
document.getElementById("perf-data-note").textContent="Candles: "+(perf.valid_candles??"—")+" valid · "+(perf.invalid_excluded??"—")+" invalid excluded. History load time is measured at the loader boundary; it is not a guaranteed cache HIT/MISS indicator.";
function sendShareSelection(symbol){
 window.parent.postMessage({isStreamlitMessage:true,type:"streamlit:setComponentValue",value:{type:"select_share",symbol:String(symbol)},dataType:"json"},"*");
}
function sendTimeframeSelection(tf){
 status.textContent="Loading "+tf+" timeframe and recalculating SMC…";
 window.parent.postMessage({isStreamlitMessage:true,type:"streamlit:setComponentValue",value:{type:"select_timeframe",timeframe:String(tf)},dataType:"json"},"*");
}
// Accept ISO dates, date-time strings, YYYYMMDD strings, and Unix seconds/milliseconds.
function time(v){
 if(v==null)return NaN;
 if(typeof v==="number"&&Number.isFinite(v))return Math.floor(Math.abs(v)>=1e12?v/1000:v);
 const s=String(v).trim();
 if(/^\d{8}$/.test(s)){
  const iso=s.slice(0,4)+"-"+s.slice(4,6)+"-"+s.slice(6,8)+"T00:00:00Z";
  const ms=Date.parse(iso);return Number.isFinite(ms)?Math.floor(ms/1000):NaN;
 }
 if(/^\d{10,13}$/.test(s)){
  const n=Number(s);return Math.floor(s.length>=13?n/1000:n);
 }
 // Python/pandas timestamps commonly arrive as "YYYY-MM-DD HH:mm:ss".
 // Firefox may reject that space-separated form even though Chromium accepts it.
 let normalized=/^\d{4}-\d{2}-\d{2}$/.test(s)?s+"T00:00:00Z":s;
 normalized=normalized.replace(/^(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2}:\d{2}(?:\.\d+)?)/,"$1T$2");
 // Treat timezone-naive ISO date-times as UTC, matching the date-only path above.
 if(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?$/.test(normalized))normalized+="Z";
 const ms=Date.parse(normalized);
 return Number.isFinite(ms)?Math.floor(ms/1000):NaN;
}
const parsedBars=p.bars.map(b=>({time:time(b.time),open:+b.open,high:+b.high,low:+b.low,close:+b.close,volume:+b.volume||0}));
const validBars=parsedBars.filter(b=>Number.isFinite(b.time)&&[b.open,b.high,b.low,b.close].every(Number.isFinite));
validBars.sort((a,b)=>a.time-b.time);
// Lightweight Charts requires strictly ascending, unique timestamps.
const uniqueBars=new Map();
for(const bar of validBars)uniqueBars.set(bar.time,bar);
let bars=Array.from(uniqueBars.values());
if(!bars.length)throw Error("No OHLC data");
const chart=createChart(el,{width:el.clientWidth,height:560,layout:{background:{type:ColorType.Solid,color:"#ffffff"},textColor:"#222222"},grid:{vertLines:{color:"rgba(0,0,0,.08)"},horzLines:{color:"rgba(0,0,0,.08)"}},rightPriceScale:{visible:true,scaleMargins:{top:.06,bottom:.22}},leftPriceScale:{visible:false},timeScale:{timeVisible:false,rightOffset:8},localization:{priceFormatter:v=>Number(v).toFixed(2)}});
const candle=chart.addSeries(CandlestickSeries,{upColor:"#00A878",downColor:"#D32F2F",borderUpColor:"#008F68",borderDownColor:"#C62828",wickUpColor:"#008F68",wickDownColor:"#C62828"});
candle.setData(bars.map(({time,open,high,low,close})=>({time,open,high,low,close})));
const vol=chart.addSeries(HistogramSeries,{priceScaleId:"volume",priceFormat:{type:"volume"},lastValueVisible:false,priceLineVisible:false});
vol.setData(bars.map(b=>({time:b.time,value:b.volume,color:b.close>=b.open?"rgba(0,179,134,.55)":"rgba(239,83,80,.55)"})));
// Live quote updates arrive independently of Streamlit reruns. The existing
// chart instance is updated in place; historical candles and SMC overlays stay intact.
const liveChannel=typeof BroadcastChannel!=="undefined"?new BroadcastChannel("dse-smc-live-"+String(p.symbol).toUpperCase()):null;
let previousLive=p.live_candle?{...p.live_candle}:null;
let liveQuoteLine=null;
function livePeriodKey(stamp,tf){
 const d=new Date(time(stamp)*1000);
 if(!Number.isFinite(d.getTime()))return "";
 const y=d.getUTCFullYear(),m=d.getUTCMonth()+1;
 if(tf==="Weekly"){
  d.setUTCDate(d.getUTCDate()+((4-d.getUTCDay()+7)%7));
  return d.toISOString().slice(0,10);
 }
 if(tf==="Monthly")return y+"-"+String(m).padStart(2,"0");
 if(tf==="Half-Yearly")return y+"-H"+(m<=6?"1":"2");
 return d.toISOString().slice(0,10);
}
if(liveChannel){
 liveChannel.onmessage=event=>{
  const row=event.data||{};
  if(String(row.symbol||"").toUpperCase()!==String(p.symbol).toUpperCase())return;
   if(row.type==="quote"){
    const ltp=Number(row.ltp), high=row.high==null?null:Number(row.high), low=row.low==null?null:Number(row.low);
    const quoteStatus=String(row.status||"UNAVAILABLE").toUpperCase();
    if(quoteStatus==="UNAVAILABLE"||!Number.isFinite(ltp)||ltp<=0){
     if(liveQuoteLine){candle.removePriceLine(liveQuoteLine);liveQuoteLine=null;}
     status.textContent=String(p.symbol)+" · UNAVAILABLE · "+String(row.reason||"No verified current quote");
     return;
    }
    if(high!==null&&(!Number.isFinite(high)||high<ltp))return;
    if(low!==null&&(!Number.isFinite(low)||low>ltp))return;
    if(liveQuoteLine)candle.removePriceLine(liveQuoteLine);
    const isLive=quoteStatus==="LIVE";
    liveQuoteLine=candle.createPriceLine({
     price:ltp,color:isLive?"#1565C0":"#8A6D3B",lineWidth:2,lineStyle:2,
     axisLabelVisible:true,title:(quoteStatus==="MARKET CLOSED"?"LAST LTP":quoteStatus+" LTP")
    });
    status.textContent=String(p.symbol)+" · "+quoteStatus+" · "+String(row.source||"No source")+" · Tk "+ltp.toFixed(2)+" · "+String(row.updated_at||"updated")+(row.reason?" · "+String(row.reason):"");
    return;
   }
  if(liveQuoteLine){candle.removePriceLine(liveQuoteLine);liveQuoteLine=null;}
  const t=time(row.date), values=[row.open,row.high,row.low,row.close,row.volume].map(Number);
  if(!Number.isFinite(t)||!values.every(Number.isFinite)||values[0]<=0||values[1]<Math.max(values[0],values[3])||values[2]>Math.min(values[0],values[3])||values[4]<0)return;
  const last=bars[bars.length-1], targetKey=livePeriodKey(t,p.timeframe);
  if(!targetKey)return;
  if(p.timeframe==="Daily"){
   if(last&&t<last.time)return;
   const dailyBar={time:t,open:values[0],high:values[1],low:values[2],close:values[3],volume:values[4]};
   if(last&&t===last.time)bars[bars.length-1]=dailyBar;else bars.push(dailyBar);
   candle.update({time:t,open:dailyBar.open,high:dailyBar.high,low:dailyBar.low,close:dailyBar.close});
   vol.update({time:t,value:dailyBar.volume,color:dailyBar.close>=dailyBar.open?"rgba(0,179,134,.55)":"rgba(239,83,80,.55)"});
  }else{
   // Aggregate only when this period already exists in verified chart history.
   // Never invent a weekly/monthly/half-yearly Open for a missing period.
   if(!last||livePeriodKey(last.time,p.timeframe)!==targetKey)return;
   const previousInPeriod=previousLive&&livePeriodKey(previousLive.date,p.timeframe)===targetKey;
   const sameLiveDate=previousLive&&String(previousLive.date)===String(row.date);
   const volumeDelta=previousInPeriod?(sameLiveDate?values[4]-Number(previousLive.volume||0):values[4]):values[4];
   const aggregateBar={
    time:last.time,open:last.open,high:Math.max(last.high,values[1]),
    low:Math.min(last.low,values[2]),close:values[3],
    volume:Math.max(0,Number(last.volume||0)+volumeDelta)
   };
   bars[bars.length-1]=aggregateBar;
   candle.update({time:aggregateBar.time,open:aggregateBar.open,high:aggregateBar.high,low:aggregateBar.low,close:aggregateBar.close});
   vol.update({time:aggregateBar.time,value:aggregateBar.volume,color:aggregateBar.close>=aggregateBar.open?"rgba(0,179,134,.55)":"rgba(239,83,80,.55)"});
  }
  previousLive={date:String(row.date),open:values[0],high:values[1],low:values[2],close:values[3],volume:values[4]};
  status.textContent=String(p.symbol)+" · Live · "+String(row.updated_at||"updated");
  if(typeof drawOverlayLabels==="function")drawOverlayLabels();
 };
}
const indicatorSeries={BOS:[],CHoCH:[],zones:[],swings:[],fvg:[],liquidity:[]};
function indicatorGroup(name){
 const n=String(name||"").toUpperCase();
 if(n==="BOS"||n.startsWith("WEEKLY BOS")||n.startsWith("MONTHLY BOS"))return "BOS";
 if(n==="CHOCH"||n.includes("CHOCH")||n.includes("MSS"))return "CHoCH";
 if(n.includes("SWING HIGH")||n.includes("SWING LOW"))return "swings";
 if(n.includes("LIQUIDITY SWEEP"))return "liquidity";
 if(n.includes("FVG")||n.includes("FAIR VALUE GAP"))return "fvg";
 if(n.includes("DEMAND")||n.includes("SUPPLY")||n.includes("ORDER BLOCK")||n.includes(" OB"))return "zones";
 return null;
}
chart.priceScale("volume").applyOptions({scaleMargins:{top:.82,bottom:0}});
const dm=new DrawingManager(chart,candle,{bars:()=>bars,magnet:"weak",touchHitTolerance:18,interactive:true,dragToPlace:true,stayInDrawingMode:true});
const key="dse-smc-drawings:"+p.symbol+":"+p.timeframe;
const serverDrawings=p.saved_drawings_json;
const legacyDrawings=serverDrawings===null||serverDrawings===undefined?localStorage.getItem(key):null;
try{dm.importJSON(serverDrawings!==null&&serverDrawings!==undefined?serverDrawings:(legacyDrawings||"[]"))}catch(e){try{dm.importJSON("[]")}catch(ignore){}}
// Older builds stored auto-generated SMC zone rectangles as manual drawings.
// Remove only rectangles matching current zone coordinates; keep user drawings.
try{
 const closePrice=(a,b)=>Number.isFinite(Number(a))&&Number.isFinite(Number(b))&&Math.abs(Number(a)-Number(b))<=Math.max(0.01,Math.max(Math.abs(Number(a)),Math.abs(Number(b)))*0.0001);
 const matchesZone=(d,z)=>{
  if(!d||d.kind!=="rectangle"||!Array.isArray(d.points)||d.points.length<2)return false;
  const a=d.points[0],b=d.points[1];
  const zoneStart=time(z.x0),zoneLow=Math.min(Number(z.y0),Number(z.y1)),zoneHigh=Math.max(Number(z.y0),Number(z.y1));
  if(![Number(a.time),Number(b.time),Number(a.price),Number(b.price),zoneStart,zoneLow,zoneHigh].every(Number.isFinite))return false;
  // Legacy auto-generated S/D rectangles can retain an old endpoint after the
  // zone lifecycle endpoint changes. Match only the same zone start and both
  // price boundaries; do not require the obsolete right endpoint to match.
  const startMatches=[a,b].some(p=>Math.abs(Number(p.time)-zoneStart)<=7*86400);
  const priceBoundsMatch=(closePrice(a.price,zoneLow)&&closePrice(b.price,zoneHigh))||
                         (closePrice(a.price,zoneHigh)&&closePrice(b.price,zoneLow));
  return startMatches&&priceBoundsMatch;
 };
 const stale=dm.drawings().filter(d=>(p.zones||[]).some(z=>matchesZone(d,z)));
 stale.forEach(d=>dm.remove(d.id));
 if(stale.length)localStorage.setItem(key,dm.exportJSON());
}catch(e){}
let saveTimer=null;
function queueSupabaseDrawingSave(){
 const snapshot=dm.exportJSON();
 try{localStorage.setItem(key,snapshot)}catch(e){}
 if(saveTimer)clearTimeout(saveTimer);
 saveTimer=setTimeout(()=>{
  window.parent.postMessage({isStreamlitMessage:true,type:"streamlit:setComponentValue",value:{type:"save_drawings",symbol:String(p.symbol).toUpperCase(),timeframe:String(p.timeframe),drawing_json:snapshot,save_id:String(Date.now())+"-"+Math.random().toString(36).slice(2)},dataType:"json"},"*");
  status.textContent="Saving drawings to Supabase…";
 },700);
}
if((serverDrawings===null||serverDrawings===undefined)&&legacyDrawings&&legacyDrawings!== "[]")queueSupabaseDrawingSave();
dm.on("change",()=>{queueSupabaseDrawingSave();status.textContent="Drawing changed · "+dm.drawings().length+" drawing(s)";});
const toolSelect=document.getElementById("tool");
const toolName=()=>toolSelect.options[toolSelect.selectedIndex]?.text||"Cursor / Pan";
dm.on("tool",()=>{status.textContent="Drawing tool: "+toolName()+" · Ready — click/drag on chart";});
dm.on("add",()=>{status.textContent="Drawing added · "+dm.drawings().length+" total";});
dm.on("remove",()=>{status.textContent="Drawing removed · "+dm.drawings().length+" remaining";});

let historyApplying=false,historyTimer=null;
const undoStack=[dm.exportJSON()],redoStack=[];
const undoBtn=document.getElementById("undo-drawing"),redoBtn=document.getElementById("redo-drawing");
const deleteBtn=document.getElementById("delete-drawing");
function updateHistoryButtons(){
 undoBtn.disabled=undoStack.length<2;
 redoBtn.disabled=redoStack.length===0;
 const selected=dm.selection();
 deleteBtn.disabled=!Array.isArray(selected)||selected.length===0;
}
function commitDrawingHistory(){
 if(historyApplying)return;
 const snapshot=dm.exportJSON();
 if(snapshot!==undoStack[undoStack.length-1]){
  undoStack.push(snapshot);
  if(undoStack.length>100)undoStack.shift();
  redoStack.length=0;
 }
 updateHistoryButtons();
}
function scheduleDrawingHistory(){
 if(historyApplying)return;
 if(historyTimer)clearTimeout(historyTimer);
 historyTimer=setTimeout(()=>{historyTimer=null;commitDrawingHistory()},280);
}
dm.on("change",scheduleDrawingHistory);
dm.on("gestureEnd",()=>{if(historyTimer){clearTimeout(historyTimer);historyTimer=null}commitDrawingHistory()});
dm.on("selection",updateHistoryButtons);
dm.on("add",scheduleDrawingHistory);
dm.on("remove",scheduleDrawingHistory);
function restoreDrawingSnapshot(snapshot){
 historyApplying=true;
 try{
  dm.importJSON(snapshot);
  localStorage.setItem(key,dm.exportJSON());
  queueSupabaseDrawingSave();
 }finally{historyApplying=false;updateHistoryButtons()}
}
undoBtn.onclick=()=>{
 if(undoStack.length<2)return;
 const current=undoStack.pop();redoStack.push(current);
 restoreDrawingSnapshot(undoStack[undoStack.length-1]);
 status.textContent="Undo · "+dm.drawings().length+" drawing(s)";
};
redoBtn.onclick=()=>{
 if(!redoStack.length)return;
 const next=redoStack.pop();undoStack.push(next);
 restoreDrawingSnapshot(next);
 status.textContent="Redo · "+dm.drawings().length+" drawing(s)";
};
document.getElementById("select-drawing").onclick=()=>{
 dm.setTool(null);
 toolSelect.value="";
 status.textContent="Select mode · click a drawing to select, drag to move; Ctrl/Cmd-click for multi-select";
};
deleteBtn.onclick=()=>{
 const selected=dm.selection();
 const ids=Array.isArray(selected)?selected.map(x=>typeof x==="string"?x:x&&x.id).filter(Boolean):[];
 if(!ids.length){status.textContent="Select a drawing first";return}
 ids.forEach(id=>dm.remove(id));
 if(historyTimer){clearTimeout(historyTimer);historyTimer=null}
 commitDrawingHistory();
 status.textContent=ids.length+" selected drawing(s) deleted";
};
document.getElementById("clear-drawings").onclick=()=>{
 if(!dm.drawings().length){status.textContent="No drawings to clear";return}
 if(!window.confirm("Delete all manual drawings for this share and timeframe?"))return;
 dm.clear();
 if(historyTimer){clearTimeout(historyTimer);historyTimer=null}
 commitDrawingHistory();
 status.textContent="All manual drawings cleared";
};
updateHistoryButtons();

let lastPointerAt=0;
el.addEventListener("pointerdown",e=>{lastPointerAt=performance.now();status.textContent="Chart pointer received ("+e.pointerType+") · "+toolName()+" · "+dm.drawings().length+" drawing(s)";},true);
el.addEventListener("pointerup",()=>{if(lastPointerAt)status.textContent="Pointer released · "+toolName()+" · "+dm.drawings().length+" drawing(s)";},true);
toolSelect.onchange=e=>{try{dm.setTool(e.target.value||null);status.textContent=e.target.value?"Selected: "+toolName()+" · click/drag on chart":"Cursor / Pan";}catch(err){status.textContent="Drawing tool error: "+(err?.message||String(err));console.error("Drawing tool activation failed",err);}};
document.getElementById("magnet").onchange=e=>dm.setMagnet(e.target.value);
document.getElementById("export").onclick=()=>{const u=URL.createObjectURL(new Blob([dm.exportJSON()],{type:"application/json"}));const a=document.createElement("a");a.href=u;a.download=p.symbol+"_drawings.json";a.click();URL.revokeObjectURL(u)};
document.getElementById("import").onclick=()=>document.getElementById("file").click();
document.getElementById("file").onchange=e=>{const f=e.target.files[0];if(!f)return;const r=new FileReader();r.onload=()=>{try{dm.importJSON(String(r.result));localStorage.setItem(key,dm.exportJSON());status.textContent="JSON imported"}catch(x){status.textContent=x.message}};r.readAsText(f)};
const lines=[],marks=[],overlayLabels=[],structureLines=[];
const labelColor=(group,name)=>group==="BOS"?"#38BDF8":group==="CHoCH"?"#F59E0B":group==="zones"?(String(name||"").toUpperCase().includes("BEARISH OB")?"#F97316":String(name||"").toUpperCase().includes("BULLISH OB")?"#2563EB":String(name||"").toUpperCase().includes("SUPPLY")?"#C62828":"#2E8B57"):"#F59E0B";
for(const t of p.traces){if(t.type!=="scatter")continue;
 const group=indicatorGroup(t.name);
 if((t.mode||"").includes("lines")){
  // Plotly uses null separators between independent BOS/CHoCH segments.
  // Never pass those nulls to Lightweight Charts as epoch/zero points:
  // invalid or out-of-order times can abort the overlay renderer.
  let segment=[];
  const flushSegment=()=>{
   if(segment.length>1){
    const d=segment;
    const series=chart.addSeries(LineSeries,{color:(t.line&&t.line.color)||"#38BDF8",lineWidth:2,priceLineVisible:false,lastValueVisible:false});
    series.setData(d);lines.push(series);if(group)indicatorSeries[group].push(series);
    if(group==="BOS"||group==="CHoCH")structureLines.push({group,points:d});
   }
   segment=[];
  };
  for(let i=0;i<t.x.length;i++){
   const rawX=t.x[i],rawY=t.y[i];
   if(rawX==null||rawY==null||rawX===""||rawY===""){flushSegment();continue}
   const stamp=time(rawX),value=Number(rawY);
   if(!Number.isFinite(stamp)||!Number.isFinite(value)){flushSegment();continue}
   const point={time:stamp,value};
   if(segment.length&&stamp<=segment[segment.length-1].time)flushSegment();
   segment.push(point);
  }
  flushSegment();
 }
 if((t.mode||"").includes("markers"))t.x.forEach((x,i)=>{
  const txt=Array.isArray(t.text)?t.text[i]:t.text;
  const markerLabel=txt||(
   group==="BOS"?"BOS":
   group==="CHoCH"?"CHoCH":
   group==="swings"?(String(t.name||"").toUpperCase().includes("HIGH")?"Swing High":"Swing Low"):
   group==="zones"?(String(t.name||"").toUpperCase().includes("SUPPLY")?"SUPPLY":"DEMAND"):
   null
  );
  if(group&&markerLabel&&Number.isFinite(Number(t.y[i])))overlayLabels.push({time:time(x),price:Number(t.y[i]),text:String(markerLabel),group,color:labelColor(group,markerLabel)});
  else if(!group)marks.push({time:time(x),position:"aboveBar",color:(t.marker&&t.marker.color)||"#29B6F6",shape:"circle",text:""});
 });
}
for(const shape of p.shapes){if(shape.type==="rect"&&shape.x0&&shape.x1&&shape.y0!=null&&shape.y1!=null){try{dm.add({kind:"rectangle",points:[{time:time(shape.x0),price:+shape.y0},{time:time(shape.x1),price:+shape.y1}]})}catch(e){}}}
for(const a of p.annotations){if(a.x&&a.y!=null&&a.text){const group=indicatorGroup(a.name||a.text);overlayLabels.push({time:time(a.x),price:Number(a.y),text:String(a.text),group,color:labelColor(group,a.text)})}}
const markerApi=marks.length?createSeriesMarkers(candle,marks.map(({__group,...m})=>m)):null;
// Labels are painted separately at their real time/price coordinates, so zooming
// cannot detach them from their BOS/CHoCH level or zone.
const labelCanvas=document.createElement("canvas");
labelCanvas.id="chart-label-overlay";
document.getElementById("chart-wrap").appendChild(labelCanvas);
const labelCtx=labelCanvas.getContext("2d");
let labelFrame=0;
function drawOverlayLabels(){
 if(labelFrame)cancelAnimationFrame(labelFrame);
 labelFrame=requestAnimationFrame(()=>{
  labelFrame=0;
  const rect=labelCanvas.getBoundingClientRect(),dpr=window.devicePixelRatio||1;
  const width=Math.max(1,Math.round(rect.width*dpr)),height=Math.max(1,Math.round(rect.height*dpr));
  if(labelCanvas.width!==width||labelCanvas.height!==height){labelCanvas.width=width;labelCanvas.height=height}
  labelCtx.setTransform(dpr,0,0,dpr,0,0);labelCtx.clearRect(0,0,rect.width,rect.height);
  const zoneToggle=document.querySelector('[data-indicator="zones"]');
  if(!zoneToggle||zoneToggle.checked){
   for(const ob of (p.order_blocks||[])){
    const x0=chart.timeScale().timeToCoordinate(time(ob.x0)),x1=chart.timeScale().timeToCoordinate(time(ob.x1));
    const y0=candle.priceToCoordinate(Number(ob.y0)),y1=candle.priceToCoordinate(Number(ob.y1));
    if([x0,x1,y0,y1].every(Number.isFinite)){
     const left=Math.max(0,Math.min(x0,x1)),right=Math.min(rect.width,Math.max(x0,x1));
     const top=Math.max(0,Math.min(y0,y1)),bottom=Math.min(rect.height,Math.max(y0,y1));
     if(right>left&&bottom>top){
      const bullish=ob.direction==="bullish";
      labelCtx.fillStyle=bullish?"rgba(37,99,235,0.14)":"rgba(249,115,22,0.14)";
      labelCtx.strokeStyle=bullish?"rgba(37,99,235,0.95)":"rgba(249,115,22,0.95)";
      labelCtx.lineWidth=1.5;
      labelCtx.fillRect(left,top,right-left,bottom-top);
      labelCtx.strokeRect(left,top,right-left,bottom-top);
     }
    }
   }
   for(const z of (p.zones||[])){
    const x0=chart.timeScale().timeToCoordinate(time(z.x0)),x1=chart.timeScale().timeToCoordinate(time(z.x1));
    const y0=candle.priceToCoordinate(Number(z.y0)),y1=candle.priceToCoordinate(Number(z.y1));
    if([x0,x1,y0,y1].every(Number.isFinite)){
     const left=Math.max(0,Math.min(x0,x1)),right=Math.min(rect.width,Math.max(x0,x1));
     const top=Math.max(0,Math.min(y0,y1)),bottom=Math.min(rect.height,Math.max(y0,y1));
     if(right>left&&bottom>top){
      const supply=z.direction==="supply";
      labelCtx.fillStyle=supply?"rgba(255,160,160,0.16)":"rgba(144,238,144,0.16)";
      labelCtx.strokeStyle=supply?"rgba(198,40,40,0.90)":"rgba(46,139,87,0.90)";
      labelCtx.lineWidth=1;
      labelCtx.fillRect(left,top,right-left,bottom-top);
      labelCtx.strokeRect(left,top,right-left,bottom-top);
     }
    }
   }
  }
  labelCtx.font="bold 13px Arial";labelCtx.textBaseline="middle";
  for(const item of overlayLabels){
   if(item.group){const toggle=document.querySelector(`[data-indicator="${item.group}"]`);if(toggle&&!toggle.checked)continue}
   const x=chart.timeScale().timeToCoordinate(item.time),y=candle.priceToCoordinate(item.price);
   if(x==null||y==null||!Number.isFinite(x)||!Number.isFinite(y)||x<0||x>rect.width||y<0||y>rect.height)continue;
   const txt=item.text.slice(0,30);
   const isStructureLabel=item.group==="BOS"||item.group==="CHoCH";
   let labelX=Math.min(Math.max(2,x+5),Math.max(2,rect.width-labelCtx.measureText(txt).width-2));
   let labelY=Math.min(Math.max(12,y-8),Math.max(12,rect.height-4));
   if(isStructureLabel){
    // Find this label's nearest matching BOS/CHoCH line, then place the text
    // above that line's horizontal midpoint, with a small gap so it never
    // sits on or inside the marking itself.
    let best=null,bestDistance=Infinity;
    for(const entry of structureLines){
     if(entry.group!==item.group)continue;
     const first=entry.points[0],last=entry.points[entry.points.length-1];
     const ax=chart.timeScale().timeToCoordinate(first.time),ay=candle.priceToCoordinate(first.value);
     const bx=chart.timeScale().timeToCoordinate(last.time),by=candle.priceToCoordinate(last.value);
     if(![ax,ay,bx,by].every(Number.isFinite))continue;
     const dx=bx-ax,dy=by-ay,len2=dx*dx+dy*dy;
     const t=len2?Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/len2)):0;
     const dist=Math.hypot(x-(ax+t*dx),y-(ay+t*dy));
     if(dist<bestDistance){bestDistance=dist;best={ax,ay,bx,by}}
    }
    if(best){
     labelX=(best.ax+best.bx)/2+4;
     labelY=(best.ay+best.by)/2-15;
    }else{
     labelX=x+4;
     labelY=y-15;
    }
    labelX=Math.min(Math.max(2,labelX),Math.max(2,rect.width-labelCtx.measureText(txt).width-2));
    labelY=Math.min(Math.max(12,labelY),Math.max(12,rect.height-4));
   }
   // BOS/CHoCH text sits just above the midpoint of its own marking.
   labelCtx.save();
   labelCtx.font="bold 13px Arial";
   labelCtx.textBaseline="middle";
   labelCtx.textAlign=isStructureLabel?"center":"left";
   labelCtx.shadowColor="rgba(255,255,255,.9)";
   labelCtx.shadowBlur=2;
   labelCtx.fillStyle=item.color||"#F59E0B";
   labelCtx.fillText(txt,labelX,labelY);
   labelCtx.restore();
  }
 });
}
chart.timeScale().subscribeVisibleLogicalRangeChange(drawOverlayLabels);
chart.timeScale().subscribeVisibleTimeRangeChange(drawOverlayLabels);
if(chart.subscribeSizeChange)chart.subscribeSizeChange(drawOverlayLabels);
["wheel","pointerdown","pointermove","pointerup","pointercancel"].forEach(ev=>el.addEventListener(ev,drawOverlayLabels,{passive:true}));
new ResizeObserver(drawOverlayLabels).observe(document.getElementById("chart-wrap"));
drawOverlayLabels();
document.getElementById("perf-init").textContent=perfText((performance.now()-chartInitStarted)/1000);
const active=new Map();
async function indicator(id,button){try{if(active.has(id)){active.get(id).clear();active.delete(id);button.classList.remove("active");return}
 status.textContent="Loading "+id;
 const [{indicatorRegistry},{IndicatorRenderer}]=await Promise.all([import("lightweight-charts-indicators"),import("lightweight-charts-indicators/render")]);
 const entry=indicatorRegistry.find(x=>x.id===id);if(!entry)throw Error("Indicator unavailable");
 const inputs=id==="sma"||id==="ema"?{len:20,src:"close"}:id==="macd"?{fastLength:12,slowLength:26,signalLength:9}:id==="rsi"?{length:14,src:"close"}:{...(entry.defaultInputs||{})};
 const result=entry.calculate(bars,inputs,{timeframe:"1D",timezone:"Asia/Dhaka",symbolType:"stock",currency:"BDT",mintick:.01,lastBarConfirmed:true});
 const renderer=new IndicatorRenderer(chart,{paneIndex:entry.metadata&&entry.metadata.overlay?0:1,mainSeries:candle});renderer.render(entry,result,bars,{inputs,reuseSeries:true});active.set(id,renderer);button.classList.add("active");status.textContent=id+" enabled";
 }catch(e){status.textContent="Indicator error: "+e.message}}
document.querySelectorAll("[data-i]").forEach(b=>b.onclick=()=>indicator(b.dataset.i,b));
let registryCache=null;
async function loadIndicatorCatalog(){
 if(registryCache)return registryCache;
 status.textContent="Loading indicator catalogue…";
 const lib=await import("lightweight-charts-indicators");
 registryCache=lib.indicatorRegistry||[];
 fillIndicatorOptions(document.getElementById("ind-search").value);
 status.textContent=registryCache.length+" indicators available for research.";
 return registryCache;
}
function fillIndicatorOptions(query){
 const select=document.getElementById("ind-list"), q=(query||"").trim().toLowerCase();
 if(!registryCache)return;
 const matches=registryCache.filter(x=>((x.name||"")+" "+(x.category||"")+" "+(x.id||"")).toLowerCase().includes(q)).slice(0,250);
 select.innerHTML="";
 matches.forEach(x=>{const o=document.createElement("option");o.value=x.id;o.textContent=(x.name||x.id)+" · "+(x.category||"");select.appendChild(o)});
 if(!matches.length){const o=document.createElement("option");o.value="";o.textContent="No matching indicator";select.appendChild(o)}
}
document.getElementById("ind-search").addEventListener("focus",()=>loadIndicatorCatalog().catch(e=>status.textContent="Catalogue load failed: "+e.message));
document.getElementById("ind-search").addEventListener("input",e=>fillIndicatorOptions(e.target.value));
document.getElementById("ind-load").onclick=async()=>{try{await loadIndicatorCatalog();const id=document.getElementById("ind-list").value;if(id)await indicator(id,document.getElementById("ind-load"))}catch(e){status.textContent=e.message}};

new ResizeObserver(es=>es.forEach(e=>chart.applyOptions({width:Math.floor(e.contentRect.width)}))).observe(el);
function setTimeframe(tf){
 document.querySelectorAll(".tf").forEach(b=>b.classList.toggle("active",b.dataset.tf===tf));
 const label={D:"Daily",W:"Weekly",M:"Monthly","6M":"Half-Yearly"}[tf]||"Daily";
 document.querySelector("#indicators-panel header span").textContent=label+" Indicators — ON / OFF";
 document.getElementById("indicators-toggle").textContent="☷ "+label+" Indicators";
 status.textContent=p.symbol+" · "+tf+" · "+bars.length+" server-calculated candles";
}
document.querySelectorAll(".tf").forEach(b=>b.onclick=()=>sendTimeframeSelection(b.dataset.tf));
const allZoneStatuses=["Fresh","Tested Once","Repeatedly Tested","Pending Test"];
const initialDemandStatuses=Array.isArray(p.demand_zone_statuses)?p.demand_zone_statuses:allZoneStatuses;
const initialSupplyStatuses=Array.isArray(p.supply_zone_statuses)?p.supply_zone_statuses:allZoneStatuses;
document.querySelectorAll("[data-zone-type][data-zone-status]").forEach(input=>{
 const initial=input.dataset.zoneType==="Supply"?initialSupplyStatuses:initialDemandStatuses;
 input.checked=initial.includes(input.dataset.zoneStatus);
 input.addEventListener("change",()=>{
  const demand_statuses=Array.from(document.querySelectorAll('[data-zone-type="Demand"][data-zone-status]:checked')).map(x=>x.dataset.zoneStatus);
  const supply_statuses=Array.from(document.querySelectorAll('[data-zone-type="Supply"][data-zone-status]:checked')).map(x=>x.dataset.zoneStatus);
  window.parent.postMessage({isStreamlitMessage:true,type:"streamlit:setComponentValue",value:{type:"zone_status_filter",demand_statuses,supply_statuses}}, "*");
 });
});
document.querySelectorAll("[data-indicator]").forEach(input=>input.addEventListener("change",()=>{
 const key=input.dataset.indicator, visible=input.checked;
 if(key==="volume"){vol.applyOptions({visible});chart.priceScale("volume").applyOptions({visible});return}
 (indicatorSeries[key]||[]).forEach(series=>series.applyOptions({visible}));
 if(markerApi)markerApi.setMarkers(marks.filter(m=>!m.__group||m.__group===key).map(({__group,...m})=>m));
 drawOverlayLabels();
}));

const allSharesBtn=document.getElementById("all-shares");
const sharesPanel=document.getElementById("shares-panel");
const shareList=document.getElementById("share-list");
const shareSearch=document.getElementById("share-search");
document.getElementById("share-count").textContent=shareRows.length.toLocaleString();
function renderShareRows(query=""){
 const q=query.trim().toUpperCase();
 const matches=shareRows.filter(s=>String(s.code||"").toUpperCase().includes(q));
 shareList.innerHTML="";
 matches.forEach(s=>{
  const row=document.createElement("button");
  row.type="button";row.className="share-row";
  const code=document.createElement("span");code.textContent=String(s.code||"");
  const last=document.createElement("span");last.textContent=s.last!==null&&s.last!==undefined&&Number.isFinite(Number(s.last))?Number(s.last).toFixed(2):"—";
  const change=document.createElement("span");
  const ch=Number(s.change);change.textContent=s.change!==null&&s.change!==undefined&&Number.isFinite(ch)?((ch>0?"+":"")+ch.toFixed(2)+"%"):"—";
  change.className=Number.isFinite(ch)?(ch>=0?"share-positive":"share-negative"):"";
  row.append(code,last,change);
  row.onclick=()=>{
   status.textContent="Loading "+s.code+"…";
   sharesPanel.classList.remove("open");
   allSharesBtn.textContent="☷ All Shares";
   requestAnimationFrame(()=>chart.applyOptions({width:Math.floor(el.clientWidth)}));
   sendShareSelection(s.code);
  };
  shareList.appendChild(row);
 });
 if(!matches.length){const empty=document.createElement("div");empty.style.padding="12px";empty.style.color="#9ca3af";empty.textContent="No matching shares";shareList.appendChild(empty)}
}
renderShareRows();
shareSearch.addEventListener("input",()=>renderShareRows(shareSearch.value));
allSharesBtn.onclick=()=>{
 const open=!sharesPanel.classList.contains("open");
 sharesPanel.classList.toggle("open",open);
 allSharesBtn.textContent=open?"☷ Hide Shares":"☷ All Shares";
 requestAnimationFrame(()=>chart.applyOptions({width:Math.floor(el.clientWidth)}));
};
const fullBtn=document.getElementById("fullscreen"), root=document.getElementById("lwc");
fullBtn.onclick=async()=>{try{if(!document.fullscreenElement){await root.requestFullscreen();fullBtn.textContent="↙ Exit Full Screen"}else{await document.exitFullscreen();fullBtn.textContent="⛶ Full Screen"}}catch(e){status.textContent="Full Screen unavailable: "+e.message}};
document.addEventListener("fullscreenchange",()=>{const on=!!document.fullscreenElement;fullBtn.textContent=on?"↙ Exit Full Screen":"⛶ Full Screen";root.style.height=on?"100vh":"";document.getElementById("workspace").style.height=on?"calc(100vh - 64px)":"560px";el.style.height="100%";chart.applyOptions({width:Math.floor(el.clientWidth),height:on?Math.max(420,window.innerHeight-64):560});});
const initialTf=({Daily:"D",Weekly:"W",Monthly:"M","Half-Yearly":"6M"})[p.timeframe]||"D";setTimeframe(initialTf);chart.timeScale().fitContent();
</script>
"""

def _as_values(value):
    """Decode Plotly arrays, including its base64 typed-array JSON form."""
    if value is None:
        return []
    if hasattr(value, "tolist"):
        return value.tolist()
    if isinstance(value, dict):
        # Plotly 6 can serialize NumPy arrays as:
        # {"dtype": "f8", "bdata": "<base64>", "shape": "N"}
        if "bdata" in value and "dtype" in value:
            raw = base64.b64decode(value["bdata"])
            array = np.frombuffer(raw, dtype=np.dtype(value["dtype"]))
            shape = value.get("shape")
            if shape:
                if isinstance(shape, str):
                    dims = tuple(int(part.strip()) for part in shape.split(",") if part.strip())
                else:
                    dims = tuple(int(part) for part in shape)
                if dims:
                    array = array.reshape(dims)
            return array.tolist()
        # Also accept Plotly's explicit array wrapper when values are present.
        if "values" in value:
            return _as_values(value["values"])
        raise TypeError(
            "Unsupported Plotly array encoding; keys=" + ",".join(sorted(map(str, value.keys())))
        )
    return list(value)


def render_lightweight_chart(fig, symbol, timeframe, height=690, share_rows=None, performance=None, saved_drawings_json=None, live_candle=None, demand_zone_statuses=None, supply_zone_statuses=None):
    if fig is None:
        return

    spec = fig.to_plotly_json()
    traces = spec.get("data", [])
    candle = next((t for t in traces if t.get("type") == "candlestick"), None)
    if candle is None:
        return

    # Plotly may retain pandas Series in to_plotly_json(). Convert every
    # sequence first: Series[i] can be label-based and raise KeyError: 0.
    candle_x = _as_values(candle.get("x"))
    opens = _as_values(candle.get("open"))
    highs = _as_values(candle.get("high"))
    lows = _as_values(candle.get("low"))
    closes = _as_values(candle.get("close"))

    volume_trace = next(
        (t for t in traces if t.get("type") == "bar" and t.get("name") == "Volume"),
        None,
    )
    volumes = {}
    if volume_trace is not None:
        volume_x = _as_values(volume_trace.get("x"))
        volume_y = _as_values(volume_trace.get("y"))
        for stamp, amount in zip(volume_x, volume_y):
            volumes[str(stamp)] = amount

    bars = []
    for i, stamp in enumerate(candle_x):
        try:
            op, hi, lo, cl = (
                float(opens[i]), float(highs[i]), float(lows[i]), float(closes[i])
            )
            if not all(__import__("math").isfinite(v) for v in (op, hi, lo, cl)):
                continue
            raw_volume = volumes.get(str(stamp), 0)
            try:
                vol = float(raw_volume or 0)
            except (TypeError, ValueError):
                vol = 0.0
            bars.append({
                "time": pd.to_datetime(stamp, errors="raise").strftime("%Y-%m-%d"),
                "open": op,
                "high": hi,
                "low": lo,
                "close": cl,
                "volume": vol,
            })
        except (TypeError, ValueError, IndexError):
            continue

    if not bars:
        raise ValueError(
            "No valid OHLC bars extracted "
            f"(x={len(candle_x)}, open={len(opens)}, high={len(highs)}, "
            f"low={len(lows)}, close={len(closes)})"
        )

    chart_shapes = spec.get("layout", {}).get("shapes", [])
    chart_annotations = spec.get("layout", {}).get("annotations", [])
    overlay_traces = [t for t in traces if t.get("type") == "scatter"]
    # Match zone rectangles to their DEMAND/SUPPLY annotations as a fallback:
    # some Plotly serialization paths omit a shape's custom name/fill metadata.
    passthrough_shapes = []
    zone_rectangles = []
    order_block_rectangles = []
    for shape in chart_shapes:
        group_name = str(shape.get("name") or "")
        fill = str(shape.get("fillcolor") or "").lower().replace(" ", "")
        line = shape.get("line") or {}
        line_color = str(line.get("color") or "").lower().replace(" ", "")
        x0, x1 = shape.get("x0"), shape.get("x1")
        y0, y1 = shape.get("y0"), shape.get("y1")
        zone_label = ""
        if shape.get("type") == "rect" and None not in (x0, x1, y0, y1):
            mid_y = (float(y0) + float(y1)) / 2
            for annotation in chart_annotations:
                label = str(annotation.get("text") or "").strip().upper()
                if label not in ("DEMAND", "SUPPLY"):
                    continue
                try:
                    ax = pd.to_datetime(annotation.get("x"))
                    sx0, sx1 = sorted((pd.to_datetime(x0), pd.to_datetime(x1)))
                    annotation_in_time = sx0 <= ax <= sx1
                except (TypeError, ValueError):
                    annotation_in_time = str(annotation.get("x")) == str(x0)
                try:
                    ay = float(annotation.get("y"))
                    low_y, high_y = sorted((float(y0), float(y1)))
                    annotation_in_zone = low_y <= ay <= high_y
                    near_mid = abs(ay - mid_y) <= max(
                        abs(high_y - low_y) * 0.35, 0.000001
                    )
                except (TypeError, ValueError):
                    annotation_in_zone = False
                    near_mid = False
                if (annotation_in_time and (annotation_in_zone or near_mid)) or (
                    str(annotation.get("x")) == str(x0) and near_mid
                ):
                    zone_label = label
                    break
        color_hint = fill + " " + line_color
        is_purple_zone = shape.get("type") == "rect" and any(
            token in color_hint for token in (
                "128,0,128", "128, 0, 128", "#800080", "purple",
                "rgb(128,0,128)", "rgba(128,0,128"
            )
        )
        # Keep Core SMC Order Blocks separate from Demand/Supply overlays.
        # OB rectangles are rendered with their own bullish/bearish colors.
        is_order_block = group_name.strip().upper() == "ORDER BLOCKS"
        is_zone = group_name == "Demand / Supply Zones" or bool(zone_label)
        is_fvg = group_name == "Fair Value Gaps (FVG)"
        if is_order_block:
            if None not in (x0, x1, y0, y1):
                is_bearish = any(token in color_hint for token in (
                    "#f97316", "249,115,22", "rgb(249,115,22)"
                ))
                order_block_rectangles.append({
                    "x0": x0, "x1": x1, "y0": y0, "y1": y1,
                    "direction": "bearish" if is_bearish else "bullish",
                })
        elif is_zone:
            if None not in (x0, x1, y0, y1):
                is_supply = zone_label == "SUPPLY" or any(token in color_hint for token in (
                    "139,0,0", "#8b0000", "rgba(139,0,0"
                ))
                zone_rectangles.append({
                    "x0": x0, "x1": x1, "y0": y0, "y1": y1,
                    "direction": "supply" if is_supply else "demand",
                })
        elif is_fvg:
            x0, x1 = shape.get("x0"), shape.get("x1")
            y0, y1 = shape.get("y0"), shape.get("y1")
            if None not in (x0, x1, y0, y1):
                line = shape.get("line", {})
                overlay_traces.append({
                    "type": "scatter", "mode": "lines", "name": group_name,
                    "x": [x0, x1, x1, x0, x0],
                    "y": [y0, y0, y1, y1, y0],
                    "line": {"color": line.get("color", "#38BDF8"), "width": line.get("width", 1)},
                })
        else:
            passthrough_shapes.append(shape)

    live_candle_payload = None
    if live_candle is not None and not live_candle.empty:
        try:
            _live_row = live_candle.iloc[-1]
            _live_date = pd.to_datetime(_live_row.get("Date"), utc=True, errors="coerce")
            if pd.notna(_live_date):
                live_candle_payload = {
                    "date": _live_date.strftime("%Y-%m-%d"),
                    "open": float(_live_row["Open"]),
                    "high": float(_live_row["High"]),
                    "low": float(_live_row["Low"]),
                    "close": float(_live_row["Close"]),
                    "volume": float(_live_row["Volume"]),
                }
        except (KeyError, TypeError, ValueError):
            live_candle_payload = None

    payload = {
        "symbol": str(symbol),
        "timeframe": str(timeframe),
        "live_candle": live_candle_payload,
        "bars": bars,
        "traces": overlay_traces,
        "shapes": passthrough_shapes,
        "zones": zone_rectangles,
        "order_blocks": order_block_rectangles,
        "annotations": chart_annotations,
        "shares": share_rows or [],
        "performance": performance or {},
        "saved_drawings_json": saved_drawings_json,
        "demand_zone_statuses": list(demand_zone_statuses or ["Fresh", "Tested Once", "Repeatedly Tested", "Pending Test"]),
        "supply_zone_statuses": list(supply_zone_statuses or ["Fresh", "Tested Once", "Repeatedly Tested", "Pending Test"]),
    }
    html = _HTML.replace(
        "__PAYLOAD__",
        json.dumps(payload, cls=PlotlyJSONEncoder, separators=(",", ":")),
    )
    return _chart_component(
        html=html,
        height=height,
        key=f"advanced-smc-chart-{str(symbol).upper()}",
        default=None,
    )
