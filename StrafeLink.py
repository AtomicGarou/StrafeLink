#!/usr/bin/env python3
"""StrafeLink 1.8 -- phone touch controls for Minecraft Java on Windows and Linux/X11.

Windows: py -3 StrafeLink.py       Linux: python3 StrafeLink.py
On the same trusted Wi-Fi or a USB tether, open the printed http:// address in Chrome on your phone. Enter the code once,
rotate the phone, and focus Minecraft on your laptop. Keep this terminal open.
Ctrl+C stops the bridge. Restart it to pair another tab or phone.

No internet service, account, desktop capture, Minecraft mod or pip install.
Uses Windows SendInput or Linux X11/XTest. Local HTTP is unencrypted.
Use only on trusted networks. Never forward this port to the internet.
"""
import argparse
import asyncio
import base64
import binascii
import ctypes as C
import hashlib
import ipaddress
import json
import os
import re
import secrets
import signal
import shutil
import subprocess
import socket
import struct
import sys
import time
from pathlib import Path

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,minimum-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="theme-color" content="#091018">
<link rel="icon" href="data:,">
<title>StrafeLink</title>
<style>
:root{color-scheme:dark;--ink:#e7f2fd;--muted:#9bafc2;--a:#5af2ca;--line:#293d4c;--bar:clamp(39px,12.5dvh,55px);font:14px/1.25 system-ui,sans-serif;background:#080d14;color:var(--ink)}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
body{margin:0;height:100vh;height:100dvh;width:100%;overflow:hidden;overscroll-behavior:none;background:radial-gradient(ellipse at 10% 110%,#13363d80,transparent 50%),radial-gradient(ellipse at 95% 85%,#27244573,transparent 54%),#0a1019}
button,input,select{font:inherit;color:inherit;min-width:0}
button,select{cursor:pointer}
button{touch-action:manipulation;border:1px solid var(--line);border-radius:11px;display:inline-flex;align-items:center;justify-content:center;gap:7px;background:#15222f;padding:0 12px;font-weight:650;height:40px}
button:active{filter:brightness(1.42)}
input,select{background:#09131e;padding:8px 10px;border:1px solid #354858;border-radius:9px;width:100%;height:39px}
input{user-select:text;-webkit-user-select:text}
input[type=range]{padding:0;accent-color:var(--a);height:29px}
input[type=checkbox]{width:20px;height:20px;accent-color:var(--a);margin:0}
svg{width:20px;height:20px;flex:none;display:block;pointer-events:none}
[hidden]{display:none!important}
#pad{height:100%;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left);display:flex;flex-direction:column;touch-action:none}
header{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #263544;background:#0c131ddb;height:var(--bar);padding:0 clamp(7px,1.8vw,25px);gap:6px}
.row,.brand,.tools{display:flex;align-items:center;gap:9px}
.brand{font-size:16px;font-weight:820;letter-spacing:-.6px;gap:7px}
.brand svg{width:26px;height:26px;color:var(--a)}
.brand em{color:var(--a);font-style:normal}
.tools{gap:5px;flex:none}
header button{height:calc(var(--bar) - 8px);min-width:35px;background:transparent;font-size:12px;padding:0 9px;border-radius:9px}
.icon{padding:0 7px;border-color:transparent}
#surfaceWrap{flex:1;display:grid;position:relative;overflow:hidden;background-image:radial-gradient(#a4c1e619 .9px,transparent 1.1px);background-size:18px 18px}
#surface{position:absolute;inset:0;touch-action:none;overflow:hidden}
#guide{position:absolute;left:47%;top:49%;transform:translate(-50%,-50%);display:grid;justify-items:center;color:#7991ae;gap:5px;pointer-events:none;letter-spacing:.13em;font-size:clamp(9px,3.3dvh,13px);font-weight:650}
#guide svg{height:clamp(21px,8vh,35px);width:auto;color:#8aabc5}
#guide small{font-size:.95em;text-transform:none;font-weight:500;letter-spacing:0}
#guide:before,#guide:after{position:absolute;content:"";width:4.5vw;top:23%;height:1px;background:linear-gradient(90deg,transparent,#506981)}
#guide:before{right:103%}#guide:after{left:103%;transform:rotate(180deg)}
.key{--t:#9fb8d4;--w:54px;--h:54px;position:absolute;width:var(--w);height:var(--h);padding:0;display:flex;flex-direction:column;gap:2px;justify-content:center;align-items:center;text-align:center;color:var(--t);background:linear-gradient(165deg,color-mix(in srgb,var(--t) 17%,#0b1520),color-mix(in srgb,var(--t) 5%,#0b1320));border:1px solid color-mix(in srgb,var(--t) 45%,#192937);border-radius:25%;box-shadow:inset 0 1px #ffffff15,0 3px 0 #04070a66,0 6px 16px #05091130;touch-action:none;cursor:pointer;font-weight:680;line-height:1.1}
.key:not(.hot) *{pointer-events:none}
.key b{font-size:calc(var(--h)*.31);letter-spacing:.02em}
.key small{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:94%;color:#e4edf5;font-size:clamp(8px,calc(var(--h)*.191),18px)}
.key svg{height:40%;width:50%}
.key.round{border-radius:50%;box-shadow:inset 0 0 0 3px #0a121875,inset 0 0 0 4px color-mix(in srgb,var(--t) 12%,transparent),0 3px 8px #0a0f18}
.key.swipeable:after{content:"";position:absolute;bottom:4%;width:25%;height:2px;border-radius:2px;background:currentColor;opacity:.85;pointer-events:none}
.editing .key.swipeable{outline-color:var(--a)}
.card .fields .swipe-help{grid-column:1/-1;color:#a2ead9;font-size:12px;line-height:1.35;margin:0}
.key.round small{font-size:clamp(8px,calc(var(--h)*.16),15px)}
.key.held,.hot i.held{background:var(--t);color:#08131e;box-shadow:0 0 20px color-mix(in srgb,var(--t) 30%,transparent);border-color:#fafafa88}
.held small{color:#0c1b24}
.key.stick{background:radial-gradient(circle,#18363c55 0 44%,#060e1680 45% 58%,#2753594d 59% 60%,#11262e80 61%);border-radius:50%;border:1px solid color-mix(in srgb,var(--t) 38%,transparent);box-shadow:0 0 0 5px #11253066,0 0 32px #40677721}
.stick:before,.stick:after{content:"";position:absolute;inset:5%;border-radius:50%;background:repeating-conic-gradient(from -1deg,color-mix(in srgb,var(--t) 45%,transparent) 0 1deg,transparent 1.5deg 7.5deg);mask:radial-gradient(circle,transparent 65%,#000 66%)}
.stick:after{inset:24%;background:none;border:1px dashed #a3f5e947;mask:none}
.stick svg{position:absolute;inset:8%;height:84%;width:84%;color:var(--t)}
.knob{position:absolute;inset:29%;border-radius:50%;box-shadow:0 3px 12px #040d15,0 0 16px #56ffee22,inset 0 2px #e5fff926;border:1px solid var(--t);background:radial-gradient(circle at 44% 20%,color-mix(in srgb,var(--t) 40%,#10212d),#16303d);display:grid;place-items:center}
.knob:after{content:"";width:20%;height:20%;border-radius:50%;background:var(--t);box-shadow:0 0 12px var(--t)}
.hot{display:grid;grid-template-columns:repeat(9,minmax(0,1fr));gap:2px;padding:3px;border-radius:calc(var(--h)*.25);background:#090e16cf;border-color:#495e70}
.hot i{overflow:hidden;border:1px solid #9ec4f11c;background:#162433;border-radius:calc(var(--h)*.16);font-size:calc(var(--h)*.33);height:100%;display:grid;place-items:center;font-style:normal;font-weight:650;color:var(--t)}
.hot i.chosen{border-color:var(--t);box-shadow:inset 0 -3px var(--t)}
.editing #surfaceWrap{background-image:linear-gradient(#6389b122 1px,transparent 1px),linear-gradient(90deg,#6389b122 1px,transparent 1px);background-size:18px 18px}
.editing .key{outline:1px dashed #bccbddaa;outline-offset:2px;opacity:1!important;cursor:move}
.editing .key.hot i{pointer-events:none}
.editing .key:active{z-index:3}
#editHint{font-size:13px;color:var(--muted)}
.primary{background:var(--a);border-color:transparent;color:#06241e}
.negative{color:#ff9789}
.layer{position:fixed;z-index:6;inset:0;background:#060c14bd;backdrop-filter:blur(8px);display:grid;place-items:center;padding:9px;overscroll-behavior:contain}
.card{background:linear-gradient(145deg,#162434,#0b141f 80%);border:1px solid #344b5d;box-shadow:0 24px 80px #0008;border-radius:19px;width:min(500px,100%);max-height:calc(100dvh - 18px);overflow:auto;padding:20px;scrollbar-width:thin}
.card p{font-size:14px;line-height:1.5;color:var(--muted);margin:8px 0 14px}
.card .row{justify-content:space-between}
.card h2{font-size:19px;font-weight:750;margin:0;letter-spacing:-.5px}
.card h3{font-size:13px;margin:15px 0 8px}
.card .fields{display:grid;grid-template-columns:1fr 1fr;gap:10px 14px;margin:14px 0 18px}
.card label{font-size:12px;font-weight:600;color:#bccfdd;display:grid;gap:4px}
.card label input,.card label select{font-size:15px;color:var(--ink)}
.card label.check{display:flex;align-items:center;gap:8px;min-height:34px}
.card .span{grid-column:1/-1}
.actions{display:flex;gap:7px;flex-wrap:wrap}
.actions button{flex:1}
.transfer{margin-top:8px}
output{color:var(--a);font-variant-numeric:tabular-nums}
#pair{background:radial-gradient(ellipse at 0% 40%,#0e3a40a3,transparent 65%),radial-gradient(ellipse at 100% 90%,#392f6396,transparent 60%),#080e17;z-index:9}
#pair .card{width:min(390px,100%);padding:27px}
#pair .brand{font-size:21px;margin-bottom:26px}
#pair h2{font-size:27px}
#pair .brand svg{height:32px;width:32px}
#pair input{font-size:27px;font-weight:600;text-align:center;letter-spacing:.36em;padding-left:.65em;font-variant-numeric:tabular-nums;height:55px}
#pair button{width:100%;height:48px;font-size:15px;margin-top:10px}
#pair p.note{font-size:12px;margin:14px 0 0;text-align:center}
#message{color:#ffb294;font-size:13px;text-align:center;margin-top:8px}
#message:empty{display:none}
#rotate{display:none;z-index:4;text-align:center}
#rotate svg{height:50px;width:50px;color:var(--a);margin:5px auto 17px}
#snack{position:fixed;left:50%;transform:translateX(-50%);max-width:85%;text-align:center;bottom:9px;z-index:11;background:#142534;border:1px solid #456478;border-radius:12px;padding:10px 16px;box-shadow:0 2px 14px #030710aa;pointer-events:none;font-weight:600;font-size:13px}
@media(max-width:720px){.brand{font-size:14px}.tools{gap:2px}header button{padding:0 7px}#editHint{font-size:11px}#status{font-size:11px}}
@media(max-width:610px){header .brand span,#editHint{display:none}header{padding:0 4px}.tools{gap:1px}header button{padding:0 5px}.icon{min-width:31px}}
@media(orientation:portrait){#rotate{display:grid}#pad{visibility:hidden}}
@media(max-height:395px){.card{padding:13px 16px}#pair .card{width:min(450px,100%);padding:16px 22px}#pair .brand{margin-bottom:7px;font-size:17px}#pair h2{font-size:21px}#pair .brand svg{height:25px;width:25px}#pair p{margin:6px 0 10px;font-size:13px}#pair input,#pair button{height:40px}#pair p.note{margin-top:8px}.card .fields{margin:9px 0;gap:7px 12px}.card label input,.card label select,.card button{height:34px}.card label input[type=checkbox]{height:20px}}
#pair.app .card{width:min(530px,97%);padding:clamp(12px,5vh,28px);max-height:calc(100dvh - 16px)}
#pair.app .brand{margin-bottom:10px}
#pair.app h2{font-size:clamp(19px,6vh,26px)}
#pair.app .entry{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:12px}
#pair.app label{font-size:12px;color:var(--muted);font-weight:650}
#pair.app input{font-size:clamp(16px,3vw,21px);height:44px}
#pair.app #computer{font-size:16px;padding:0 8px;letter-spacing:0}
#pair.app .tools{gap:8px}
#pair.app .tools button{font-size:14px;height:42px;margin-top:12px}
#pair.app .tools button:first-child{flex:1.3}
#pair.app .tools button:last-child{flex:1}
#pair.app p{font-size:13px;margin:6px 0 11px}
#pair.app p.note{font-size:12px;margin:12px 0 0}
#pair.app #cable{margin:0;background:none;border:0;height:auto;color:var(--a);font-size:12px;width:auto;padding:4px}
#pair.app #cable:active{opacity:.6}
@media(max-height:315px){#pair.app .brand{display:none}#pair.app p.note{margin:4px 0 0}}
@media(max-width:460px){#pair.app .entry{grid-template-columns:1fr}#pair.app .tools{flex-wrap:wrap}}
.key.panel{border-radius:clamp(3px,calc(var(--h)*.09),11px);border:1px solid color-mix(in srgb,var(--t) 43%,#253646);background:linear-gradient(150deg,color-mix(in srgb,var(--t) 12%,#091420),#0b1420df);box-shadow:inset 0 1px #ffffff0d,0 3px 5px #02070b66}
.key .word{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:96%;font-size:clamp(9px,min(calc(var(--w)*.74 / var(--chars)),calc(var(--h)*.44)),28px);font-weight:650;letter-spacing:.01em}
.key.panel.held,.key.modeOn{color:#08131e;background:var(--t);border-color:#ffffffaa;box-shadow:0 0 16px #5af2ca30}
.key.isToggle:before{content:"";position:absolute;right:9%;top:10%;width:5px;height:5px;border-radius:50%;background:currentColor}
.editing .key.stowed{outline-color:#bda0ff}
#typing .card{width:min(660px,99%);padding:12px}
#typing .card div{display:flex;justify-content:center;gap:5px;margin:4px 0}
#typing button{flex:1;max-width:13%;min-width:0;padding:0;height:clamp(29px,13vh,60px);touch-action:none}
#typing div:last-child button{max-width:none}
#typing button.held{color:#08131e;background:var(--a)}
#panel details{grid-column:1/-1}
#panel summary{padding:8px 0;cursor:pointer;color:var(--a);font-weight:600}
#panel .sticky{position:sticky;bottom:-1px;background:#101b29;box-shadow:0 -6px 12px #101b29;padding:6px 0}
#panel .shortcuts{margin:10px 0;display:flex;gap:8px}
#panel .shortcuts button{flex:1}
/* A small dedicated swipe strip keeps camera movement separate from navigation. */
#pad{position:relative;--link:#ff6477}
#pad.paired{--link:#50ee91}
#edge{position:relative;flex:0 0 14px;z-index:2;touch-action:none}
#edge:after{content:"";position:absolute;inset:0 0 -4px}
#beacon{position:absolute;z-index:1;left:50%;top:0;transform:translateX(-50%);border:0;background:none;width:clamp(48px,9vw,86px);height:28px;padding:0;align-items:flex-start;touch-action:none}
#beacon span{display:flex;align-items:center;justify-content:center;gap:7px;width:100%;height:19px;background:#09121dfa;border:1px solid #334355;border-top:none;border-radius:0 0 14px 14px;box-shadow:0 2px 10px #0003}
#beacon span:before,#beacon span:after{content:"";height:2px;border-radius:2px;background:#63778e;width:19%}
#beacon i,#status:before{content:"";width:8px;height:8px;background:var(--link);border-radius:50%;box-shadow:0 0 9px var(--link);transition:background .18s,box-shadow .18s}
#focusNote{position:absolute;top:22px;left:50%;transform:translateX(-50%);pointer-events:none;background:#09121de8;color:#ffe0a4;font-size:11px;border-radius:12px;white-space:nowrap;padding:4px 10px}
#scrim,#playBar{position:absolute;z-index:3;visibility:hidden;pointer-events:none;transition:opacity .18s,transform .23s cubic-bezier(.18,.82,.27,1),visibility 0s .23s;opacity:0}
#scrim{inset:0;background:#03091090}
#playBar{left:max(8px,env(safe-area-inset-left));top:50%;z-index:4;transform:translate(-112%,-50%);
 width:min(270px,64vw);max-height:calc(100% - 16px);overflow-y:auto;overscroll-behavior:contain;
 background:linear-gradient(140deg,#192b3d,#0c1723 70%);border:1px solid #364e60;border-radius:20px;
 padding:14px;box-shadow:0 16px 48px #0007;touch-action:pan-y}
#pad.toolsOpen #playBar,#pad.toolsOpen #scrim{opacity:1;visibility:visible;pointer-events:auto;transition-delay:0s}
#pad.toolsOpen #playBar{transform:translate(0,-50%)}
#playBar .row{justify-content:space-between}
#playBar .brand{font-size:18px}
#playBar .brand span{display:inline}
#closeTools{height:34px;width:34px;border-radius:10px;color:#adc3d5;background:#233449}
#status{display:flex;align-items:center;gap:8px;font-size:12px;color:#b9ccde;margin:6px 0 15px 4px}
#profile{width:100%;max-width:none;display:flex;justify-content:flex-start;gap:9px;height:47px;border-color:#385867;background:#152d3a}
#profile span{max-width:none;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#profile svg{color:var(--a);width:18px;flex:none}
#profile svg:last-child{margin-left:auto;color:#b6c8dc;width:15px}
#playBar .tools{display:flex;gap:6px;margin-top:10px;flex-wrap:wrap}
#playBar .tools button{flex:1;flex-direction:column;min-width:27%;height:61px;font-size:11px;padding:0 3px;gap:6px}
#playBar .tools #full{flex-basis:100%;height:37px;flex-direction:row}
#playBar .tools svg{color:var(--a);width:19px;height:19px}
#playBar .tools #pause svg{color:#ffb49c}
#playBar button:active{background:#254555}
#playBar .railHint{display:flex;align-items:center;justify-content:center;gap:4px;font-size:11px;font-weight:500;margin:12px 0 0;color:#96adc3}
.railHint svg{width:14px;height:14px}
@media(max-height:305px){#playBar{padding:10px}#playBar .railHint{display:none}#status{margin:4px 2px 9px}#playBar .tools button{height:50px}}
/* One-shot startup. Touch input and animation end with the overlay. */
#intro{position:fixed;inset:0;z-index:20;display:grid;place-items:center;grid-template:minmax(0,1fr) / minmax(0,1fr);overflow:hidden;
 width:100%;height:100%;padding:0;border:0;border-radius:0;filter:none;touch-action:manipulation;
 background:radial-gradient(ellipse at 50% 44%,#103444 0,#0b1b2b 33%,#080f1b 67%,#060b14);
 animation:tdExit .30s 1.56s ease-in both}
#intro svg{width:min(149vw,153vh,1030px);height:auto;overflow:visible}
#intro .stage{transform-origin:360px 141px;animation:tdLift 1.86s ease-in-out both}
#intro .rail{stroke-dasharray:520;animation:tdWire .60s .12s cubic-bezier(.22,.6,.28,1) both}
#intro .shell{animation:tdPower .32s .31s ease-out both}
#intro .controls{transform-box:fill-box;transform-origin:center;animation:tdPress .37s .42s cubic-bezier(.22,.85,.3,1.45) both}
#intro .controls.right{animation-delay:.5s}
#intro .wing{animation:tdStrike .57s .02s cubic-bezier(.55,.05,.25,1) both}
#intro .blade{animation:tdBlade .37s .34s cubic-bezier(.23,.8,.27,1.18) both}
#intro .blade.small{animation-delay:.41s;animation-name:tdBladeSmall}
#intro .flare,#intro .burst{transform-origin:360px 132px;animation:tdFlare .69s .22s both}
#intro .burst{animation:tdBurst .86s .37s cubic-bezier(.12,.58,.28,1) both}
#intro .shine{animation:tdGlint .78s .70s cubic-bezier(.33,.1,.28,1) both}
#intro .title{animation:tdTitle .46s .55s cubic-bezier(.16,.78,.21,1) both}
@keyframes tdStrike{from{opacity:0;transform:translateX(-300px)}42%{opacity:1}70%{opacity:1;transform:none}to{opacity:0;transform:translateX(42px)}}
@keyframes tdWire{from{stroke-dashoffset:520;opacity:.1}58%{opacity:1}to{stroke-dashoffset:0;opacity:.93}}
@keyframes tdPower{from{opacity:0}to{opacity:1}}
@keyframes tdPress{from{opacity:0;transform:scale(.36)}to{opacity:1;transform:scale(1)}}
@keyframes tdBlade{from{opacity:0;transform:translate(-78px,36px)}to{opacity:1;transform:none}}
@keyframes tdBladeSmall{from{opacity:0;transform:translate(78px,-36px)}to{opacity:1;transform:none}}
@keyframes tdFlare{from{opacity:0;transform:scale(.12)}28%{opacity:.96}to{opacity:0;transform:scale(1.25)}}
@keyframes tdBurst{from{transform:scale(.25);opacity:0}34%{opacity:1}to{transform:scale(1.23);opacity:0}}
@keyframes tdGlint{from{transform:translateX(-230px)}to{transform:translateX(270px)}}
@keyframes tdTitle{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
@keyframes tdLift{from{transform:scale(.88)}37%{transform:scale(1.02)}58%,83%{transform:scale(1)}to{transform:scale(1.13)}}
@keyframes tdExit{to{opacity:0;visibility:hidden}}
@media(prefers-reduced-motion:reduce){#intro{display:none}#intro,#intro *{animation:none!important}#playBar,#scrim,#beacon i{transition:none!important}}
</style>
</head>
<body>
<button type="button" id="intro" aria-label="Skip intro">
 <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 360" fill="none" aria-hidden="true">
  <defs>
   <linearGradient id="tdEdge">
    <stop stop-color="#35edbe"/><stop offset=".35" stop-color="#adffeb"/><stop offset=".62" stop-color="#abf8ff"/><stop offset="1" stop-color="#a2f6fc"/>
   </linearGradient>
   <linearGradient id="tdBlue"><stop stop-color="#549fff"/><stop offset="1" stop-color="#a2f6fc"/></linearGradient>
   <linearGradient id="tdGlass" x2=".2" y2="1">
    <stop stop-color="#276379"/><stop offset=".17" stop-color="#163b51"/><stop offset=".62" stop-color="#0c1e31"/><stop offset="1" stop-color="#102b42"/>
   </linearGradient>
   <linearGradient id="tdMint" x2=".3" y2="1">
    <stop stop-color="#edfffd"/><stop offset=".4" stop-color="#73ffdb"/><stop offset="1" stop-color="#21dcb8"/>
   </linearGradient>
   <linearGradient id="tdSweep">
    <stop stop-color="#fff" stop-opacity="0"/><stop offset=".65" stop-color="#d4ffff" stop-opacity=".2"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
   </linearGradient>
   <radialGradient id="tdGlow">
    <stop stop-color="#b2fffc"/><stop offset=".24" stop-color="#40fdda" stop-opacity=".56"/><stop offset="1" stop-color="#1495fd" stop-opacity="0"/>
   </radialGradient>
   <path id="tdShell" d="M360 76H304Q297 76 290 69L285 64Q279 58 270 58H241Q214 58 205 91L182 187C174 222 212 238 235 212L269 175Q275 169 286 169H434Q445 169 451 175L485 212C508 238 546 222 538 187L515 91Q506 58 479 58H450Q441 58 435 64L430 69Q423 76 416 76Z"/>
   <clipPath id="tdClip"><use href="#tdShell"/></clipPath>
   <path id="tdHalf" d="M360 76H304Q297 76 290 69L285 64Q279 58 270 58H241Q214 58 205 91L182 187C174 222 212 238 235 212L269 175Q275 169 286 169H360"/>
   <g id="tdSparks" stroke-linecap="round">
    <path d="M77 136h62m33-52 17 5m-83 109 34-10M238 25l14 13m-91 207 26-15M25 102l48 5m80 46 12-2" stroke-width="2"/>
    <path d="M36 161l64-5m63-42 15 2M88 56l49 14m-7 146 30-10m45 72 12-11M278 7l6 11"/>
    <path d="M146 53v1m44 16v1m-75 97v1m-41 59v1m129 13v1" stroke-width="4"/>
   </g>
   <g id="tdBeam">
    <path d="M-30 132 348 128 361 132 348 136Z" fill="currentColor"/>
    <path d="M129 132H355" stroke="#fff" stroke-width="2"/>
    <path d="M73 120h191m-63 24h113M49 141h109" stroke="currentColor" stroke-width="1.5"/>
    <ellipse cx="335" cy="132" rx="130" ry="25" fill="url(#tdGlow)"/>
   </g>
  </defs>
  <g class="stage">
   <ellipse class="shell" cx="360" cy="135" rx="302" ry="144" fill="url(#tdGlow)" fill-opacity=".24"/>
   <g class="wing" color="#46ffc0"><use href="#tdBeam"/></g>
   <g transform="translate(720 0) scale(-1 1)"><g class="wing" color="#6acaff"><use href="#tdBeam"/></g></g>
   <g class="burst">
    <use href="#tdSparks" stroke="#6dffdb"/><use href="#tdSparks" transform="translate(720 0) scale(-1 1)" stroke="#77c6ff"/>
    <circle cx="360" cy="132" r="166" stroke="#66efff" stroke-opacity=".4"/>
   </g>
   <g class="shell">
    <use href="#tdShell" y="7" fill="#06121f" stroke="#24455e" stroke-width="2"/>
    <use href="#tdShell" fill="url(#tdGlass)"/>
    <path d="M207 184l8-33m298 33-8-33M237 70h30m186 0h30" stroke="url(#tdEdge)" stroke-opacity=".45" stroke-width="3" stroke-linecap="round"/>
    <path d="M306 101h11m86 0h11" stroke="#7fb9d2" stroke-width="4" stroke-linecap="round"/>
    <path d="M285 188h150" stroke="#72ebf3" stroke-width="2" stroke-linecap="round" opacity=".45"/>
    <path d="M315 195h90" stroke="#abf8ff" stroke-linecap="round" opacity=".25"/>
   </g>
   <g class="rail" stroke-linecap="round">
    <g stroke-width="10" opacity=".14"><use href="#tdHalf" stroke="#49ffcc"/><use href="#tdHalf" transform="translate(720 0) scale(-1 1)" stroke="#63baff"/></g>
    <g stroke-width="3.4" stroke="url(#tdEdge)"><use href="#tdHalf"/><use href="#tdHalf" transform="translate(720 0) scale(-1 1)" stroke="url(#tdBlue)"/></g>
   </g>
   <ellipse class="flare" cx="360" cy="132" rx="192" ry="90" fill="url(#tdGlow)"/>
   <g class="controls">
    <circle cx="257" cy="122" r="38" fill="#051627" stroke="#2b586e" stroke-width="2"/>
    <path d="M251 95h12q3 0 3 3v15h15q3 0 3 3v12q0 3-3 3h-15v15q0 3-3 3h-12q-3 0-3-3v-15h-15q-3 0-3-3v-12q0-3 3-3h15V98q0-3 3-3Z" fill="url(#tdMint)"/>
   </g>
   <g class="controls right" stroke="#08192b" stroke-width="4">
    <circle cx="463" cy="100" r="12" fill="#b5ecff"/><circle cx="485" cy="122" r="12" fill="#64abff"/>
    <circle cx="441" cy="122" r="12" fill="#61d6ff"/><circle cx="463" cy="144" r="12" fill="#53f1ca"/>
   </g>
   <g transform="translate(324 86) scale(3)">
    <path class="blade" d="M13.6 5.5 12.8 8H8.2L7.7 10.5H12.5L11.2 18.5H3.8L4.7 16H9.2L9.7 13H4.8L6.1 5.5Z" fill="url(#tdMint)"/>
    <path class="blade small" d="M15.4 5.5H18.1L16.5 16H20.4L19.5 18.5H13.3Z" fill="url(#tdEdge)"/>
   </g>
   <g clip-path="url(#tdClip)"><g class="shine">
    <path d="M349 52h64l-78 180h-64Z" fill="url(#tdSweep)"/><path d="M417 52l-78 180" stroke="#c0ffff" stroke-opacity=".15" stroke-width="4"/>
   </g></g>
   <g class="title">
    <text x="360" y="290" font-family="system-ui,sans-serif" font-weight="850" font-size="49" letter-spacing="-2.5" text-anchor="middle" fill="#f1f9ff">Strafe<tspan fill="#5af2ca">Link</tspan></text>
   </g>
  </g>
 </svg>
</button>
<div id="pad">
<div id="edge">
 <button id="beacon" aria-label="Open toolbar" aria-controls="playBar" aria-expanded="false" title="Swipe left or tap for tools"><span><i></i></span></button>
 <span id="focusNote" hidden></span>
</div>
<div id="scrim" aria-hidden="true"></div>
<aside id="playBar" aria-label="Controller tools" aria-hidden="true" inert>
 <div class="row"><div class="brand"></div><button id="closeTools" class="icon" aria-label="Close toolbar" data-icon="left"></button></div>
 <div id="status" role="status">Disconnected</div>
 <button id="profile" title="Switch or manage layouts"></button>
 <div class="tools">
  <button id="edit" aria-label="Edit layout" data-icon="edit">Edit</button>
  <button id="tune" aria-label="Settings" data-icon="settings">Settings</button>
  <button id="pause" aria-label="Pause controller" data-icon="pause">Pause</button>
  <button id="full" aria-label="Fullscreen" data-icon="full">Fullscreen</button>
 </div>
 <p class="railHint" data-icon="left">Swipe left to hide</p>
</aside>
<header id="editBar" hidden>
<div class="brand"></div><span id="editHint">Drag to move · Tap to edit</span>
<div class="tools"><button id="add" data-icon="add">Add</button><button id="list" data-icon="list" aria-label="All controls"></button><button id="cancel">Cancel</button><button id="done" class="primary">Save</button></div>
</header>
<div id="surfaceWrap"><div id="surface"></div></div>
</div>
<div id="rotate" class="layer"><div class="card"><div id="turn"></div><h2>Turn your phone sideways</h2><p>Keep Minecraft in focus on your laptop. Use both thumbs to play.</p><button class="primary" id="turnFull">Go fullscreen</button></div></div>
<div id="typing" class="layer" hidden></div>
<div id="overlay" class="layer" hidden><section id="panel" class="card" role="dialog" aria-modal="true"></section></div>
<div id="pair" class="layer"><form class="card" id="pairForm" autocomplete="off">
<div class="brand"></div>
<h2>Pair with your laptop</h2>
<p>Enter the six-digit code shown on your computer.</p>
<div class="entry"><label id="hostLabel" hidden>Computer address<input id="computer" inputmode="url" type="text" placeholder="192.168.1.7" autocorrect="off" spellcheck="false" maxlength="42"></label>
<label><span id="codeLabel" hidden>Pairing code</span><input id="pin" type="text" required pattern="[0-9]{6}" inputmode="numeric" maxlength="6" placeholder="000000" aria-label="Pairing code" autocomplete="off"></label></div>
<div id="message" role="alert"></div>
<div class="tools"><button type="submit" id="connect" class="primary">Connect controller</button><button hidden type="button" id="preview">Try layout</button></div>
<p class="note" id="appNote" hidden>Wi-Fi or USB tethering · <button type="button" id="cable">Use direct USB</button></p>
<p class="note" id="browserNote">Private network or USB · Keep this tab open</p>
</form></div>
<div id="snack" hidden role="status"></div>
<script>
'use strict';
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const icons={
 left:'<path d="M14 6l-6 6 6 6"/>',
 logo:'<path fill="currentColor" stroke="none" d="M13.6 5.5 12.8 8H8.2L7.7 10.5H12.5L11.2 18.5H3.8L4.7 16H9.2L9.7 13H4.8L6.1 5.5ZM15.4 5.5H18.1L16.5 16H20.4L19.5 18.5H13.3Z"/>',
 edit:'<path d="M13 5H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8M16 5l3 3M9 15l1-4 9-9 3 3-9 9z"/>',
 add:'<path d="M12 4v16M4 12h16"/>',
 settings:'<path d="M3 6h4m4 0h10M3 12h10m4 0h4M3 18h4m4 0h10"/><circle cx="9" cy="6" r="2"/><circle cx="15" cy="12" r="2"/><circle cx="9" cy="18" r="2"/>',
 pause:'<rect x="5" y="4" width="4" height="16" rx="1"/><rect x="15" y="4" width="4" height="16" rx="1"/>',
 full:'<path d="M9 4H4v5m11-5h5v5M4 15v5h5m6 0h5v-5"/>',
 layers:'<path d="m2 8 10-5 10 5-10 5zm0 5 10 5 10-5M2 17l10 5 10-5"/>',
 down:'<path d="m5 9 7 7 7-7"/>',
 cross:'<circle cx="12" cy="12" r="7" stroke-width="1.2"/><path d="M12 1v5m0 12v5M1 12h5m12 0h5"/><circle cx="12" cy="12" r="1" fill="currentColor" stroke="none"/>',
 rotate:'<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M17 10v4M8 2h10M6 22h10"/>',
 sword:'<path d="M5 16 18 3l4-1-1 5L8 19M3 13l8 8M2 22l5-5M14 10l4-4"/>',
 use:'<path d="M12 2 2.8 7v10l9.2 5 9.2-5V7zM3 7l9 5 9-5m-9 5v10M7 5l9 5"/>',
 jump:'<path d="M12 18V3m-7 7 7-7 7 7M4 21h16M6 16l6-6 6 6"/>',
 sneak:'<path d="m4 8 8 8 8-8M4 20h16"/>',
 sprint:'<path d="m4 5 7 7-7 7M13 5l7 7-7 7"/>',
 bag:'<rect x="4" y="6" width="16" height="16" rx="4"/><path d="M9 6V4a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M8 21v-7h8v7M8 10h8"/>',
 menu:'<path d="M4 5h16M4 12h16M4 19h16"/>',
 swap:'<path d="M3 8h17l-4-4m5 12H4l4 4"/>',
 stick:'<path d="m10.5 2 1.5-1.3L13.5 2m0 20L12 23.3 10.5 22M2 13.5.7 12 2 10.5M22 10.5l1.3 1.5-1.3 1.5" stroke-width=".55"/>',
 list:'<path d="M8 5h13M8 12h13M8 19h13M3 5h1m-1 7h1M3 19h1"/>',
 close:'<path d="M5 5l14 14M19 5 5 19"/>',
 star:'<path d="m12 2 3 7 7 3-7 3-3 7-3-7-7-3 7-3z"/>',
 shield:'<path d="m12 2 8 3v6q0 6-8 11-8-5-8-11V5z"/>',
 bolt:'<path d="m14 2-11 12h8l-1 8 11-13h-8z"/>'
};
function svg(name){return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+icons[name]+'</svg>'}
$$('.brand').forEach(e=>e.innerHTML=svg('logo')+'<span>Strafe<em>Link</em></span>');
$$('[data-icon]').forEach(e=>e.insertAdjacentHTML('afterbegin',svg(e.dataset.icon)));
$('#turn').innerHTML=svg('rotate');
let snackTimer;
function toast(str){$('#snack').textContent=str;$('#snack').hidden=false;clearTimeout(snackTimer);snackTimer=setTimeout(()=>$('#snack').hidden=true,2300)}
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const clamp=(n,l,h)=>Math.min(h,Math.max(l,n));
const clone=x=>JSON.parse(JSON.stringify(x));
const colors={Mint:'#5af2ca',Sky:'#7fcaff',Coral:'#ff947e',Lilac:'#bda0ff',Gold:'#ffcf76',Ice:'#bdcfe6',Rose:'#ff96c3'};
const symbols=['text','key','sword','use','jump','sneak','sprint','bag','menu','swap','star','bolt','shield','cross','pause','full','add'];
const keys={mouse1:'Left click',mouse2:'Right click',mouse3:'Middle click',space:'Space',ctrl:'Left Ctrl',shift:'Left Shift',esc:'Esc',tab:'Tab',f3:'F3',f4:'F4',f5:'F5',enter:'Enter',backspace:'Backspace',up:'↑',down:'↓',left:'←',right:'→',bracketleft:'[',bracketright:']',period:'.',comma:',',minus:'-',equal:'='};
for(const c of 'abcdefghijklmnopqrstuvwxyz0123456789')keys[c]=c.toUpperCase();
const short={mouse1:'LMB',mouse2:'RMB',mouse3:'MMB',ctrl:'Ctrl',shift:'Shift',space:'␣'};
function base(type,x,y,size,tone){return{type,x,y,size,tone,opacity:100}}
function button(label,key,x,y,icon='key',tone='Ice',size=51,shape='tile'){
 return {...base('key',x,y,size,tone),label,key,icon,shape,mode:'hold'};
}
function stick(){return {...base('stick',.14,.602,152,'Mint'),dirs:['w','a','s','d']}}
function hot(){return {...base('hot',.476,.868,42,'Mint'),slots:[...'123456789']}}
function factory(swipePair=true){
 const buttons=[
 stick(),hot(),
 button('Sprint','ctrl',.065,.147,'sprint','Mint'),
 button('Sneak','shift',.151,.147,'sneak'),
 button('Inventory','e',.237,.147,'bag'),
 button('Swap','f',.323,.147,'swap'),
 button('Menu','esc',.937,.147,'menu'),
 button('Jump','space',.764,.674,'jump','Mint',78,'round'),
 button('Attack','mouse1',.904,.502,'sword','Coral',81,'round'),
 button('Use','mouse2',.904,.844,'use','Sky',72,'round')];
 // Give fresh layouts one swipe pair without changing existing profiles.
 if(swipePair)for(const b of buttons)if(b.key==='ctrl'||b.key==='shift')b.mode='swipe';
 return {name:'Vanilla',sensitivity:135,invert:false,tap:true,vibe:false,dead:18,hints:true,buttons};
}
// Imported coordinates are data. Parse only numbers, fixed variables and arithmetic.
function mojoCoordinate(expr,vars){
 if(Number.isFinite(expr))return expr;
 if(typeof expr!=='string'||expr.length>8192)throw Error('Bad coordinate');
 const token=/\s*(?:([0-9]+(?:\.[0-9]*)?|\.[0-9]+)([Ee][+-]?\d+)?|\$\{([a-z_]+)\}|(px|[()+*/-]))/y;
 let value,kind,at=0,count=0;
 const text=expr.trim();
 function advance(){
   if(at>=text.length){kind='end';return}
   token.lastIndex=at;
   const m=token.exec(text);
   if(!m||++count>2048)throw Error('Bad expression');
   at=token.lastIndex;
   if(m[4]){kind=m[4];return}
   kind='number';value=m[3]?vars[m[3]]:Number(m[1]+(m[2]||''));
   if(!Number.isFinite(value))throw Error('Unknown number');
 }
 function atom(depth){
   if(depth>20)throw Error('Too deep');
   if(kind==='+'||kind==='-'){const sign=kind;advance();return (sign==='-'?-1:1)*atom(depth+1)}
   if(kind==='px'){advance();if(kind!=='(')throw Error('Missing px argument')}
   if(kind==='('){
     advance();const v=sum(depth+1);
     if(kind!==')')throw Error('Missing close');
     advance();return v;
   }
   if(kind!=='number')throw Error('Missing number');
   const v=value;advance();return v;
 }
 function product(depth){
   let n=atom(depth);
   while(kind==='*'||kind==='/'){const op=kind;advance();const v=atom(depth);n=op==='*'?n*v:n/v}
   return n;
 }
 function sum(depth){
   let n=product(depth);
   while(kind==='+'||kind==='-'){const op=kind;advance();n+=(op==='+'?1:-1)*product(depth)}
   return n;
 }
 advance();const result=sum(0);
 if(kind!=='end'||!Number.isFinite(result))throw Error('Invalid coordinate');
 return result;
}
const special={keyboard:'Touch keyboard',gui:'Show / hide controls',precision:'Precision mouse',drawer:'Open / close drawer'};
const bindings={...keys,...special};
const isSpecial=k=>Object.prototype.hasOwnProperty.call(special,k);
const boundKeys=b=>isSpecial(b.key)?[]:[b.key,...(b.also||[])];
const mojoKeyCodes={'-1':'keyboard','-2':'gui','-3':'mouse1','-4':'mouse2','-5':'precision','-6':'mouse3',
 32:'space',44:'comma',45:'minus',46:'period',61:'equal',91:'bracketleft',93:'bracketright',
 256:'esc',257:'enter',258:'tab',259:'backspace',262:'right',263:'left',264:'down',265:'up',
 292:'f3',293:'f4',294:'f5',340:'shift',341:'ctrl',344:'shift',345:'ctrl'};
function mappedCode(n){
 if(!Number.isInteger(n))return undefined;
 if((n>=65&&n<=90)||(n>=48&&n<=57))return String.fromCharCode(n).toLowerCase();
 return mojoKeyCodes[n];
}
// Rectangular keys use independent screen fractions on both axes.
function panelKey(label,key,x,y,w,h,mode='hold',tone='Ice',also=[]){
 return {...button(label,key,x/760,y/294,'text',tone,h,'panel'),width:w,mode,also};
}
function mojoPad(){
 const k=panelKey,buttons=[];
 const utility=[['Keys','keyboard'],['GUI','gui'],['Chat','t'],['Tab','tab'],['3rd','f5'],['More','drawer']];
 utility.forEach(([s,key],i)=>buttons.push(k(s,key,36+i*59,22,54,34,'hold',isSpecial(key)?'Sky':'Ice')));
 buttons.push(k('Mouse','precision',523,22,65,34,'hold','Sky'),k('Esc','esc',447,22,54,34));
 const drawer=[['Debug','f3'],['Drop','q'],['Swap','f'],['Pick','mouse3']];
 drawer.forEach(([s,key],i)=>buttons.push({...k(s,key,36+i*59,61,54,34,'hold','Lilac'),inDrawer:true}));
 const pad=[['↖','w',0,0,['a']],['▲','w',1,0],['↗','w',2,0,['d']],
  ['◀','a',0,1],['■','shift',1,1],['▶','d',2,1],
  ['↙','s',0,2,['a']],['▼','s',1,2],['↘','s',2,2,['d']]];
 pad.forEach(([s,key,col,row,also])=>buttons.push(k(s,key,40+64*col,131+64*row,61,61,key==='shift'?'toggle':'swipe',key==='shift'?'Gold':also?'Ice':'Mint',also)));
 buttons.push(k('Sprint','ctrl',243,259,70,61,'hold','Mint'),
  k('SEC','mouse2',614,51,92,90,'hold','Sky'),k('PRI','mouse1',710,51,92,90,'hold','Coral'));
 for(let n=1;n<=9;n++)buttons.push(k(String(n),String(n),551+45*((n-1)%5),126+45*Math.floor((n-1)/5),42,41,'swipe'));
 buttons.push(k('Inv','e',731,171,42,41,'hold','Gold'),k('Sneak','shift',585,248,98,80,'hold','Ice'),k('Jump','space',698,248,110,80,'hold','Mint'));
 return {...factory(),name:'Mojo pad',buttons};
}
// Pack close to the requested top-left without burying buttons that overlapped
// on the source phone. The largest controls get their original positions first.
function fitPanels(buttons){
 const placed=[];
 for(const b of buttons.slice().sort((a,b)=>b.width*b.size-a.width*a.size)){
   const w=b.width,h=b.size;
   const x0=clamp(b.x*760-w/2,4,756-w),y0=clamp(b.y*294-h/2,4,290-h);
   const xs=[x0,4,756-w],ys=[y0,4,290-h];
   for(const r of placed){xs.push(r.x-w-2,r.x+r.w+2);ys.push(r.y-h-2,r.y+r.h+2)}
   let dist=Infinity,best;
   for(const x of xs)for(const y of ys){
     const d=(x-x0)**2+(y-y0)**2;
     if(d>=dist||x<4||y<4||x+w>756||y+h>290)continue;
     if(placed.some(r=>x<r.x+r.w+1&&x+w+1>r.x&&y<r.y+r.h+1&&y+h+1>r.y))continue;
     best={x,y,w,h};dist=d;
   }
   if(!best)throw Error('Too crowded');
   b.x=(best.x+w/2)/760;b.y=(best.y+h/2)/294;placed.push(best);
 }
}
function importMojo(data,name){
 const rows=data.mControlDataList;
 if(data.version!==3||!Array.isArray(rows)||!rows.length||rows.length>45||
    data.mDrawerDataList?.length||data.mJoystickDataList?.length)throw Error('Use a v3 button layout');
 const sw=1000,sh=460,scale=100;
 const buttons=rows.map(r=>{
   if(!r||typeof r.name!=='string'||!Array.isArray(r.keycodes)||r.keycodes.length>4||
      !Number.isFinite(r.width)||!Number.isFinite(r.height)||r.width<=0||r.height<=0)throw Error('Invalid button');
   const codes=[...new Set(r.keycodes.filter(n=>n!==0).map(mappedCode))];
   if(!codes.length||codes.includes(undefined)||(codes.length>1&&codes.some(isSpecial)))throw Error('Unsupported key');
   const [key,...also]=codes;
   const vars={screen_width:sw,screen_height:sh,margin:2,preferred_scale:scale,width:r.width,height:r.height};
   const x=mojoCoordinate(r.dynamicX??r.x,vars),y=mojoCoordinate(r.dynamicY??r.y,vars);
   const mode=isSpecial(key)?'hold':r.isToggle?'toggle':r.isSwipeable?'swipe':'hold';
   const tone=key==='mouse1'?'Coral':key==='mouse2'||isSpecial(key)?'Sky':
     ['w','a','s','d'].includes(key)?'Mint':mode==='toggle'?'Gold':'Ice';
   const b=panelKey(r.name.slice(0,14),key,(x+r.width/2)/sw*760,(y+r.height/2)/sh*294,
     clamp(Math.round(r.width*760/sw),28,300),clamp(Math.round(r.height*294/sh),22,200),mode,tone,also);
   b.opacity=clamp(Math.round((r.opacity??1)*100),15,100);
   b.hideable=r.isHideable!==false;
   b.look=!!r.passThruEnabled;
   return b;
 });
 fitPanels(buttons);
 return {...factory(),name:name.replace(/\.json$/i,'').trim().slice(0,24)||'Imported pad',buttons,hints:false};
}

function valid(p){
 const num=(v,l,h)=>Number.isFinite(v)&&v>=l&&v<=h;
 const str=(s,n)=>typeof s==='string'&&s.length<=n;
 const one=(v,obj)=>typeof v==='string'&&Object.prototype.hasOwnProperty.call(obj,v);
 const many=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(k=>one(k,keys));
 return p&&str(p.name,24)&&p.name.trim()&&num(p.sensitivity,10,400)&&num(p.dead,5,55)&&
 ['invert','tap','vibe','hints'].every(k=>typeof p[k]==='boolean')&&Array.isArray(p.buttons)&&p.buttons.length<=45&&p.buttons.every(b=>b&&num(b.x,0,1)&&num(b.y,0,1)&&num(b.size,20,240)&&num(b.opacity,15,100)&&one(b.tone,colors)&&
 ((b.type==='key'&&str(b.label,14)&&one(b.key,bindings)&&symbols.includes(b.icon)&&['tile','round','panel'].includes(b.shape)&&
   (b.width===undefined||num(b.width,20,360))&&
   (b.also===undefined||(Array.isArray(b.also)&&b.also.length<=3&&b.also.every(k=>one(k,keys))))&&
   ['hideable','look','inDrawer'].every(k=>b[k]===undefined||typeof b[k]==='boolean')&&
   (!isSpecial(b.key)||(b.mode==='hold'&&!b.also?.length))&&['hold','toggle','swipe'].includes(b.mode))||
 (b.type==='stick'&&many(b.dirs,4))||(b.type==='hot'&&many(b.slots,9))));
}
const storeKey='strafelink-v1';
let db={version:2,index:0,layouts:[factory()]};
// Remove only unchanged starter templates from older browser installations.
function upgrade(d){
 if(d.version===2)return d;
 const old=factory(false);
 old.name='Classic';old.buttons[4].label='Bag';
 const prior=clone(old);prior.name='Tensura';
 [...'zxcv'].forEach((c,i)=>prior.buttons.push(button('Skill '+(i+1),c,.565+i*.086,.147,'key','Lilac')));
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const selected=d.layouts[d.index];
 const kept=d.layouts.filter(p=>!same(p,old)&&!same(p,prior));
 if(kept.length<25)kept.unshift(factory());
 return {version:2,index:Math.max(0,kept.indexOf(selected)),layouts:kept};
}
try{
 const d=JSON.parse(localStorage.getItem(storeKey));
 if(d&&Array.isArray(d.layouts)&&d.layouts.length<=25&&d.layouts.every(valid)&&Number.isInteger(d.index)&&d.layouts[d.index])db=upgrade(d);
}catch{}
let current=db.layouts[db.index],editing=false,draft=null;
function save(){db.layouts[db.index]=current;try{localStorage.setItem(storeKey,JSON.stringify(db))}catch{toast('Storage blocked. Export a layout to keep it.')}}
const surface=$('#surface');
const controls=()=>editing?draft:current;
function position(el,b){
 const w=surface.clientWidth,h=surface.clientHeight,u=Math.min(w/760,h/294);
 let bh=clamp(b.size*u,Math.min(30,h*.20),h*.86),bw=bh;
 if(b.type==='key'&&b.width!==undefined){
   bw=b.width*w/760;bh=b.size*h/294;
 }else if(b.type==='hot')bw=Math.min(w*.96,bh*7.7);
 el.style.setProperty('--h',bh+'px');el.style.setProperty('--w',bw+'px');
 el.style.left=clamp(b.x*w-bw/2,4,w-bw-4)+'px';
 el.style.top=clamp(b.y*h-bh/2,4,h-bh-4)+'px';
}
function label(b){return b.type==='stick'?'Joystick':b.type==='hot'?'Hotbar':b.label||bindings[b.key]}
function draw(){
 const p=controls();
 $('#profile').innerHTML=svg('layers')+'<span>'+esc(current.name)+'</span>'+svg('down');
 $('#edge').hidden=editing;$('#editBar').hidden=!editing;
 $('#pad').classList.toggle('editing',editing);
 surface.replaceChildren();
 if(!editing&&p.hints&&!hiddenControls){
   surface.innerHTML='<div id="guide">'+svg('cross')+'<span>SWIPE TO LOOK</span>'+(p.tap?'<small>Tap to click</small>':'')+'</div>';
 }
 p.buttons.forEach((b,i)=>{
   const el=document.createElement('div');
   el.className='key '+(b.type==='key'?'action':b.type)+(b.type==='key'?' '+b.shape:'')+(b.type==='key'&&b.mode==='swipe'?' swipeable':'');
   if(b.type==='key'){
     const keep=b.key==='gui'||b.key==='drawer';
     el.hidden=!editing&&!keep&&((hiddenControls&&b.hideable!==false)||(b.inDrawer&&!drawerOpen));
     el.classList.toggle('modeOn',(b.key==='gui'&&hiddenControls)||(b.key==='drawer'&&drawerOpen)||(b.key==='precision'&&precision));
     el.classList.toggle('stowed',!!b.inDrawer);
     el.classList.toggle('isToggle',b.mode==='toggle'&&b.icon==='text');
   }
   el.setAttribute('aria-label',label(b));el.setAttribute('role','button');el.dataset.i=i;
   el.style.setProperty('--t',colors[b.tone]);el.style.opacity=b.opacity/100;
   if(b.type==='stick')el.innerHTML=svg('stick')+'<div class="knob"></div>';
   if(b.type==='hot')el.innerHTML=b.slots.map((k,j)=>'<i data-slot="'+j+'">'+esc(short[k]||keys[k])+'</i>').join('');
   if(b.type==='key'){
     if(b.icon==='text'){
       el.style.setProperty('--chars',Math.max(.9,label(b).length*.61));
       el.innerHTML='<b class="word">'+esc(label(b))+'</b>';
     }else el.innerHTML=(b.icon==='key'?'<b>'+esc(short[b.key]||bindings[b.key])+'</b>':svg(b.icon))+
       '<small>'+esc(b.label)+(b.mode==='toggle'?' •':'')+'</small>';
     if(b.icon==='key'&&(short[b.key]||bindings[b.key]).length>2)el.firstChild.style.fontSize='calc(var(--h)*.23)';
   }
   position(el,b);surface.appendChild(el);
 });
}
const android=false;
let preview=false, destination=location.host;
function localAddress(input){
 const match=/^(?:http:\/\/)?([0-9]{1,3}(?:\.[0-9]{1,3}){3})(?::(\d{1,5}))?\/?$/i.exec(input.trim());
 if(!match)return '';
 const parts=match[1].split('.').map(Number),port=Number(match[2]||8765);
 const [a,b,c,d]=parts;
 if(parts.some(n=>n>255)||port<1024||port>65535)return '';
 if(!(a===10||(a===172&&b>=16&&b<=31)||(a===192&&b===168)||(a===127&&b===0&&c===0&&d===1)))return '';
 return parts.join('.')+':'+port;
}
if(android){
 $('#pair').classList.add('app');
 for(const id of ['hostLabel','codeLabel','preview','appNote'])$('#'+id).hidden=false;
 $('#browserNote').hidden=$('#full').hidden=true;
 $('#computer').required=true;
 $('#pair h2').textContent='Connect to your PC';
 $('#pair h2 + p').textContent='Start StrafeLink on your PC, then enter the address and code.';
 try{$('#computer').value=localStorage.getItem('last-host')||''}catch{}
 $('#cable').onclick=()=>{
   $('#computer').value='127.0.0.1';
   $('#message').textContent='Use --usb on your computer. USB tethering uses the PC address instead.';
   $('#pin').focus();
 };
 $('#preview').onclick=()=>{
   unpair();preview=true;live=true;$('#pair').hidden=true;setStatus('Preview');draw();toolTip();
 };
}
// One tab retains the pairing key while reloading or reconnecting.
let sid=Array.from(crypto.getRandomValues(new Uint8Array(24)),n=>n.toString(16).padStart(2,'0')).join('');
try{sid=sessionStorage.getItem('strafelink-session')||sid;sessionStorage.setItem('strafelink-session',sid)}catch{}
let ws=null,paired=false,live=false,epoch=-1,lastAck=0,retryTimer,timeoutTimer,readyOnce=false;
let toolsOpen=false,toolGesture=null;
const toolBar=$('#playBar'),edge=$('#edge'),beacon=$('#beacon'),scrim=$('#scrim');
function setTools(open){
 if(open&&(editing||!$('#pair').hidden||!$('#overlay').hidden||!$('#typing').hidden))return;
 toolGesture=null;
 if(toolsOpen===open)return;
 toolsOpen=open;
 if(open){clearAll();$('#snack').hidden=true}
 $('#pad').classList.toggle('toolsOpen',open);
 toolBar.inert=!open;
 toolBar.setAttribute('aria-hidden',String(!open));
 beacon.setAttribute('aria-expanded',String(open));
}
function toolTip(){
 try{
   if(localStorage.getItem('strafelink-tools-seen'))return;
   localStorage.setItem('strafelink-tools-seen','1');
 }catch{}
 toast('Swipe left across the top or tap the dot for tools');
}
// Capture only touches that START in the navigation strip or the open drawer.
// A swipe that started on a key or the camera never enters this handler.
function startToolGesture(e){
 if(toolGesture||(e.pointerType==='mouse'&&e.button!==0))return;
 const capture=e.target.closest('button')||e.currentTarget;
 capture.setPointerCapture(e.pointerId);
 toolGesture={id:e.pointerId,x:e.clientX,y:e.clientY,open:toolsOpen};
}
function finishToolGesture(e){
 const p=toolGesture;
 if(!p||p.id!==e.pointerId)return;
 toolGesture=null;
 if(e.type!=='pointerup')return;
 const dx=p.x-e.clientX,dy=Math.abs(p.y-e.clientY);
 if(dx>=28&&dx>dy*1.25){
   setTools(!p.open);
   // Do not run a button's tap action at the end of a drawer swipe.
   if(p.open)toolBar.inert=true;
 }
}
for(const el of [toolBar,edge,scrim]){
 el.onpointerdown=startToolGesture;
 el.onpointerup=el.onpointercancel=el.onlostpointercapture=finishToolGesture;
}
beacon.onclick=()=>setTools(true);
$('#closeTools').onclick=scrim.onclick=()=>setTools(false);
document.addEventListener('keydown',e=>{if(toolsOpen&&e.key==='Escape')setTools(false)});
function setStatus(s){
 const connected=paired&&!preview;
 if($('#status').textContent!==s)$('#status').textContent=s;
 $('#pad').classList.toggle('paired',connected);
 const state=connected?'Connected':'Disconnected';
 if(beacon.dataset.state!==state){
   beacon.dataset.state=state;
   beacon.setAttribute('aria-label','Open toolbar, '+state.toLowerCase());
   beacon.title=state+' · Swipe left or tap for tools';
 }
 const note=$('#focusNote');
 const show=s==='Focus Minecraft'||s==='Reconnecting';
 if(show&&note.textContent!==s)note.textContent=s;
 note.hidden=!show;
}
const intro=$('#intro');
intro.onclick=()=>intro.hidden=true;
intro.onanimationend=e=>{if(e.target===intro)intro.hidden=true};
setTimeout(()=>intro.hidden=true,2300);
setStatus('Disconnected');
const touches=new Map(),toggles=new Set();
let mx=0,my=0,editDrag=null;
let motionTimer=null,lastMotion=-Infinity,lastSend=-Infinity;
const motionInterval=7; // Leave room for button events under the 240 packet/s limit.
let hiddenControls=false,drawerOpen=false,precision=false;
function resetLayers(){
 hiddenControls=drawerOpen=precision=false;
 $('#typing').hidden=true;
}
function panelAction(key){
 clearAll();
 if(key==='keyboard'){openKeyboard();return}
 if(key==='gui')hiddenControls=!hiddenControls;
 if(key==='drawer')drawerOpen=!drawerOpen;
 if(key==='precision'){
   precision=!precision;
   toast(precision?'Precision mouse on':'Normal sensitivity');
 }
 draw();
}
function openKeyboard(){
 const layout=['1234567890','qwertyuiop','asdfghjkl','zxcvbnm,.-'];
 const cap=(key,title=key.toUpperCase())=>'<button data-key="'+key+'">'+title+'</button>';
 const wrap=arr=>'<div>'+arr.join('')+'</div>';
 const kb=$('#typing');
 kb.innerHTML='<section class="card">'+layout.map(row=>wrap([...row].map(k=>cap(k)))).join('')+
   wrap([cap('shift','Shift'),cap('space','Space'),cap('backspace','⌫'),cap('enter','Enter'),'<button class="primary" id="closeKeys">Done</button>'])+'</section>';
 kb.hidden=false;
 $('#closeKeys').onclick=()=>{clearAll();kb.hidden=true};
 kb.onpointerdown=e=>{
   const el=e.target.closest('[data-key]');
   if(!el||!live)return;
   e.preventDefault();kb.setPointerCapture(e.pointerId);
   touches.set(e.pointerId,{type:'typing',keys:[el.dataset.key],highlight:el,el,start:performance.now()});
   highlight();emit();
 };
 kb.onpointerup=kb.onpointercancel=kb.onlostpointercapture=pointerUp;
}

function clearAll(){
 cancelMotion();
 lastMotion=-Infinity;
 toolGesture=null;
  $('#typing').hidden=true;touches.clear();toggles.clear();mx=my=0;editDrag=null;
  $$('.held').forEach(e=>e.classList.remove('held'));
  $$('.knob').forEach(e=>e.style.transform='');
  emit();
}
function unpair(){
 clearTimeout(retryTimer);clearTimeout(timeoutTimer);
 clearAll();
 if(ws){ws.onclose=ws.onmessage=ws.onopen=null;ws.close();ws=null}
 paired=live=preview=readyOnce=false;epoch=-1;setTools(false);setStatus('Disconnected');
 try{sessionStorage.removeItem('strafelink-was-paired')}catch{}
 $('#pair').hidden=false;$('#pin').value='';$('#connect').disabled=false;$('#message').textContent='';
}
function connect(pin){
 clearTimeout(retryTimer);clearTimeout(timeoutTimer);
 if(ws){ws.onclose=null;ws.close()}
 if(android){
   destination=localAddress($('#computer').value);
   if(!destination){$('#message').textContent='Enter the private IPv4 address shown on your computer.';return}
 }
 let sock;
 try{sock=ws=new WebSocket('ws://'+destination+(android?'/android':'/pad'))}
 catch{ $('#message').textContent='Connection unavailable. Check the address and network.';return }
 let rejected=false;
 $('#connect').disabled=true;$('#message').textContent='';
 timeoutTimer=setTimeout(()=>{if(ws===sock&&!paired)sock.close()},4500);
 sock.onopen=()=>sock.send(JSON.stringify({session:sid,pin}));
 sock.onmessage=event=>{
   if(sock!==ws)return;
   const data=JSON.parse(event.data);
   if(data.error){
      rejected=true;readyOnce=paired=live=false;setTools(false);setStatus('Disconnected');clearAll();
      $('#message').textContent=({pair:'',taken:'Already paired. Restart the laptop helper to change tabs.',wrong:'Incorrect code. Check the laptop terminal.',slow:'Too many tries. Wait 30 seconds.'})[data.error];
      $('#pin').value='';$('#pair').hidden=false;$('#connect').disabled=false;return;
   }
   clearTimeout(timeoutTimer);
   lastAck=performance.now();
   if(android&&!paired)try{localStorage.setItem('last-host',destination.replace(/:8765$/,''))}catch{}
   paired=true;readyOnce=true;try{sessionStorage.setItem('strafelink-was-paired','1')}catch{}
   if(!$('#pair').hidden){$('#computer').blur();$('#pin').blur();$('#pin').value='';$('#pair').hidden=true;draw();toolTip()}
   live=data.state!=='wait';
   if(data.epoch!==epoch){epoch=data.epoch;clearAll()}
   setStatus(data.state==='demo'?'Demo':live?'Live':'Focus Minecraft');
 };
 sock.onclose=()=>{
   if(ws!==sock)return;
   clearTimeout(timeoutTimer);live=false;paired=false;epoch=-1;setStatus('Disconnected');clearAll();
   $('#connect').disabled=false;
   if(readyOnce&&!rejected){
     setStatus('Reconnecting');retryTimer=setTimeout(()=>connect(''),1300);
   } else if(!rejected){
     $('#message').textContent='Cannot reach your computer. Check the network, cable and address.';
     $('#pair').hidden=false;
   }
 };
}
$('#pairForm').onsubmit=e=>{e.preventDefault();connect($('#pin').value)};
function cancelMotion(){
 if(motionTimer!==null){clearTimeout(motionTimer);motionTimer=null}
}
function emit(){
 // A button or release packet also flushes any pending mouse deltas.
 cancelMotion();
 if(!ws||ws.readyState!==1||!paired)return;
 if(ws.bufferedAmount>8192){mx=my=0;ws.close();return}
 const held=new Set();
 if(live&&!editing&&!toolsOpen&&$('#overlay').hidden&&!document.hidden){
   toggles.forEach(i=>boundKeys(current.buttons[i]).forEach(k=>held.add(k)));
   for(const p of touches.values())for(const k of p.keys)held.add(k);
 }
 const x=live?clamp(Math.trunc(mx),-512,512):0;
 const y=live?clamp(Math.trunc(my),-512,512):0;
 if(live){mx-=x;my-=y}else{mx=my=0}
 const now=performance.now();
 if(x||y)lastMotion=now;
 lastSend=now;
 ws.send(JSON.stringify({e:epoch,k:[...held].slice(0,14),x,y}));
 if(live&&(Math.trunc(mx)||Math.trunc(my)))scheduleMotion();
}
// Send the first usable sample immediately, independent of rendering.
// Combine only closely spaced samples. A timer flushes the last movement
// even if the finger comes to a stop without lifting.
function scheduleMotion(){
 if(!paired||!live||!ws||ws.readyState!==1)return;
 if(!Math.trunc(mx)&&!Math.trunc(my))return;
 const wait=motionInterval-(performance.now()-lastMotion);
 if(wait<=0.5&&ws.bufferedAmount<2048){emit();return}
 if(ws.bufferedAmount>8192){emit();return}
 if(motionTimer===null){
   motionTimer=setTimeout(()=>{
     motionTimer=null;
     if(Math.trunc(mx)||Math.trunc(my))scheduleMotion();
   },ws.bufferedAmount>=2048?motionInterval:Math.max(1,Math.ceil(wait)));
 }
}
setInterval(()=>{
 if(paired&&performance.now()-lastAck>3600){ws.close();return}
 if(paired&&performance.now()-lastSend>=140)emit();
},145);
function tapFeedback(p){
 if(!current.vibe||p.type==='look'||p.type==='stick'||performance.now()-p.start>=220)return;
 if(!p.dragged&&navigator.vibrate)navigator.vibrate(10);
}
function joystick(p,e){
 const r=p.box;
 let dx=(e.clientX-r.x-r.width/2)/(r.width*.34),dy=(e.clientY-r.y-r.height/2)/(r.height*.34);
 const len=Math.hypot(dx,dy);
 if(len>1){dx/=len;dy/=len}
 const d=p.b.dirs;
 const next=[];
 if(len>current.dead/100){
   const m=Math.min(1,len)*.39;
   if(dy< -m)next.push(d[0]);if(dx< -m)next.push(d[1]);
   if(dy>m)next.push(d[2]);if(dx>m)next.push(d[3]);
 }
 p.el.querySelector('.knob').style.transform='translate('+(dx*74)+'%,'+(dy*74)+'%)';
 if(next.join()!==p.keys.join()){p.keys=next;emit()}
}
function highlight(){
 $$('.held').forEach(e=>e.classList.remove('held'));
 for(const p of touches.values())if(p.highlight)p.highlight.classList.add('held');
 toggles.forEach(i=>surface.querySelector('[data-i="'+i+'"]').classList.add('held'));
}
function chooseSlot(p,el){
 const slot=el&&el.closest('i');
 if(!slot||slot.parentNode!==p.el||slot===p.highlight)return;
 const key=p.b.slots[Number(slot.dataset.slot)];
 p.el.querySelectorAll('i').forEach(s=>s.classList.toggle('chosen',s===slot));
 p.highlight=slot;p.keys=[key];highlight();emit();
}
// Only gestures started on a swipeable button can switch buttons.
// Pointer capture keeps move events on the surface, so hit-test the live position.
function swipeTo(p,target){
 const hit=target?.closest('.key.swipeable');
 const el=hit?.parentNode===surface?hit:null;
 if(el===p.highlight)return;
 p.el=p.highlight=el;
 p.keys=el?boundKeys(current.buttons[Number(el.dataset.i)]):[];
 highlight();
 emit();
}
function pointerDown(e){
 if(toolsOpen)return;
 // The pad never emulates secondary click, including stylus barrel buttons.
 if(e.button!==undefined&&e.button!==0){e.preventDefault();return}
 e.preventDefault();
 const el=e.target.closest('.key'),i=el?Number(el.dataset.i):-1,b=controls().buttons[i];
 if(editing){
   if(!el||editDrag)return;
   surface.setPointerCapture(e.pointerId);
   editDrag={id:e.pointerId,el,i,sx:e.clientX,sy:e.clientY,x:el.offsetLeft+el.offsetWidth/2,y:el.offsetTop+el.offsetHeight/2,moved:false};
   return;
 }
 if(!live){toast(paired?'Switch to Minecraft on the laptop':'Waiting for the laptop');return}
 if(!$('#overlay').hidden||!$('#pair').hidden)return;
 if(b?.type==='key'&&isSpecial(b.key)){panelAction(b.key);return}
 if(el&&b.mode!=='swipe'&&[...touches.values()].some(t=>t.el===el))return;
 surface.setPointerCapture(e.pointerId);
 const p={el,i,b,sx:e.clientX,sy:e.clientY,x:e.clientX,y:e.clientY,start:performance.now(),keys:[],type:b?b.type:'look',dist:0};
 touches.set(e.pointerId,p);
 p.aim=!b||(b.type==='key'&&b.mode!=='swipe'&&(b.look??['mouse1','mouse2'].includes(b.key)));
 if(!b)return;
 if(b.type==='key'&&b.mode==='swipe'){
   p.type='swipe';swipeTo(p,el);return;
 }
 if(p.type==='stick'){p.box=el.getBoundingClientRect();joystick(p,e);return}
 if(p.type==='hot'){chooseSlot(p,e.target);return}
 if(b.mode==='toggle'){
    if(toggles.has(i))toggles.delete(i);else toggles.add(i);
 }else{p.highlight=el;p.keys=boundKeys(b)}
 highlight();emit();
}
function pointerMove(e){
 if(editDrag&&e.pointerId===editDrag.id){
    const d=editDrag,dx=e.clientX-d.sx,dy=e.clientY-d.sy;
    if(!d.moved&&Math.hypot(dx,dy)<5)return;
    d.moved=true;
    const b=draft.buttons[d.i];
    b.x=clamp((d.x+dx)/surface.clientWidth,0,1);
    b.y=clamp((d.y+dy)/surface.clientHeight,0,1);
    position(d.el,b);return;
 }
 const p=touches.get(e.pointerId);
 if(!p)return;
 if(!p.dragged&&(Math.abs(e.clientX-p.sx)>=6||Math.abs(e.clientY-p.sy)>=6))p.dragged=true;
 if(p.type==='swipe'){swipeTo(p,document.elementFromPoint(e.clientX,e.clientY));return}
 if(p.type==='stick'){joystick(p,e);return}
 if(p.type==='hot'){chooseSlot(p,document.elementFromPoint(e.clientX,e.clientY));return}
 if(p.aim&&!p.raw)moveCamera(p,e);
}
function moveCamera(p,e,flushLater=true){
 const dx=e.clientX-p.x,dy=e.clientY-p.y;
 if(!Number.isFinite(dx)||!Number.isFinite(dy)||(!dx&&!dy))return;
 p.x=e.clientX;p.y=e.clientY;
 if(!p.dragged){
   p.dist+=Math.hypot(dx,dy);
   p.dragged=p.dist>=6;
 }
 if(!live||!paired)return;
 const speed=current.sensitivity/100*(precision ? .35 : 1);
 mx+=dx*speed;
 my+=dy*speed*(current.invert?-1:1);
 if(flushLater)scheduleMotion();
}
// A regular pointermove can repeat the same samples that arrived via
// pointerrawupdate. Choose one movement stream per finger.
function rawMove(e){
 const p=touches.get(e.pointerId);
 if(!p?.aim||editing||toolsOpen)return;
 p.raw=true;
 moveCamera(p,e);
}
function pointerUp(e){
 if(editDrag&&editDrag.id===e.pointerId){
   const d=editDrag;editDrag=null;
   if(!d.moved&&e.type==='pointerup')openControl(d.i);
   return;
 }
 const p=touches.get(e.pointerId);
 if(!p)return;
 if(e.type==='pointercancel'||e.type==='lostpointercapture'){clearAll();return}
 if(p.aim)moveCamera(p,e,false);
 tapFeedback(p);
 if(e.type==='pointerup'&&p.type==='look'&&current.tap&&!p.dragged&&performance.now()-p.start<250){
   p.keys=['mouse1'];emit();
 }
 if(p.type==='stick')p.el.querySelector('.knob').style.transform='';
 touches.delete(e.pointerId);highlight();emit();
}
surface.onpointerdown=pointerDown;surface.onpointermove=pointerMove;
if(window.isSecureContext&&'onpointerrawupdate' in window){
 surface.addEventListener('pointerrawupdate',rawMove,{passive:true});
}
// Suppress native long-press gestures on the controller only. Do not
// interfere with text input, clipboard actions or sliders in the editor.
function blockPadDefault(e){if(e.cancelable)e.preventDefault()}
surface.ontouchstart=blockPadDefault;
surface.onauxclick=surface.onselectstart=surface.ondragstart=blockPadDefault;
surface.onpointerup=surface.onpointercancel=surface.onlostpointercapture=pointerUp;
document.addEventListener('contextmenu',e=>{if(e.target.closest('#pad'))e.preventDefault()});
window.addEventListener('blur',clearAll);
window.addEventListener('pagehide',clearAll);
document.addEventListener('visibilitychange',()=>{clearAll();if(!document.hidden&&readyOnce&&(!ws||ws.readyState>1))connect('')});
window.addEventListener('resize',()=>{clearAll();draw()});
async function fullscreen(){
 setTools(false);
 try{
 if(document.fullscreenElement){await document.exitFullscreen();return}
 await document.documentElement.requestFullscreen();
 try{await screen.orientation.lock('landscape')}catch{}
 }catch{toast('Turn on auto-rotate and rotate the phone manually.')}
}
$('#turnFull').onclick=$('#full').onclick=fullscreen;
function hide(){document.activeElement?.blur();$('#overlay').hidden=true;$('#panel').replaceChildren();clearAll()}
function modal(title,body,close=hide){
 setTools(false);
 clearAll();
 $('#overlay').hidden=false;
 $('#panel').innerHTML='<div class="row"><h2>'+esc(title)+'</h2><button id="exit" class="icon" aria-label="Close">'+svg('close')+'</button></div>'+body;
 $('#exit').onclick=close;
 $('#panel').scrollTop=0;
}
$('#pause').onclick=()=>{
 if(android){
   modal(preview?'Layout preview':'Controller paused',
     '<p>'+(preview?'Try the controls and edit your layout without a PC.':'All controls released. Your game keeps running.')+'</p><div class="actions"><button id="pairAgain">'+(preview?'Connect to PC':'Disconnect')+'</button><button id="resume" class="primary">Resume</button></div>');
   $('#pairAgain').onclick=()=>{hide();unpair()};
   $('#resume').onclick=hide;
   return;
 }
 modal('Controller paused','<p>Held buttons released. Minecraft keeps running on your laptop.</p><div class="actions"><button class="primary" id="resume">Resume controls</button></div>');
 $('#resume').onclick=hide;
};
function opts(pairs,value){
 return Object.entries(pairs).map(([k,t])=>'<option value="'+esc(k)+'" '+(String(value)===k?'selected':'')+'>'+esc(t)+'</option>').join('');
}
function choice(id,title,values,val){
 return '<label>'+esc(title)+'<select id="'+id+'">'+opts(values,val)+'</select></label>';
}
function field(id,title,val,len=14){
 return '<label>'+esc(title)+'<input type="text" id="'+id+'" maxlength="'+len+'" value="'+esc(val)+'"></label>';
}
function slider(id,title,min,max,val){
 const unit=['scale','width'].includes(id)?'':'%';
 return '<label><span>'+title+' <output>'+val+unit+'</output></span><input type="range" id="'+id+'" min="'+min+'" max="'+max+'" value="'+val+'"></label>';
}
function check(id,title,value){return '<label class="check"><input type="checkbox" id="'+id+'" '+(value?'checked':'')+'>'+title+'</label>'}
function ranges(){$$('#panel input[type=range]').forEach(el=>el.oninput=()=>el.parentElement.querySelector('output').textContent=el.value+(['scale','width'].includes(el.id)?'':'%'))}
$('#tune').onclick=()=>{
 modal('Controller settings','<div class="fields">'+slider('speed','Look sensitivity',10,400,current.sensitivity)+slider('dead','Stick dead zone',5,55,current.dead)+
 check('invert','Invert vertical look',current.invert)+check('tap','Tap to click',current.tap)+check('vibe','Vibrate on short button taps',current.vibe)+check('hints','Show swipe hint',current.hints)+
 '</div><div class="actions"><button id="apply" class="primary">Save settings</button></div>');
 ranges();
 $('#apply').onclick=()=>{
   current.sensitivity=Number($('#speed').value);current.dead=Number($('#dead').value);
   for(const k of ['invert','tap','vibe','hints'])current[k]=$('#'+k).checked;
   hide();save();draw();
 };
};
function selectLayout(index){
 resetLayers();
 db.index=index;current=db.layouts[index];hide();save();draw();
}
function addProfile(p){
 if(db.layouts.length>=25){toast('Limit of 25 layouts reached.');return}
 db.layouts.push(p);selectLayout(db.layouts.length-1);
}
function layouts(){
 const profiles=db.layouts.map((p,i)=>'<option value="'+i+'" '+(i===db.index?'selected':'')+'>'+esc(p.name)+'</option>').join('');
 modal('Layouts','<div class="shortcuts"><button id="quickPad" class="primary">Mojo pad</button><button id="quickVanilla">Vanilla</button></div>'+
 '<div class="actions transfer"><button id="import">Import JSON</button><button id="export">Export JSON</button><input type="file" id="file" accept=".json,application/json" hidden></div>'+
 '<div class="fields"><label>Active layout<select id="which">'+profiles+'</select></label>'+field('layoutName','Rename',current.name,24)+'</div>'+
 '<div class="actions"><button id="copy">Duplicate</button><button id="new">New</button><button id="del" class="negative">Delete</button><button class="primary" id="rename">Save</button></div>'+
 '<p>Import StrafeLink or Mojo v3 button layouts. Exports use StrafeLink JSON.</p>');
 const quick=make=>{
   const pad=make(),i=db.layouts.findIndex(p=>p.name===pad.name);
   if(i<0)addProfile(pad);else selectLayout(i);
 };
 $('#quickPad').onclick=()=>quick(mojoPad);
 $('#quickVanilla').onclick=()=>quick(factory);
 $('#which').onchange=e=>selectLayout(Number(e.target.value));
 $('#rename').onclick=()=>{current.name=$('#layoutName').value.trim()||current.name;selectLayout(db.index)};
 $('#copy').onclick=()=>{const p=clone(current);p.name=p.name.slice(0,19)+' copy';addProfile(p)};
 $('#new').onclick=()=>{
   modal('New layout','<p>Pick a starting point. Your existing layouts are kept.</p><div class="actions"><button id="base">Vanilla</button><button id="padNew">Mojo pad</button><button id="empty">Blank</button></div>',layouts);
   $('#padNew').onclick=()=>addProfile(mojoPad());
   $('#base').onclick=()=>addProfile(factory());
   $('#empty').onclick=()=>{const p=factory();p.name='Custom';p.buttons=[];addProfile(p);startEdit()};
 };
 $('#del').onclick=()=>{
    if(db.layouts.length===1){toast('Keep at least one layout.');return}
    modal('Delete layout?','<p>Remove “'+esc(current.name)+'” from this browser?</p><div class="actions"><button id="back">Keep</button><button class="negative" id="remove">Delete</button></div>',layouts);
    $('#back').onclick=layouts;$('#remove').onclick=()=>{db.layouts.splice(db.index,1);selectLayout(0)};
 };
 $('#export').onclick=()=>{
   if(android){prompt('StrafeLink.export',JSON.stringify(current,null,2));return}
   const a=document.createElement('a'),url=URL.createObjectURL(new Blob([JSON.stringify(current,null,2)],{type:'application/json'}));
   a.href=url;a.download='StrafeLink-'+(current.name.replace(/[^a-z0-9_-]/gi,'_'))+'.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),5000);
 };
 $('#import').onclick=()=>$('#file').click();
 $('#file').onchange=async e=>{
   const f=e.target.files[0];if(!f)return;
   e.target.value='';
   try{
     if(f.size>262144)throw Error('Maximum layout size is 256 KB');
     const raw=JSON.parse(await f.text());
     const p=raw?.mControlDataList?importMojo(raw,f.name):raw;
     if(!valid(p)||JSON.stringify(p,null,2).length>32768)throw Error('Invalid layout');
     addProfile(p);
   }catch(err){toast(err instanceof SyntaxError?'Choose a JSON layout file.':String(err.message).slice(0,85))}
 };
}
$('#profile').onclick=layouts;
function startEdit(){setTools(false);resetLayers();clearAll();draft=clone(current);editing=true;draw()}
$('#edit').onclick=startEdit;
$('#cancel').onclick=()=>{clearAll();editing=false;draft=null;draw()};
$('#done').onclick=()=>{
 if(!draft.buttons.some(b=>b.key==='drawer'))for(const b of draft.buttons)if(b.inDrawer)b.inDrawer=false;
 if(!valid(draft)){toast('Check the edited buttons.');return}
 clearAll();editing=false;current=draft;draft=null;draw();toast('Layout saved');save()};
function openControl(i,newButton=false){
 const b=draft.buttons[i];
 const key=b.type==='key',stick=b.type==='stick';
 const common=slider('scale',key?'Height':'Size',key?20:stick?70:28,key?240:stick?230:92,b.size)+
   (key?slider('width','Width',20,360,b.width??b.size):'')+slider('opacity','Opacity',15,100,b.opacity);
 const optional={'':'None',...keys};
 const extra=key?'<details><summary>Extra keys and touch options</summary><div class="fields">'+
    [0,1,2].map(n=>choice('extra'+n,'Also hold '+(n+2),optional,b.also?.[n]||'')).join('')+
    check('dragLook','Drag to aim',b.look??['mouse1','mouse2'].includes(b.key))+
    check('hideable','Hide with GUI',b.hideable!==false)+check('inDrawer','Inside drawer',b.inDrawer)+
    '</div></details>':'';
 const specific=key?field('caption','Label',b.label)+choice('key','Binding',bindings,b.key)+
    choice('behavior','Press mode',{hold:'Hold',toggle:'Toggle',swipe:'Swipeable'},b.mode)+
    choice('shape','Shape',{panel:'Rectangle',tile:'Tile',round:'Circle'},b.shape)+
    '<p class="swipe-help" id="swipeHelp" hidden>Slide between swipeable buttons to switch. Sliding off releases the key.</p>'+
    choice('icon','Symbol',Object.fromEntries(symbols.map(k=>[k,k==='key'?'Key name':k==='text'?'Label only':k[0].toUpperCase()+k.slice(1)])),b.icon):
    (stick?b.dirs:b.slots).map((k,n)=>choice('slot'+n,stick?['Up','Left','Down','Right'][n]:'Slot '+(n+1),keys,k)).join('');
 const back=()=>{if(newButton)draft.buttons.splice(i,1);hide();draw()};
 modal((newButton?'Add ':'Edit ')+(key?'button':stick?'joystick':'hotbar'),'<div class="fields">'+specific+
    choice('tone','Color',Object.fromEntries(Object.keys(colors).map(c=>[c,c])),b.tone)+common+extra+
    '</div><div class="actions sticky"><button id="trash" class="negative">'+(newButton?'Cancel':'Remove')+'</button><button id="apply" class="primary">Apply</button></div>',back);
 ranges();
 let resized=false;
 if(key){
   const mode=$('#behavior');
   const refresh=()=>{
     const local=isSpecial($('#key').value);
     mode.disabled=local;
     if(local)mode.value='hold';
     $('#swipeHelp').hidden=mode.value!=='swipe';
     $('#dragLook').disabled=local||mode.value==='swipe';
     for(let n=0;n<3;n++)$('#extra'+n).disabled=local;
   };
   $('#width').onchange=$('#scale').onchange=()=>{resized=true};
   $('#key').onchange=()=>{$('#dragLook').checked=['mouse1','mouse2'].includes($('#key').value);refresh()};
   mode.onchange=refresh;refresh();
 }
 $('#trash').onclick=()=>{draft.buttons.splice(i,1);hide();draw()};
 $('#apply').onclick=()=>{
   if(key){
     const k=$('#key').value;
     const also=[...new Set([0,1,2].map(n=>$('#extra'+n).value).filter(v=>v&&v!==k))];
     if($('#inDrawer').checked&&k!=='drawer'&&!draft.buttons.some((other,j)=>j!==i&&other.key==='drawer')){
       toast('Add a drawer button first.');return;
     }
     Object.assign(b,{label:$('#caption').value.trim(),key:k,icon:$('#icon').value,shape:$('#shape').value,
       mode:isSpecial(k)?'hold':$('#behavior').value,also:isSpecial(k)?[]:also,hideable:!!$('#hideable').checked,
       inDrawer:k!=='drawer'&&k!=='gui'&&!!$('#inDrawer').checked,look:!!$('#dragLook').checked});
     if(b.width!==undefined||resized||b.shape==='panel')b.width=Number($('#width').value)||b.size;
   }else{
     const prop=stick?'dirs':'slots';b[prop]=b[prop].map((_,n)=>$('#slot'+n).value)
   }
   b.tone=$('#tone').value;b.size=Number($('#scale').value);b.opacity=Number($('#opacity').value);
   hide();draw();
 };
}
$('#add').onclick=()=>{
 if(draft.buttons.length>=45){toast('This layout has 45 controls.');return}
 modal('Add control','<p>Drag the new control into position after applying.</p><div class="actions"><button id="keyBtn">Button</button><button id="stickBtn">Joystick</button><button id="hotBtn">Hotbar</button><button id="drawerBtn">Drawer</button></div>');
 const insert=b=>{b.x=.5;b.y=.5;draft.buttons.push(b);draw();openControl(draft.buttons.length-1,true)};
 $('#drawerBtn').onclick=()=>insert(panelKey('More','drawer',380,147,68,38,'hold','Lilac'));
 $('#keyBtn').onclick=()=>insert(draft.buttons.some(b=>b.shape==='panel')?panelKey('Custom','r',380,147,62,44):button('Custom','r',.5,.5,'key','Lilac'));$('#stickBtn').onclick=()=>insert(stick());$('#hotBtn').onclick=()=>insert(hot());
};
$('#list').onclick=()=>{
 modal('All controls','<p>Choose any control, even one covered by another.</p><div class="actions">'+draft.buttons.map((b,i)=>'<button data-id="'+i+'">'+(i+1)+' · '+esc(label(b))+'</button>').join('')+'</div>');
 $$('[data-id]').forEach(el=>el.onclick=()=>openControl(Number(el.dataset.id)));
};
draw();
if(sessionStorageAvailable())connect('');
function sessionStorageAvailable(){try{return sessionStorage.getItem('strafelink-was-paired')==='1'}catch{return false}}
</script></body></html>
"""
CODES = {c: c for c in 'abcdefghijklmnopqrstuvwxyz0123456789'}
CODES.update(space='space', shift='Shift_L', ctrl='Control_L', esc='Escape',
             tab='Tab', up='Up', down='Down', left='Left', right='Right',
             f5='F5', f4='F4', f3='F3', enter='Return', backspace='BackSpace', bracketleft='bracketleft', bracketright='bracketright',
             comma='comma', period='period', minus='minus', equal='equal')
BUTTONS = {'mouse1': 1, 'mouse2': 3, 'mouse3': 2}
ALLOWED = set(CODES) | set(BUTTONS)
GUID = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11'
PRIVATE = [ipaddress.ip_network(n) for n in
           ('192.168.0.0/16', '10.0.0.0/8', '172.16.0.0/12', '127.0.0.0/8')]


GAME_NAMES = ('minecraft', 'tensura', 'neo otherworld')


class FocusedGame:
    def __init__(self, pick):
        self.target = None
        self.last_check = 0
        self.want_pick = pick

    def select(self):
        if self.want_pick:
            print('With your game running, switch to its window now. Selecting in 6 seconds...', flush=True)
            time.sleep(6)
            self.target = self.identify(self.focus())
            if not self.target:
                raise SystemExit('No Java window selected. Start Minecraft and try --pick again.')
            print('Selected the focused Java window. Restart StrafeLink if the game restarts.')

    def active(self):
        win = self.focus()
        now = time.monotonic()
        if self.target and win == self.target[0]:
            if now - self.last_check < 0.35:
                return True
            self.last_check = now
            if self.identify(win) == self.target:
                return True
            if self.want_pick:
                self.target = None
                return False
        if self.want_pick:
            return False
        if self.target:
            self.target = None
            self.last_check = 0
        if now - self.last_check >= 0.2:
            self.last_check = now
            self.target = self.identify(win)
        return bool(self.target)


# Use fixed-width fields so the Win32 ABI can also be tested on Linux.
# ULONG_PTR (dwExtraInfo) follows the Python process's pointer width.
class MouseInput(C.Structure):
    _fields_ = [('dx', C.c_int32), ('dy', C.c_int32), ('mouseData', C.c_uint32),
                ('dwFlags', C.c_uint32), ('time', C.c_uint32), ('dwExtraInfo', C.c_size_t)]


class KeyboardInput(C.Structure):
    _fields_ = [('wVk', C.c_uint16), ('wScan', C.c_uint16), ('dwFlags', C.c_uint32),
                ('time', C.c_uint32), ('dwExtraInfo', C.c_size_t)]


class InputData(C.Union):
    _fields_ = [('mi', MouseInput), ('ki', KeyboardInput)]


class WinInput(C.Structure):
    _anonymous_ = ('data',)
    _fields_ = [('type', C.c_uint32), ('data', InputData)]


# Physical key positions on a standard US keyboard (scan code set 1).
SCAN_CODES = {k: start + i for start, row in
              ((0x02, '1234567890'), (0x10, 'qwertyuiop'), (0x1e, 'asdfghjkl'),
               (0x2c, 'zxcvbnm')) for i, k in enumerate(row)}
SCAN_CODES.update(esc=0x01, minus=0x0c, equal=0x0d, tab=0x0f,
                  bracketleft=0x1a, bracketright=0x1b, ctrl=0x1d, shift=0x2a,
                  comma=0x33, period=0x34, space=0x39, f3=0x3d, f4=0x3e, f5=0x3f, enter=0x1c, backspace=0x0e,
                  up=0x48, left=0x4b, right=0x4d, down=0x50)
WIN_MOUSE = {'mouse1': (0x02, 0x04), 'mouse2': (0x08, 0x10), 'mouse3': (0x20, 0x40)}
EXTENDED = {'up', 'down', 'left', 'right'}


def windows_key(key, down):
    event = WinInput()
    if key in WIN_MOUSE:
        event.mi.dwFlags = WIN_MOUSE[key][0 if down else 1]
    else:
        event.type = 1  # INPUT_KEYBOARD
        event.ki.wScan = SCAN_CODES[key]
        # KEYEVENTF_SCANCODE, KEYEVENTF_EXTENDEDKEY, KEYEVENTF_KEYUP
        event.ki.dwFlags = 0x08 | int(key in EXTENDED) | (0 if down else 0x02)
    return event


class Win32:
    """Windows APIs loaded only when running the Windows desktop adapter."""

    def __init__(self):
        user = C.WinDLL('user32', use_last_error=True)
        kernel = C.WinDLL('kernel32', use_last_error=True)
        handle, dword, integer = C.c_void_p, C.c_uint32, C.c_int32

        def bind(dll, name, result, *args):
            fn = getattr(dll, name)
            fn.argtypes, fn.restype = list(args), result
            return fn

        self.foreground = bind(user, 'GetForegroundWindow', handle)
        self.get_pid = bind(user, 'GetWindowThreadProcessId', dword, handle, C.POINTER(dword))
        self.get_title = bind(user, 'GetWindowTextW', integer, handle, C.c_wchar_p, integer)
        self.open_process = bind(kernel, 'OpenProcess', handle, dword, integer, dword)
        self.image = bind(kernel, 'QueryFullProcessImageNameW', integer, handle, dword,
                          C.c_wchar_p, C.POINTER(dword))
        self.close_handle = bind(kernel, 'CloseHandle', integer, handle)
        self.send_input = bind(user, 'SendInput', dword, dword, C.POINTER(WinInput), integer)

    def pid(self, win):
        pid = C.c_uint32()
        if win:
            self.get_pid(win, C.byref(pid))
        return pid.value

    def is_java(self, pid):
        handle = self.open_process(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        try:
            path = C.create_unicode_buffer(32768)
            length = C.c_uint32(len(path))
            if not self.image(handle, 0, path, C.byref(length)):
                return False
            return path.value.rsplit('\\', 1)[-1].lower() in ('java.exe', 'javaw.exe')
        finally:
            self.close_handle(handle)

    def title(self, win):
        name = C.create_unicode_buffer(512)
        self.get_title(win, name, len(name))
        return name.value.lower()

    def send(self, events):
        array = (WinInput * len(events))(*events)
        return self.send_input(len(events), array, C.sizeof(WinInput))


class WindowsDesktop(FocusedGame):
    label = 'Windows'

    def __init__(self, pick, api=None):
        super().__init__(pick)
        self.api = Win32() if api is None else api
        self.pending = []
        self.pressed = set()
        self.blocked = False

    def focus(self):
        return self.api.foreground()

    def identify(self, win):
        if not win or self.blocked:
            return None
        pid = self.api.pid(win)
        if not pid or not self.api.is_java(pid):
            return None
        if self.want_pick or any(s in self.api.title(win) for s in GAME_NAMES):
            return win, pid
        return None

    def active(self):
        if self.blocked:
            return False
        return super().active()

    def key(self, key, down):
        self.pending.append((windows_key(key, down), key, down))

    def move(self, dx, dy):
        event = WinInput()
        event.mi.dx, event.mi.dy = dx, dy
        event.mi.dwFlags = 0x01  # MOUSEEVENTF_MOVE, relative coordinates
        self.pending.append((event, None, False))

    def flush(self):
        batch, self.pending = self.pending, []
        if self.blocked:
            return
        # Keep releases legal after Alt+Tab, but never start a press in a new window.
        if any(key is None or down for _, key, down in batch):
            win = self.focus()
            if not self.target or (win, self.api.pid(win)) != self.target:
                batch = [item for item in batch if item[1] and not item[2]]
        if not batch:
            return
        sent = self.api.send([item[0] for item in batch])
        for _, key, down in batch[:sent]:
            if key is not None:
                (self.pressed.add if down else self.pressed.discard)(key)
        if sent != len(batch):
            self.blocked = True
            self.close()
            print('Windows blocked input. Close StrafeLink and restart it and Minecraft '
                  'as the same normal desktop user.', flush=True)

    def close(self):
        self.pending.clear()
        if self.pressed:
            keys = sorted(self.pressed, key=lambda k: k in ('ctrl', 'shift'))
            sent = self.api.send([windows_key(k, False) for k in keys])
            self.pressed.difference_update(keys[:sent])
            if self.pressed:
                print('Key release was blocked. Tap and release these controls manually:',
                      ', '.join(sorted(self.pressed)), flush=True)


class Hint(C.Structure):
    _fields_ = [('name', C.c_void_p), ('klass', C.c_void_p)]


class X11Desktop(FocusedGame):
    """One local X connection. The phone can only send known game controls."""
    label = "Linux X11"

    def __init__(self, pick):
        if os.environ.get('XDG_SESSION_TYPE', '').lower() == 'wayland':
            raise SystemExit('StrafeLink uses X11. Log into an X11/Xorg desktop session and try again.')
        if not os.getenv('DISPLAY'):
            raise SystemExit('No X11 display. Run this in a terminal on your Linux desktop.')
        try:
            self.x = x = C.CDLL('libX11.so.6')
            self.xt = xt = C.CDLL('libXtst.so.6')
        except OSError as e:
            raise SystemExit('Missing X11 library. On Mint install libx11-6 and libxtst6.\n' + str(e))
        ptr, it, ul = C.c_void_p, C.c_int, C.c_ulong
        def bind(lib, f, ret, *args):
            fn = getattr(lib, f)
            fn.restype, fn.argtypes = ret, list(args)
        bind(x, 'XOpenDisplay', ptr, C.c_char_p)
        bind(x, 'XCloseDisplay', it, ptr)
        bind(x, 'XGetInputFocus', it, ptr, C.POINTER(ul), C.POINTER(it))
        bind(x, 'XGetClassHint', it, ptr, ul, C.POINTER(Hint))
        bind(x, 'XFetchName', it, ptr, ul, C.POINTER(ptr))
        bind(x, 'XGetWindowProperty', it, ptr, ul, ul, C.c_long, C.c_long, it, ul,
             C.POINTER(ul), C.POINTER(it), C.POINTER(ul), C.POINTER(ul), C.POINTER(ptr))
        bind(x, 'XInternAtom', ul, ptr, C.c_char_p, it)
        bind(x, 'XFree', it, ptr)
        bind(x, 'XStringToKeysym', ul, C.c_char_p)
        bind(x, 'XKeysymToKeycode', C.c_ubyte, ptr, ul)
        bind(x, 'XFlush', it, ptr)
        bind(x, 'XSync', it, ptr, it)
        self.errors = C.CFUNCTYPE(it, ptr, ptr)(lambda _display, _event: 0)
        bind(x, 'XSetErrorHandler', ptr, type(self.errors))
        bind(xt, 'XTestQueryExtension', it, ptr, *([C.POINTER(it)] * 4))
        bind(xt, 'XTestFakeKeyEvent', it, ptr, C.c_uint, it, ul)
        bind(xt, 'XTestFakeButtonEvent', it, ptr, C.c_uint, it, ul)
        bind(xt, 'XTestFakeRelativeMotionEvent', it, ptr, it, it, ul)
        self.d = x.XOpenDisplay(None)
        if not self.d:
            raise SystemExit('Cannot open DISPLAY. Start this as your desktop user, without sudo.')
        x.XSetErrorHandler(self.errors)  # A focused window can vanish between queries.
        if not xt.XTestQueryExtension(self.d, *(C.byref(it()) for _ in range(4))):
            x.XCloseDisplay(self.d)
            raise SystemExit('The X server does not support XTEST.')
        self.pid_atom = x.XInternAtom(self.d, b'_NET_WM_PID', 0)
        self.keys = {k: x.XKeysymToKeycode(self.d, x.XStringToKeysym(v.encode()))
                     for k, v in CODES.items()}
        super().__init__(pick)

    def focus(self):
        win, revert = C.c_ulong(), C.c_int()
        self.x.XGetInputFocus(self.d, C.byref(win), C.byref(revert))
        return win.value

    def pid(self, win):
        typ, count, extra = C.c_ulong(), C.c_ulong(), C.c_ulong()
        fmt, data = C.c_int(), C.c_void_p()
        rc = self.x.XGetWindowProperty(self.d, win, self.pid_atom, 0, 1, 0, 6,
             C.byref(typ), C.byref(fmt), C.byref(count), C.byref(extra), C.byref(data))
        try:
            if not rc and fmt.value == 32 and count.value and data.value:
                return C.cast(data, C.POINTER(C.c_ulong))[0]
        finally:
            if data.value:
                self.x.XFree(data)
        return 0

    def identify(self, win):
        if win <= 1:
            return None
        hint, title = Hint(), C.c_void_p()
        self.x.XGetClassHint(self.d, win, C.byref(hint))
        self.x.XFetchName(self.d, win, C.byref(title))
        def unpack(p):
            if not p:
                return ''
            result = C.string_at(p).decode(errors='replace').lower()
            self.x.XFree(p)
            return result
        cls = unpack(hint.name) + ' ' + unpack(hint.klass)
        name = unpack(title.value)
        pid = self.pid(win)
        java = False
        if pid:
            try:
                java = Path('/proc/%d/comm' % pid).read_text().strip().lower() in ('java', 'javaw')
                if not java:
                    java = Path(os.readlink('/proc/%d/exe' % pid)).name in ('java', 'javaw')
            except OSError:
                pass
        named = any(s in name for s in GAME_NAMES)
        game_class = 'minecraft' in cls and 'launcher' not in cls
        generic = any(s in cls for s in ('glfw', 'lwjgl', 'java'))
        if (self.want_pick and java) or (not self.want_pick and
                ((game_class and (java or not pid)) or (named and (java or (generic and not pid))))):
            return win, pid
        return None

    def key(self, key, down):
        if key in BUTTONS:
            self.xt.XTestFakeButtonEvent(self.d, BUTTONS[key], int(down), 0)
        elif self.keys[key]:
            self.xt.XTestFakeKeyEvent(self.d, self.keys[key], int(down), 0)

    def move(self, dx, dy):
        self.xt.XTestFakeRelativeMotionEvent(self.d, dx, dy, 0)

    def flush(self):
        self.x.XFlush(self.d)

    def close(self):
        self.x.XSync(self.d, 0)
        self.x.XCloseDisplay(self.d)


class Demo:
    label = "Demo"
    def select(self): pass
    def active(self): return True
    def key(self, key, down): pass
    def move(self, dx, dy): pass
    def flush(self): pass
    def close(self): pass


def encode_frame(data, op=1):
    length = len(data)
    return bytes([128 | op]) + (bytes([length]) if length < 126 else
            b'\x7e' + struct.pack('!H', length)) + data


async def frame(reader):
    a, b = await reader.readexactly(2)
    if a not in (129, 136, 137, 138) or not b & 128:
        raise ValueError()
    size = b & 127
    if size == 127 or (a != 129 and size >= 126):
        raise ValueError()
    if size == 126:
        size = struct.unpack('!H', await reader.readexactly(2))[0]
        if not 126 <= size <= 1024:
            raise ValueError()
    mask = await reader.readexactly(4)
    raw = await reader.readexactly(size)
    if size:
        full_mask = (mask * ((size + 3) // 4))[:size]
        data = (int.from_bytes(raw, 'big') ^ int.from_bytes(full_mask, 'big')).to_bytes(size, 'big')
    else:
        data = b''
    return a & 15, data


def send(writer, **data):
    writer.write(encode_frame(json.dumps(data, separators=(',', ':')).encode()))


class Bridge:
    def __init__(self, device, host, demo=False):
        self.dev, self.host, self.demo = device, host, demo
        self.pin = '%06d' % secrets.randbelow(1000000)
        self.session = None
        self.failures = 0
        self.next_try = 0
        self.peer = None
        self.held = set()
        self.ready = False
        self.epoch = 0
        self.last_input = self.last_update = self.last_status = 0
        self.connections = 0

    def apply(self, keys, dx=0, dy=0):
        # Sprint + game menu would otherwise open the Windows Start menu.
        if 'esc' in keys and 'ctrl' in keys:
            keys = keys - {'ctrl'}
        for k in sorted(self.held - keys, key=lambda k: k in ('ctrl', 'shift')):
            self.dev.key(k, False)
        for k in sorted(keys - self.held, key=lambda k: k not in ('ctrl', 'shift')):
            self.dev.key(k, True)
        if dx or dy:
            self.dev.move(dx, dy)
        if self.held != keys or dx or dy:
            self.dev.flush()
        self.held = keys

    def disconnect(self):
        self.apply(set())
        self.ready = False
        self.last_status = 0
        self.epoch += 1
        old, self.peer = self.peer, None
        if old:
            old.close()

    def status(self, force=False):
        if not self.peer:
            return False
        now = time.monotonic()
        active = self.dev.active()
        self.last_status = now
        if active != self.ready or (self.held and now - self.last_input > 0.65):
            self.apply(set())
            self.epoch += 1
            self.ready = active
            force = True
        if force or now - self.last_update > 1:
            send(self.peer, state='demo' if self.demo else ('live' if self.ready else 'wait'),
                 epoch=self.epoch)
            self.last_update = now
            return True
        return False

    async def watch(self):
        while True:
            await asyncio.sleep(0.045)
            if self.peer:
                try:
                    self.status()
                    if time.monotonic() - self.last_input > 5:
                        self.disconnect()
                except (ConnectionError, OSError):
                    self.disconnect()

    def authorize(self, msg):
        sid = msg.get('session')
        if not isinstance(sid, str) or not re.fullmatch('[0-9a-f]{48}', sid):
            return 'pair'
        if self.session:
            return '' if secrets.compare_digest(sid, self.session) else 'taken'
        if not msg.get('pin'):
            return 'pair'
        now = time.monotonic()
        if now < self.next_try:
            return 'slow'
        val = msg['pin']
        if not isinstance(val, str) or not re.fullmatch('[0-9]{6}', val) or not secrets.compare_digest(val, self.pin):
            self.failures += 1
            if self.failures >= 5:
                self.next_try = now + 30
                self.failures = 0
                return 'slow'
            return 'wrong'
        self.session = sid
        self.pin = None
        print('Phone paired. Switch to Minecraft to enable controls.', flush=True)
        return ''

    def process(self, msg):
        keys = msg.get('k')
        dx, dy = msg.get('x'), msg.get('y')
        if (not isinstance(keys, list) or len(keys) > 14 or
            any(not isinstance(k, str) or k not in ALLOWED for k in keys) or
            any(type(v) is not int or abs(v) > 512 for v in (dx, dy))):
            raise ValueError()
        key_set = set(keys)
        now = time.monotonic()
        wrote = False
        if not self.ready or key_set != self.held or now - self.last_status >= 0.03:
            wrote = self.status()
        self.last_input = now
        if self.ready and type(msg.get('e')) is int and msg['e'] == self.epoch:
            self.apply(key_set, dx, dy)
        return wrote

    async def socket(self, reader, writer):
        start = time.monotonic()
        count = 0
        while True:
            op, payload = await asyncio.wait_for(frame(reader), 6 if writer is self.peer else 10)
            now = time.monotonic()
            if now - start >= 1:
                count, start = 0, now
            count += 1
            if count > 240:
                return
            if op == 8:
                writer.write(encode_frame(b'', 8))
                await writer.drain()
                return
            if op == 9:
                writer.write(encode_frame(payload, 10))
                await writer.drain()
                continue
            if op == 10:
                continue
            msg = json.loads(payload.decode('utf-8'))
            if not isinstance(msg, dict):
                return
            if writer is not self.peer:
                if writer.is_closing():
                    return
                error = self.authorize(msg)
                if error:
                    send(writer, error=error)
                    return
                self.disconnect()
                self.peer = writer
                self.last_input = now
                self.status(True)
                await writer.drain()
            elif self.process(msg):
                await writer.drain()

    async def handle(self, reader, writer):
        self.connections += 1
        try:
            ip = ipaddress.ip_address(writer.get_extra_info('peername')[0])
            if self.connections > 16 or not any(ip in net for net in PRIVATE):
                return
            headers = await asyncio.wait_for(reader.readuntil(b'\r\n\r\n'), 4)
            first, *fields = headers[:-4].decode('latin-1').split('\r\n')
            h = {}
            for field in fields:
                key, val = field.split(':', 1)
                key = key.lower()
                if key in h and key in ('origin', 'host', 'sec-websocket-key'):
                    return
                h[key] = val.strip()
            if h.get('host') != self.host:
                return
            if first == 'GET / HTTP/1.1':
                content = PAGE.encode('utf-8')
                writer.write(('HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\n'
                  'Content-Length: %d\r\nConnection: close\r\nCache-Control: no-store\r\n'
                  'X-Content-Type-Options: nosniff\r\nReferrer-Policy: no-referrer\r\n'
                  "Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; "
                  "script-src 'unsafe-inline'; connect-src ws://%s; img-src data:; "
                  "frame-ancestors 'none'; base-uri 'none'; form-action 'none'\r\n\r\n"
                  % (len(content), self.host)).encode() + content)
            elif (((first == 'GET /pad HTTP/1.1' and h.get('origin') == 'http://' + self.host)
                   or (first == 'GET /android HTTP/1.1' and h.get('origin') == 'http://127.0.0.1:8765'))
                  and h.get('upgrade', '').lower() == 'websocket'
                  and h.get('sec-websocket-version') == '13'
                  and 'upgrade' in h.get('connection', '').lower()):
                key = h['sec-websocket-key']
                if len(base64.b64decode(key, validate=True)) != 16:
                    return
                accept = base64.b64encode(hashlib.sha1((key + GUID).encode('ascii')).digest())
                sock = writer.get_extra_info('socket')
                if sock is not None:
                    try:
                        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    except OSError:
                        pass
                writer.write(b'HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\n'
                             b'Connection: Upgrade\r\nSec-WebSocket-Accept: ' + accept + b'\r\n\r\n')
                await writer.drain()
                await self.socket(reader, writer)
            else:
                writer.write(b'HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
            await writer.drain()
        except (asyncio.IncompleteReadError, asyncio.LimitOverrunError, asyncio.TimeoutError,
                OSError, ValueError, RecursionError, KeyError, binascii.Error):
            pass
        finally:
            self.connections -= 1
            if writer is self.peer:
                self.disconnect()
            writer.close()


def address():
    # The OS selects a route. No packets need to be sent.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect(('192.0.2.1', 9))
            return probe.getsockname()[0]
        except OSError:
            raise SystemExit('No default network. Use --bind followed by the laptop Wi-Fi IPv4 address.')


async def run(args, ip, desktop):
    b = Bridge(desktop, '%s:%d' % (ip, args.port), args.demo)
    server = await asyncio.start_server(b.handle, ip, args.port, limit=8192, backlog=12)
    print('\nStrafeLink  |  ' + ('DEMO - no key or mouse events' if args.demo else 'Minecraft Java / ' + desktop.label))
    print('Use only on trusted networks or USB. The local connection is unencrypted.')
    print('Android app address  %s' % b.host)
    print('Or open in browser   http://%s/' % b.host)
    print('One-time code        %s' % b.pin)
    print('Keep this open. Ctrl+C stops. Restart to pair a new tab.\n', flush=True)
    loop = asyncio.get_running_loop()
    task = asyncio.current_task()
    # Windows event loops do not support add_signal_handler or Unix SIGHUP.
    signals = [signal.SIGINT, signal.SIGTERM]
    if hasattr(signal, 'SIGHUP'):
        signals.append(signal.SIGHUP)
    if hasattr(signal, 'SIGBREAK'):
        signals.append(signal.SIGBREAK)
    old_handlers = {}

    def request_stop(signum, frame):
        loop.call_soon_threadsafe(task.cancel)

    for sig in signals:
        old_handlers[sig] = signal.signal(sig, request_stop)
    try:
        async with server:
            await b.watch()
    except asyncio.CancelledError:
        print('StrafeLink stopped.')
    finally:
        b.disconnect()
        for sig, handler in old_handlers.items():
            signal.signal(sig, handler)


def desktop_for(pick, demo):
    if demo:
        return Demo()
    if sys.platform == 'win32':
        return WindowsDesktop(pick)
    if sys.platform.startswith('linux'):
        return X11Desktop(pick)
    raise SystemExit('StrafeLink supports Windows and Linux X11. Use --demo for a preview.')


class USB:
    """An opt-in ADB reverse tunnel for a single, already authorized USB phone."""

    def __init__(self, port):
        self.endpoint = 'tcp:%d' % port
        self.tool = shutil.which('adb')
        if not self.tool:
            raise SystemExit('Direct USB needs Android Platform Tools (adb) on PATH. '
                             'Alternatively enable USB tethering and run without --usb.')

    def adb(self, *args):
        return subprocess.run([self.tool, '-d', 'reverse', *args], capture_output=True,
                              timeout=12, check=True, text=True)

    def start(self):
        try:
            self.adb('--no-rebind', self.endpoint, self.endpoint)
        except (OSError, subprocess.SubprocessError) as exc:
            raise SystemExit('Direct USB setup failed. Connect one authorized USB phone, '
                             'check adb devices or try a different --port.\n' +
                             str(getattr(exc, 'stderr', '') or exc).strip())

    def stop(self):
        try:
            self.adb('--remove', self.endpoint)
        except (OSError, subprocess.SubprocessError):
            print('USB tunnel unavailable for cleanup. Disconnect your USB cable.')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    transport = p.add_mutually_exclusive_group()
    transport.add_argument('--usb', action='store_true', help='direct cable via authorized Android Platform Tools')
    transport.add_argument('--bind', metavar='IP', help='private IPv4 address on the laptop, e.g. 192.168.1.7')
    p.add_argument('--port', type=int, default=8765, help='local port from 1024 to 65535 (default 8765)')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--pick', action='store_true', help='select a custom-titled Java window after 6 seconds')
    mode.add_argument('--demo', action='store_true', help='preview controls with no PC input')
    args = p.parse_args()
    ip = '127.0.0.1' if args.usb else (args.bind or address())
    try:
        addr = ipaddress.IPv4Address(ip)
    except ValueError:
        p.error('Use an IPv4 address, e.g. --bind 192.168.1.7')
    if not any(addr in net for net in PRIVATE) or not 1024 <= args.port <= 65535:
        p.error('Use a private Wi-Fi IP (--bind) and a port from 1024 to 65535.')
    usb = USB(args.port) if args.usb else None
    desktop = desktop_for(args.pick, args.demo)
    try:
        desktop.select()
        if usb:
            usb.start()
        try:
            asyncio.run(run(args, ip, desktop))
        finally:
            if usb:
                usb.stop()
    except KeyboardInterrupt:
        print('\nStrafeLink stopped.')
    except OSError as e:
        raise SystemExit('Could not open the local connection: %s. Check --bind and --port.' % e)
    finally:
        desktop.close()


if __name__ == '__main__':
    main()
