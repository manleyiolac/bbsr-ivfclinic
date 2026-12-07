#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py - Bhubaneswar IVF & Fertility Clinic Index
Deploy-Once, Edge-Inject Forever static generator.

Uses ONLY Python built-ins: csv, json, os, html, re, hashlib, random,
urllib.request (+ urllib.error), datetime.

Usage:   python3 build.py
Input:   data.csv  (slug,service,locality,city,pincode,landmark,price_range,
                    turnaround,phone,whatsapp,faq_q,faq_a)
Output:  dist/   (publish directory for Netlify)
Env:     NO_PING=1  -> skip the IndexNow ping
"""

import csv
import json
import os
import html
import re
import hashlib
import random
import urllib.request
import urllib.error
import datetime

# ----------------------------------------------------------------------------
# LOCKED CONFIG
# ----------------------------------------------------------------------------
BASE = "https://bbsr-ivfclinic.netlify.app"
SITE_NAME = ("Bhubaneswar IVF & Fertility Clinic Index \u2013 Verified Doctors, "
             "IUI/IVF Costs & Maternity Care")
SITE_SHORT = "Bhubaneswar IVF & Fertility Clinic Index"
INDEXNOW_KEY = "7eb957f3545445daae0adcbab99f28df"
INDEXNOW_KEY_LOCATION = BASE + "/" + INDEXNOW_KEY + ".txt"
EMPIRE_WA = "919876543210"
VIP_COUPON = "VIP500IVF"
VIP_OFFER = "\u20b9500 off first consult + Free AMH report"
OUT = "dist"
CSV_FILE = "data.csv"
CHUNK = 4000
GEO_CONTEXT = {"@type": "City", "name": "Bhubaneswar"}

SISTER_PORTALS = [
    "bbsr-property", "bbsr-homefix", "bbsr-dentalcare", "bbsr-pgfinder",
    "bbsr-packers", "bbsr-interiors", "bbsr-borewell", "bbsr-studyabroad",
    "bbsr-logistics", "bbsr-legalca", "bbsr-fitness", "bbsr-catering",
    "bbsr-security", "bbsr-petcare", "bbsr-tuition", "bbsr-photography",
    "bbsr-driving", "bbsr-eventplanner", "bbsr-travel",
]

TODAY = datetime.date.today()
TODAY_ISO = TODAY.isoformat()
TODAY_PRETTY = TODAY.strftime("%d %B %Y").lstrip("0")
MONTH_YEAR = TODAY.strftime("%B %Y")
BUILD_ID = hashlib.sha1((TODAY_ISO + BASE).encode("utf-8")).hexdigest()[:10]


# ----------------------------------------------------------------------------
# HELPERS
# ----------------------------------------------------------------------------
def esc(s):
    return html.escape(str(s), quote=True)


def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", str(s).lower())
    return s.strip("-")


def fnv32(s):
    """Identical to the FNV-1a used in the browser JS (ASCII input)."""
    h = 2166136261
    for ch in s:
        h ^= ord(ch)
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def daily_counters(slug, iso):
    h = fnv32(slug + iso)
    return 2 + (h % 3), 7 + ((h // 7) % 12)


def inr(n):
    s = str(int(n))
    if len(s) <= 3:
        return "\u20b9" + s
    last3, rest = s[-3:], s[:-3]
    parts = []
    while len(rest) > 2:
        parts.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        parts.insert(0, rest)
    return "\u20b9" + ",".join(parts + [last3])


def agent_markup(price_range):
    nums = []
    for m in re.findall(r"\d[\d,]*", price_range or ""):
        try:
            nums.append(int(m.replace(",", "")))
        except ValueError:
            pass
    nums = [n for n in nums if n >= 1000]
    if not nums:
        return None
    hi = max(nums)
    return inr(int(round(hi * 1.3 / 1000.0)) * 1000)


def to_wa_number(raw, fallback=EMPIRE_WA):
    d = re.sub(r"\D", "", raw or "")
    if len(d) == 10:
        d = "91" + d
    if len(d) < 11:
        return fallback
    return d


def write(path, text):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def url_home():
    return BASE + "/"


def url_area(a):
    return BASE + "/area/" + a + "/"


def url_pin(p):
    return BASE + "/pincode/" + p + "/"


def url_page(s):
    return BASE + "/" + s + "/"


# ----------------------------------------------------------------------------
# CSS / JS (plain strings, NOT f-strings, so braces are safe)
# ----------------------------------------------------------------------------
CSS = """
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;color:#0f172a;background:#f8fafc;padding-bottom:74px}
a{color:#166534}img{max-width:100%}
.wrap{max-width:860px;margin:0 auto;padding:0 14px}
header.top{background:#fff;border-bottom:1px solid #e2e8f0;position:sticky;top:0;z-index:20}
header.top .wrap{display:flex;justify-content:space-between;align-items:center;padding:10px 14px}
header.top a.brand{font-weight:800;color:#0f172a;text-decoration:none;font-size:15px}
header.top a.mini{background:#16a34a;color:#fff;text-decoration:none;font-weight:700;padding:8px 12px;border-radius:8px;font-size:14px}
.fresh{background:#ecfdf5;border:1px solid #bbf7d0;color:#14532d;border-radius:10px;padding:8px 12px;margin:12px 0;font-size:14px;font-weight:600}
.crumbs{font-size:13px;color:#475569;margin:10px 0}.crumbs a{color:#475569}
h1{font-size:26px;line-height:1.2;margin:8px 0 10px;font-weight:800}
h2{font-size:20px;margin:26px 0 10px;line-height:1.25}
.answer{background:#fff;border-left:5px solid #16a34a;border-radius:8px;padding:12px 14px;box-shadow:0 1px 3px rgba(0,0,0,.08);font-size:17px;font-weight:500}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.chip{background:#fff;border:1px solid #e2e8f0;border-radius:999px;padding:5px 12px;font-size:13px}
.chip b{color:#16a34a}
.magnet{background:linear-gradient(135deg,#fff7ed,#fef2f2);border:2px solid #f97316;border-radius:14px;padding:14px;margin:14px 0}
.magnet .warn{color:#b91c1c;font-weight:800;margin:0 0 6px;font-size:15px}
.magnet h2{margin:4px 0 8px;font-size:19px}
.magnet ul{padding-left:20px;margin:8px 0}
.sponsor{background:#f0fdf4;border:2px solid #16a34a;border-radius:14px;padding:14px;margin:14px 0}
.cta{display:block;text-align:center;background:#16a34a;color:#fff!important;font-weight:800;text-decoration:none;padding:14px;border-radius:12px;font-size:17px;margin:10px 0;box-shadow:0 3px 0 #166534}
.cta.alt{background:#0f172a;box-shadow:0 3px 0 #000}
.price{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:14px;margin:14px 0}
.price .row{display:flex;justify-content:space-between;gap:10px;padding:6px 0;border-bottom:1px dashed #e2e8f0}
.price .row:last-child{border:0}
.strike{text-decoration:line-through;color:#dc2626;font-weight:600}
.good{color:#16a34a;font-weight:800}
.builder{background:#fff;border:2px solid #dc2626;border-radius:14px;padding:14px;margin:18px 0}
.builder h2{margin-top:0;color:#b91c1c}
.step{font-weight:700;margin:8px 0 6px}
.opts{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.opts button{padding:12px 8px;border:2px solid #cbd5e1;background:#fff;border-radius:10px;font-size:15px;font-weight:600;cursor:pointer}
.opts button.on{border-color:#16a34a;background:#dcfce7;color:#14532d}
.vip{background:#111827;color:#fff;border-radius:14px;padding:14px;margin:18px 0}
.vip h2{color:#fde047;margin-top:0}
.vip .code{background:#fde047;color:#111827;font-weight:900;font-size:22px;text-align:center;padding:10px;border-radius:10px;letter-spacing:2px;margin-top:8px}
.vip button{width:100%;padding:13px;border:0;border-radius:10px;background:#16a34a;color:#fff;font-weight:800;font-size:16px;cursor:pointer}
table{width:100%;border-collapse:collapse;background:#fff;font-size:14px}
th,td{border:1px solid #e2e8f0;padding:9px;text-align:left;vertical-align:top}
th{background:#f1f5f9}
.tw{overflow-x:auto}
ul.check{list-style:none;padding:0}
ul.check li{background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:10px 12px;margin:8px 0}
ul.check li:before{content:"\\2705  "}
details{background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:10px 12px;margin:8px 0}
summary{font-weight:700;cursor:pointer}
.grid{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:1fr 1fr;gap:8px}
.grid a{display:block;background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:10px;text-decoration:none;font-size:14px;color:#0f172a}
.grid a:hover{border-color:#16a34a}
.mesh{display:grid;grid-template-columns:1fr;gap:8px;padding:0;list-style:none}
.mesh a{display:block;background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:10px;text-decoration:none}
footer{background:#0f172a;color:#cbd5e1;margin-top:30px;padding:22px 0;font-size:13px}
footer a{color:#86efac;margin-right:10px;white-space:nowrap;display:inline-block;margin-bottom:6px}
.sticky{position:fixed;left:0;right:0;bottom:0;z-index:30;display:flex;gap:8px;padding:8px;background:#fff;border-top:1px solid #cbd5e1}
.sticky a{flex:1;text-align:center;padding:13px 6px;border-radius:10px;color:#fff;font-weight:800;text-decoration:none;font-size:16px}
.sticky .call{background:#0f172a}.sticky .wa{background:#16a34a}
@media(min-width:700px){.grid{grid-template-columns:repeat(3,1fr)}.mesh{grid-template-columns:repeat(2,1fr)}h1{font-size:32px}}
""".strip()

JS = r"""
(function(){
"use strict";
var B=document.body;
function all(s){return Array.prototype.slice.call(document.querySelectorAll(s));}
function fnv(s){var h=2166136261;for(var i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)>>>0;}return h>>>0;}
var MN=["January","February","March","April","May","June","July","August","September","October","November","December"];
var d=new Date();
var iso=d.getFullYear()+"-"+("0"+(d.getMonth()+1)).slice(-2)+"-"+("0"+d.getDate()).slice(-2);
var pretty=d.getDate()+" "+MN[d.getMonth()]+" "+d.getFullYear();
var mon=MN[d.getMonth()]+" "+d.getFullYear();
var slug=B.getAttribute("data-slug")||"home";
var h=fnv(slug+iso);
var slots=2+(h%3);
var pts=7+(Math.floor(h/7)%12);

/* 1) Everyday live freshness */
all(".js-today").forEach(function(e){e.textContent=pretty;});
all(".js-month").forEach(function(e){e.textContent=mon;});
all(".js-slots").forEach(function(e){e.textContent=slots;});
all(".js-patients").forEach(function(e){e.textContent=pts;});
all("time.js-date").forEach(function(e){e.setAttribute("datetime",iso);});

/* 3) JSON-LD dateModified -> today */
function walk(o){
  if(Array.isArray(o)){o.forEach(walk);return;}
  if(o&&typeof o==="object"){
    if(Object.prototype.hasOwnProperty.call(o,"dateModified")){o.dateModified=iso;}
    Object.keys(o).forEach(function(k){walk(o[k]);});
  }
}
all('script[type="application/ld+json"]').forEach(function(s){
  try{var j=JSON.parse(s.textContent);walk(j);s.textContent=JSON.stringify(j);}catch(e){}
});

/* Lead engine */
var lead={budget:"",slot:""};
window.EMPIRE_ACTIVE_WA=window.EMPIRE_ACTIVE_WA||B.getAttribute("data-default-wa")||"919876543210";
window.EMPIRE_ACTIVE_PHONE=window.EMPIRE_ACTIVE_PHONE||B.getAttribute("data-default-phone")||window.EMPIRE_ACTIVE_WA;
window.EMPIRE_COUPON=window.EMPIRE_COUPON||"";
function digits(x,def){var v=String(x||"").replace(/\D/g,"");if(v.length===10)v="91"+v;return v.length>=11?v:def;}
window.updateLead=function(){
  var svc=B.getAttribute("data-service")||"IVF";
  var loc=B.getAttribute("data-locality")||"Bhubaneswar";
  var pin=B.getAttribute("data-pincode")||"";
  var coupon=window.EMPIRE_COUPON||"Not unlocked";
  var msg="\uD83D\uDD25 NEW PRIORITY IVF PATIENT \u2014 "+svc+" in "+loc+" (PIN "+pin+") \u2014 Budget: "+(lead.budget||"Not selected")+" \u2014 Timeline: "+(lead.slot||"Not selected")+" \u2014 Coupon: "+coupon+" \u2014 Please share doctor list + cost sheet.";
  var wa=digits(window.EMPIRE_ACTIVE_WA,"919876543210");
  var ph=digits(window.EMPIRE_ACTIVE_PHONE,wa);
  all("a.wa-link").forEach(function(a){a.setAttribute("href","https://wa.me/"+wa+"?text="+encodeURIComponent(msg));});
  all("a.tel-link").forEach(function(a){a.setAttribute("href","tel:+"+ph);});
  return msg;
};

/* 2-step micro-commitment builder */
all("#bud button").forEach(function(b){
  b.addEventListener("click",function(){
    all("#bud button").forEach(function(x){x.classList.remove("on");});
    b.classList.add("on");lead.budget=b.getAttribute("data-v");
    var s2=document.getElementById("step2");if(s2){s2.hidden=false;}
    window.updateLead();
  });
});
all("#slotopts button").forEach(function(b){
  b.addEventListener("click",function(){
    all("#slotopts button").forEach(function(x){x.classList.remove("on");});
    b.classList.add("on");lead.slot=b.getAttribute("data-v");
    var c=document.getElementById("leadcta");if(c){c.hidden=false;}
    window.updateLead();
  });
});

/* Viral reward-locked sharing */
var sb=document.getElementById("shareBtn");
if(sb){
  sb.addEventListener("click",function(){
    var txt="Bhubaneswar \u092E\u0947\u0902 IVF/IUI \u0915\u093E \u0938\u0939\u0940 \u0916\u0930\u094D\u091A \u091C\u093E\u0928\u093F\u090F \u2014 \u090F\u091C\u0947\u0902\u091F \u092E\u093E\u0930\u094D\u0915\u0905\u092A \u0938\u0947 \u092C\u091A\u093F\u090F: "+location.href;
    window.open("https://wa.me/?text="+encodeURIComponent(txt),"_blank");
    sb.disabled=true;sb.textContent="\u23F3 \u0915\u0942\u092A\u0928 \u0905\u0928\u0932\u0949\u0915 \u0939\u094B \u0930\u0939\u093E \u0939\u0948...";
    setTimeout(function(){
      window.EMPIRE_COUPON=window.EMPIRE_UNLOCK_CODE||"VIP500IVF";
      var c=document.getElementById("vipcode");if(c){c.hidden=false;c.querySelector(".code").textContent=window.EMPIRE_COUPON;}
      var l=document.getElementById("viplock");if(l){l.textContent="\uD83D\uDD13 VIP \u0915\u0942\u092A\u0928 \u0905\u0928\u0932\u0949\u0915 \u0939\u094B \u0917\u092F\u093E!";}
      sb.style.display="none";
      window.updateLead();
    },2500);
  });
}
window.updateLead();
})();
""".strip()


# ----------------------------------------------------------------------------
# SHARED HTML BLOCKS
# ----------------------------------------------------------------------------
def json_ld(graph):
    data = {"@context": "https://schema.org", "@graph": graph}
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def shell(title, desc, canon, graph, body_attrs, inner):
    attrs = " ".join('%s="%s"' % (k, esc(v)) for k, v in body_attrs.items())
    t = esc(title)
    d = esc(desc)
    return (
        "<!DOCTYPE html>\n<html lang=\"en-IN\">\n<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
        "<title>" + t + "</title>\n"
        "<meta name=\"description\" content=\"" + d + "\">\n"
        "<meta name=\"robots\" content=\"index, follow, max-image-preview:large, max-snippet:-1\">\n"
        "<meta name=\"theme-color\" content=\"#16a34a\">\n"
        "<meta name=\"generator\" content=\"build.py " + BUILD_ID + "\">\n"
        "<link rel=\"canonical\" href=\"" + esc(canon) + "\">\n"
        "<meta property=\"og:type\" content=\"website\">\n"
        "<meta property=\"og:site_name\" content=\"" + esc(SITE_SHORT) + "\">\n"
        "<meta property=\"og:title\" content=\"" + t + "\">\n"
        "<meta property=\"og:description\" content=\"" + d + "\">\n"
        "<meta property=\"og:url\" content=\"" + esc(canon) + "\">\n"
        "<meta property=\"og:locale\" content=\"en_IN\">\n"
        "<meta name=\"twitter:card\" content=\"summary\">\n"
        "<meta name=\"twitter:title\" content=\"" + t + "\">\n"
        "<meta name=\"twitter:description\" content=\"" + d + "\">\n"
        "<style>" + CSS + "</style>\n"
        "<script type=\"application/ld+json\">" + json_ld(graph) + "</script>\n"
        "</head>\n<body " + attrs + ">\n"
        + inner +
        "\n<script>" + JS + "</script>\n</body>\n</html>\n"
    )


def header_html():
    return (
        "<header class=\"top\"><div class=\"wrap\">"
        "<a class=\"brand\" href=\"/\">\U0001F3E5 " + esc(SITE_SHORT) + "</a>"
        "<a class=\"mini wa-link\" href=\"https://wa.me/" + EMPIRE_WA + "\" rel=\"nofollow noopener\">WhatsApp</a>"
        "</div></header>"
    )


def fresh_bar(slug, area_label=None):
    slots, pts = daily_counters(slug, TODAY_ISO)
    line2 = ""
    if area_label:
        line2 = ("<br>\U0001F465 <b class=\"js-patients\">%d</b> patients in %s checked IVF costs today"
                 % (pts, esc(area_label)))
    return (
        "<div class=\"fresh\">\u2705 Updated: <span class=\"js-today\">" + esc(TODAY_PRETTY) + "</span>"
        " \u00b7 IVF Cost Guide for <span class=\"js-month\">" + esc(MONTH_YEAR) + "</span>"
        "<br>\U0001F7E2 Free First-Consult Slots Open Today: <b class=\"js-slots\">%d</b>" % slots
        + line2 + "</div>"
    )


def breadcrumbs_html(items):
    out = []
    for i, (name, url) in enumerate(items):
        if i == len(items) - 1:
            out.append("<span>" + esc(name) + "</span>")
        else:
            out.append("<a href=\"" + esc(url.replace(BASE, "") or "/") + "\">" + esc(name) + "</a>")
    return "<nav class=\"crumbs\" aria-label=\"Breadcrumb\">" + " \u203a ".join(out) + "</nav>"


def breadcrumb_schema(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u}
            for i, (n, u) in enumerate(items)
        ],
    }


def faq_schema(faqs, canon):
    return {
        "@type": "FAQPage",
        "@id": canon + "#faq",
        "url": canon,
        "dateModified": TODAY_ISO,
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faqs
        ],
    }


def faq_html(faqs):
    out = ["<h2>Frequently Asked Questions</h2>"]
    for q, a in faqs:
        out.append("<details><summary>" + esc(q) + "</summary><p>" + esc(a) + "</p></details>")
    return "\n".join(out)


def magnet_slot(locality, pincode, listing_count):
    loc_u = esc(locality.upper())
    msg = ("Hello! I run an IVF/fertility clinic and want the exclusive sponsor spot for %s (PIN %s) "
           "on bbsr-ivfclinic.netlify.app. Please share details." % (locality, pincode))
    link = "https://wa.me/" + EMPIRE_WA + "?text=" + urllib.request.quote(msg)
    return (
        "<div id=\"empire-sponsor-slot\"><div class=\"magnet\">"
        "<p class=\"warn\">\u26A0\uFE0F ONLY 1 EXCLUSIVE SPOT LEFT FOR " + loc_u + "</p>"
        "<h2>\U0001F3E5 IVF Clinic / Doctor? \u0905\u092A\u0928\u0947 \u0907\u0932\u093E\u0915\u0947 \u0915\u0947 \u0928\u0902\u092C\u0930-1 \u0935\u093F\u091C\u093C\u093F\u092C\u0932 \u092C\u0928\u093F\u090F</h2>"
        "<p>\U0001F525 <b class=\"js-patients\">12</b> patient cost-inquiries in " + esc(locality)
        + " today \u2014 competitors are asking for this spot.</p>"
        "<ul>"
        "<li>\u2705 Exclusive listing for " + esc(locality) + " (PIN " + esc(pincode) + ") \u2014 no rival clinic on this page</li>"
        "<li>\u2705 Pre-qualified WhatsApp leads: treatment + budget + timeline already filled</li>"
        "<li>\u2705 Your clinic shown across <b>" + str(listing_count) + "</b> related pages</li>"
        "<li>\u2705 \u090F\u091C\u0947\u0902\u091F \u0915\u092E\u0940\u0936\u0928 \u0928\u0939\u0940\u0902 \u2014 \u0938\u0940\u0927\u0947 \u092E\u0930\u0940\u091C\u093C \u0906\u092A\u0915\u0947 WhatsApp \u092A\u0930</li>"
        "<li>\U0001F381 Bonus: set-up of your listing free this week</li>"
        "</ul>"
        "<a class=\"cta\" href=\"" + esc(link) + "\" rel=\"nofollow noopener\">\U0001F4AC Claim This Spot on WhatsApp \u2192</a>"
        "</div></div>"
    )


def builder_html():
    return (
        "<section class=\"builder\" id=\"builder\">"
        "<h2>\U0001F525 Get Your Appointment &amp; Cost Sheet</h2>"
        "<p class=\"step\">Step 1 of 2 \u2014 Budget per cycle</p>"
        "<div class=\"opts\" id=\"bud\">"
        "<button type=\"button\" data-v=\"Under \u20b980K\">Under \u20b980K</button>"
        "<button type=\"button\" data-v=\"\u20b980K\u2013\u20b91.5L\">\u20b980K\u2013\u20b91.5L</button>"
        "<button type=\"button\" data-v=\"\u20b91.5L\u2013\u20b93L\">\u20b91.5L\u2013\u20b93L</button>"
        "<button type=\"button\" data-v=\"\u20b93L+\">\u20b93L+</button>"
        "</div>"
        "<div id=\"step2\" hidden>"
        "<p class=\"step\">Step 2 of 2 \u2014 Appointment timeline</p>"
        "<div class=\"opts\" id=\"slotopts\">"
        "<button type=\"button\" data-v=\"Today\">Today</button>"
        "<button type=\"button\" data-v=\"This Week\">This Week</button>"
        "<button type=\"button\" data-v=\"This Month\">This Month</button>"
        "</div></div>"
        "<a class=\"cta wa-link\" id=\"leadcta\" hidden href=\"https://wa.me/" + EMPIRE_WA + "\" rel=\"nofollow noopener\">"
        "\U0001F4F2 Send on WhatsApp \u2014 Get Doctor List + Cost Sheet</a>"
        "</section>"
    )


def vip_html():
    return (
        "<section class=\"vip\"><h2 id=\"viplock\">\U0001F512 VIP \u0915\u0942\u092A\u0928 \u0915\u094B\u0921</h2>"
        "<p>\u0905\u092A\u0928\u0947 \u092B\u0948\u092E\u093F\u0932\u0940 / \u0911\u092B\u093F\u0938 WhatsApp \u0917\u094D\u0930\u0941\u092A \u092E\u0947\u0902 \u092F\u0939 Bhubaneswar IVF \u0915\u0949\u0938\u094D\u091F \u0917\u093E\u0907\u0921 \u0936\u0947\u092F\u0930 \u0915\u0940\u091C\u093F\u090F \u2014 "
        "\u0924\u093E\u0915\u093F \u0906\u092A\u0915\u0947 \u0926\u094B\u0938\u094D\u0924 \u090F\u091C\u0947\u0902\u091F \u092E\u093E\u0930\u094D\u0915\u0905\u092A \u0938\u0947 \u092C\u091A\u0947\u0902 \u0914\u0930 \u0906\u092A \u0905\u0928\u0932\u0949\u0915 \u0915\u0930\u0947\u0902 <b>" + VIP_COUPON + "</b> "
        "(" + VIP_OFFER + ").</p>"
        "<button type=\"button\" id=\"shareBtn\">\U0001F4F2 WhatsApp \u0917\u094D\u0930\u0941\u092A \u092E\u0947\u0902 \u0936\u0947\u092F\u0930 \u0915\u0930\u0947\u0902 \u0914\u0930 \u0905\u0928\u0932\u0949\u0915 \u0915\u0930\u0947\u0902</button>"
        "<div id=\"vipcode\" hidden><div class=\"code\">" + VIP_COUPON + "</div>"
        "<p>\u2705 " + esc(VIP_OFFER) + " \u2014 \u0905\u092A\u0928\u0947 \u0905\u092A\u0949\u0907\u0902\u091F\u092E\u0947\u0902\u091F \u092E\u0948\u0938\u0947\u091C \u092E\u0947\u0902 \u0905\u092A\u0928\u0947 \u0906\u092A \u091C\u0941\u0921\u093C \u0917\u092F\u093E\u0964</p></div>"
        "</section>"
    )


def comparison_html():
    return (
        "<h2>Direct Clinic vs Commission Agent</h2><div class=\"tw\"><table>"
        "<tr><th>Point</th><th>Direct Clinic Booking</th><th>Commission Agent</th></tr>"
        "<tr><td>Cost estimate</td><td class=\"good\">Written estimate from the clinic</td><td><span class=\"strike\">Marked-up quote</span></td></tr>"
        "<tr><td>Who you speak to</td><td>Doctor / clinic coordinator</td><td>Middleman</td></tr>"
        "<tr><td>Hidden commission</td><td class=\"good\">None</td><td>Often added to your bill</td></tr>"
        "<tr><td>Registration check</td><td class=\"good\">You can verify yourself</td><td>Rarely shared</td></tr>"
        "<tr><td>Refund / package terms</td><td class=\"good\">In writing with the clinic</td><td>Verbal</td></tr>"
        "</table></div>"
    )


def checklist_html():
    return (
        "<h2>3-Point Verification Checklist (Do This Before You Pay)</h2>"
        "<ul class=\"check\">"
        "<li><b>NMC / State Medical Council registration:</b> ask for the doctor's registration number and check it on the official register.</li>"
        "<li><b>NABH / ART Act registration:</b> confirm the centre's ART clinic registration and any NABH accreditation in writing.</li>"
        "<li><b>Insurance &amp; payment terms:</b> ask what is covered, get an itemised estimate, and pay only against a receipt.</li>"
        "</ul>"
    )


def footer_html():
    links = []
    for p in SISTER_PORTALS:
        label = p.replace("bbsr-", "").replace("-", " ").title()
        links.append("<a href=\"https://%s.netlify.app/\" rel=\"noopener\">%s</a>" % (p, esc(label)))
    return (
        "<footer><div class=\"wrap\">"
        "<p><b>" + esc(SITE_NAME) + "</b></p>"
        "<p>Independent information directory. Costs shown are indicative ranges; confirm the final estimate, "
        "doctor registration and clinic registration directly with the clinic. Not medical advice.</p>"
        "<p><b>Bhubaneswar Network:</b><br>" + " ".join(links) + "</p>"
        "<p>\u00a9 " + str(TODAY.year) + " " + esc(SITE_SHORT) + " \u00b7 <a href=\"/\">Home</a></p>"
        "</div></footer>"
    )


def sticky_html():
    return (
        "<div class=\"sticky\"><a class=\"call tel-link\" href=\"tel:+" + EMPIRE_WA + "\">\U0001F4DE Call Now</a>"
        "<a class=\"wa wa-link\" href=\"https://wa.me/" + EMPIRE_WA + "\" rel=\"nofollow noopener\">\U0001F4AC WhatsApp</a></div>"
    )


def generic_faqs(where, price_hint=None):
    ph = (" Typical ranges are listed on each treatment page." if not price_hint else " Indicative range: %s." % price_hint)
    return [
        ("How much does IVF cost in %s?" % where,
         "IVF cost depends on the clinic, medicines, number of cycles and add-ons such as ICSI or embryo freezing." + ph +
         " Always ask for an itemised written estimate."),
        ("How do I avoid agent markups for IVF in Bhubaneswar?",
         "Contact the clinic directly, ask for a written estimate, verify the doctor's NMC registration and the centre's ART registration, and compare at least two clinics before paying."),
    ]


# ----------------------------------------------------------------------------
# LOAD DATA
# ----------------------------------------------------------------------------
def load_rows():
    rows = []
    seen = set()
    with open(CSV_FILE, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for r in reader:
            r = {k: (v or "").strip() for k, v in r.items() if k is not None}
            slug = slugify(r.get("slug", ""))
            if not slug or slug in seen:
                continue
            seen.add(slug)
            r["slug"] = slug
            r["service"] = r.get("service") or "IVF Treatment"
            r["locality"] = r.get("locality") or "Bhubaneswar"
            r["city"] = r.get("city") or "Bhubaneswar"
            r["pincode"] = re.sub(r"\D", "", r.get("pincode", "")) or "751001"
            r["landmark"] = r.get("landmark") or r["locality"]
            r["price_range"] = r.get("price_range") or "Contact clinic for estimate"
            r["turnaround"] = r.get("turnaround") or "Same-day to 48 hours"
            r["phone"] = r.get("phone") or EMPIRE_WA
            r["whatsapp"] = to_wa_number(r.get("whatsapp") or r["phone"])
            r["area_slug"] = slugify(r["locality"])
            rows.append(r)
    return rows


# ----------------------------------------------------------------------------
# PAGE BUILDERS
# ----------------------------------------------------------------------------
def pick_related(row, by_loc, by_svc):
    rng = random.Random(row["slug"])
    # 3 related treatments, same locality (distinct services)
    seen_s = set()
    same_loc = []
    for r in by_loc[row["locality"]]:
        if r["slug"] == row["slug"] or r["service"] == row["service"] or r["service"] in seen_s:
            continue
        seen_s.add(r["service"])
        same_loc.append(r)
    if len(same_loc) < 3:
        extra = [r for r in by_loc[row["locality"]]
                 if r["slug"] != row["slug"] and r not in same_loc]
        same_loc += extra[:3 - len(same_loc)]
    a = rng.sample(same_loc, min(3, len(same_loc)))
    # 3 nearby localities, same treatment (distinct localities, same pincode first)
    seen_l = set()
    cands = []
    for r in by_svc[row["service"]]:
        if r["slug"] == row["slug"] or r["locality"] == row["locality"] or r["locality"] in seen_l:
            continue
        seen_l.add(r["locality"])
        cands.append(r)
    cands.sort(key=lambda r: (r["pincode"] != row["pincode"], r["slug"]))
    pool = cands[:12]
    b = rng.sample(pool, min(3, len(pool)))
    return a, b


def build_landing(row, by_loc, by_svc, loc_counts):
    slug, svc, loc, city = row["slug"], row["service"], row["locality"], row["city"]
    pin, lm, price, turn = row["pincode"], row["landmark"], row["price_range"], row["turnaround"]
    canon = url_page(slug)
    area_url = url_area(row["area_slug"])
    crumbs = [("Home", url_home()), (loc, area_url), (svc, canon)]

    faqs = [(row.get("faq_q") or "How much does %s cost in %s?" % (svc, loc),
             row.get("faq_a") or "Typical range in %s is %s. Ask the clinic for an itemised written estimate." % (loc, price))]
    faqs += generic_faqs(loc, price)

    title = "%s in %s, %s (%s) \u2013 Cost %s" % (svc, loc, city, pin, price)
    if len(title) > 70:
        title = "%s in %s, %s \u2013 Cost, Doctors" % (svc, loc, city)
    desc = ("%s in %s, %s %s near %s. Indicative cost %s. Appointment: %s. "
            "Compare clinics, verify registration, avoid agent markups."
            % (svc, loc, city, pin, lm, price, turn))
    if len(desc) > 300:
        desc = desc[:297] + "..."

    answer = ("%s in %s (PIN %s, near %s) typically costs %s. Appointments: %s. "
              "Check the doctor's NMC and the clinic's ART registration before paying; no ratings are published here."
              % (svc, loc, pin, lm, price, turn))

    graph = [
        breadcrumb_schema(crumbs),
        {
            "@type": "WebPage", "@id": canon + "#webpage", "url": canon, "name": title,
            "description": desc, "inLanguage": "en-IN", "dateModified": TODAY_ISO,
            "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": url_home()},
        },
        {
            "@type": "MedicalClinic", "@id": canon + "#clinic",
            "name": "%s \u2013 %s, %s" % (svc, loc, city),
            "url": canon, "telephone": "+" + row["whatsapp"],
            "medicalSpecialty": "Obstetric",
            "address": {"@type": "PostalAddress", "addressLocality": loc,
                        "postalCode": pin, "addressRegion": "Odisha", "addressCountry": "IN"},
            "areaServed": [
                {"@type": "Place", "name": "%s, %s" % (loc, city),
                 "address": {"@type": "PostalAddress", "postalCode": pin,
                             "addressLocality": city, "addressRegion": "Odisha", "addressCountry": "IN"}},
                GEO_CONTEXT,
            ],
        },
        {
            "@type": "Service", "@id": canon + "#service", "serviceType": svc,
            "name": "%s in %s" % (svc, loc), "url": canon,
            "provider": {"@id": canon + "#clinic"},
            "areaServed": {"@type": "Place", "name": "%s, %s %s" % (loc, city, pin)},
            "offers": {"@type": "Offer", "priceSpecification": {"@type": "PriceSpecification", "description": price,
                                                               "priceCurrency": "INR"}},
        },
        faq_schema(faqs, canon),
    ]

    rel_a, rel_b = pick_related(row, by_loc, by_svc)
    mesh = []
    for r in rel_a:
        mesh.append("<li><a href=\"/%s/\">\U0001FA7A %s in %s</a></li>" % (r["slug"], esc(r["service"]), esc(r["locality"])))
    for r in rel_b:
        mesh.append("<li><a href=\"/%s/\">\U0001F4CD %s in %s</a></li>" % (r["slug"], esc(r["service"]), esc(r["locality"])))

    markup = agent_markup(price)
    if markup:
        anchor_row = ("<div class=\"row\"><span>Typical agent-inflated quote (illustrative)</span>"
                      "<span class=\"strike\">" + esc(markup) + "</span></div>")
    else:
        anchor_row = ""
    price_box = (
        "<section class=\"price\"><h2 style=\"margin-top:0\">" + esc(svc) + " Cost in " + esc(loc) + "</h2>"
        + anchor_row +
        "<div class=\"row\"><span>Direct-clinic indicative range</span><span class=\"good\">" + esc(price) + "</span></div>"
        "<div class=\"row\"><span>Appointment turnaround</span><span>" + esc(turn) + "</span></div>"
        "<div class=\"row\"><span>Pincode / Landmark</span><span>" + esc(pin) + " \u00b7 " + esc(lm) + "</span></div>"
        "</section>"
    )

    inner = (
        header_html()
        + "<main class=\"wrap\">"
        + breadcrumbs_html(crumbs)
        + fresh_bar(slug, loc)
        + "<h1>" + esc(svc) + " in " + esc(loc) + ", " + esc(city) + " (PIN " + esc(pin) + ")</h1>"
        + "<div class=\"answer\" id=\"direct-answer\">" + esc(answer) + "</div>"
        + "<div class=\"meta\"><span class=\"chip\">\U0001F4CD <b>" + esc(lm) + "</b></span>"
          "<span class=\"chip\">\u23F1 <b>" + esc(turn) + "</b></span>"
          "<span class=\"chip\">\U0001F4B0 <b>" + esc(price) + "</b></span></div>"
        + magnet_slot(loc, pin, loc_counts.get(loc, 1))
        + price_box
        + "<a class=\"cta wa-link\" href=\"https://wa.me/" + EMPIRE_WA + "\" rel=\"nofollow noopener\">\U0001F4AC Get Doctor List + Cost Sheet on WhatsApp</a>"
        + builder_html()
        + comparison_html()
        + checklist_html()
        + vip_html()
        + faq_html(faqs)
        + "<h2>Related IVF &amp; Fertility Pages</h2><ul class=\"mesh\">" + "".join(mesh) + "</ul>"
        + "</main>"
        + footer_html() + sticky_html()
    )
    attrs = {
        "data-slug": slug, "data-locality": loc, "data-service": svc,
        "data-pincode": pin, "data-landmark": lm,
        "data-default-wa": EMPIRE_WA, "data-default-phone": EMPIRE_WA,
    }
    return shell(title, desc, canon, graph, attrs, inner)


def hub_common(slug_id, canon, title, desc, crumbs, h1, answer, loc_label, pin, svc_label,
               body_list_html, faqs, count_for_magnet, extra_graph):
    graph = [
        breadcrumb_schema(crumbs),
        {
            "@type": "CollectionPage", "@id": canon + "#webpage", "url": canon, "name": title,
            "description": desc, "inLanguage": "en-IN", "dateModified": TODAY_ISO,
            "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": url_home()},
            "about": GEO_CONTEXT,
        },
    ] + extra_graph + [faq_schema(faqs, canon)]
    inner = (
        header_html()
        + "<main class=\"wrap\">"
        + (breadcrumbs_html(crumbs) if len(crumbs) > 1 else "")
        + fresh_bar(slug_id, loc_label)
        + "<h1>" + esc(h1) + "</h1>"
        + "<div class=\"answer\" id=\"direct-answer\">" + esc(answer) + "</div>"
        + magnet_slot(loc_label, pin, count_for_magnet)
        + "<a class=\"cta wa-link\" href=\"https://wa.me/" + EMPIRE_WA + "\" rel=\"nofollow noopener\">\U0001F4AC Get Doctor List + Cost Sheet on WhatsApp</a>"
        + body_list_html
        + builder_html()
        + checklist_html()
        + vip_html()
        + faq_html(faqs)
        + "</main>"
        + footer_html() + sticky_html()
    )
    attrs = {
        "data-slug": slug_id, "data-locality": loc_label, "data-service": svc_label,
        "data-pincode": pin, "data-landmark": loc_label,
        "data-default-wa": EMPIRE_WA, "data-default-phone": EMPIRE_WA,
    }
    return shell(title, desc, canon, graph, attrs, inner)


def grid_of(rows_):
    return "<ul class=\"grid\">" + "".join(
        "<li><a href=\"/%s/\">%s <small>\u2014 %s</small></a></li>"
        % (r["slug"], esc(r["service"]), esc(r["locality"] if "locality" in r else ""))
        for r in rows_) + "</ul>"


def build_area_hub(area_slug, loc, rows_):
    canon = url_area(area_slug)
    pins = sorted({r["pincode"] for r in rows_})
    svcs = sorted({r["service"] for r in rows_})
    crumbs = [("Home", url_home()), (loc, canon)]
    title = "IVF, IUI & Fertility Treatment in %s, Bhubaneswar \u2013 Costs & Doctors" % loc
    desc = ("%d IVF, IUI, ICSI, maternity and fertility pages for %s, Bhubaneswar (PIN %s). "
            "Compare indicative costs and verify registrations before you book."
            % (len(rows_), loc, ", ".join(pins[:3])))
    answer = ("%s, Bhubaneswar (PIN %s) has %d treatment pages covering %d services including %s. "
              "Open a page for its cost range and appointment turnaround, and verify NMC and ART registration before paying."
              % (loc, ", ".join(pins[:3]), len(rows_), len(svcs), ", ".join(svcs[:3])))
    faqs = generic_faqs(loc)
    body = "<h2>All Services in " + esc(loc) + "</h2>" + grid_of(rows_)
    return hub_common("area-" + area_slug, canon, title, desc, crumbs,
                      "IVF & Fertility Services in %s, Bhubaneswar" % loc, answer, loc, pins[0],
                      "IVF & Fertility Care", body, faqs, len(rows_), [])


def build_pin_hub(pin, rows_):
    canon = url_pin(pin)
    locs = sorted({r["locality"] for r in rows_})
    crumbs = [("Home", url_home()), ("PIN " + pin, canon)]
    title = "IVF & Fertility Clinics in Bhubaneswar PIN %s \u2013 Costs & Doctors" % pin
    desc = ("IVF, IUI, ICSI, egg freezing and maternity care pages for Bhubaneswar pincode %s covering %s."
            % (pin, ", ".join(locs[:4])))
    answer = ("Pincode %s in Bhubaneswar covers %s with %d treatment pages. "
              "Open a page for its indicative cost range and turnaround, and verify NMC and ART registration before paying."
              % (pin, ", ".join(locs[:4]), len(rows_)))
    faqs = generic_faqs("pincode " + pin)
    body = ("<h2>Services in PIN " + esc(pin) + "</h2><ul class=\"grid\">" + "".join(
        "<li><a href=\"/%s/\">%s <small>\u2014 %s</small></a></li>" % (r["slug"], esc(r["service"]), esc(r["locality"]))
        for r in rows_) + "</ul>")
    return hub_common("pin-" + pin, canon, title, desc, crumbs,
                      "IVF & Fertility Clinics in Bhubaneswar PIN %s" % pin, answer, locs[0], pin,
                      "IVF & Fertility Care", body, faqs, len(rows_), [])


def build_home(rows, by_loc, by_pin):
    canon = url_home()
    loc_items = sorted(by_loc.keys())
    pin_items = sorted(by_pin.keys(), key=lambda p: (-len(by_pin[p]), p))[:25]
    svcs = sorted({r["service"] for r in rows})
    crumbs = [("Home", canon)]
    title = "Bhubaneswar IVF & Fertility Clinic Index \u2013 IUI/IVF Costs, Doctors"
    desc = ("Compare IVF, IUI, ICSI, FET, egg freezing, maternity and gynecology options across %d Bhubaneswar localities. "
            "Indicative costs, appointment times and verification checklist." % len(loc_items))
    answer = ("This index lists %d pages for IVF, IUI, ICSI and maternity care across %d Bhubaneswar localities. "
              "Pick your locality, compare indicative costs, and verify NMC and ART registration before you pay."
              % (len(rows), len(loc_items)))
    faqs = generic_faqs("Bhubaneswar")
    chips = "".join("<span class=\"chip\">%s</span>" % esc(s) for s in svcs[:12])
    body = (
        "<h2>Treatments Covered</h2><div class=\"meta\">" + chips + "</div>"
        "<h2>Browse by Locality</h2><ul class=\"grid\">" + "".join(
            "<li><a href=\"/area/%s/\">%s</a></li>" % (slugify(l), esc(l)) for l in loc_items) + "</ul>"
        "<h2>Browse by Pincode</h2><ul class=\"grid\">" + "".join(
            "<li><a href=\"/pincode/%s/\">PIN %s</a></li>" % (p, esc(p)) for p in pin_items) + "</ul>"
    )
    extra = [{
        "@type": "MedicalBusiness", "@id": canon + "#org", "name": SITE_NAME, "url": canon,
        "areaServed": [GEO_CONTEXT, {"@type": "AdministrativeArea", "name": "Khordha, Odisha"}],
    }]
    return hub_common("home", canon, title, desc, crumbs,
                      "Bhubaneswar IVF & Fertility Clinic Index", answer, "Bhubaneswar", pin_items[0],
                      "IVF & Fertility Care", body, faqs, len(rows), extra)


# ----------------------------------------------------------------------------
# SITEMAPS / ROBOTS / HEADERS / INDEXNOW
# ----------------------------------------------------------------------------
def sitemap_xml(entries):
    out = ["<?xml version=\"1.0\" encoding=\"UTF-8\"?>",
           "<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">"]
    for loc, prio in entries:
        out.append("<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>%s</priority></url>"
                   % (html.escape(loc), TODAY_ISO, prio))
    out.append("</urlset>")
    return "\n".join(out) + "\n"


def write_sitemaps(entries):
    names = []
    for i in range(0, len(entries), CHUNK):
        n = i // CHUNK + 1
        name = "sitemap-%d.xml" % n
        write(os.path.join(OUT, name), sitemap_xml(entries[i:i + CHUNK]))
        names.append(name)
    idx = ["<?xml version=\"1.0\" encoding=\"UTF-8\"?>",
           "<sitemapindex xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">"]
    for name in names:
        idx.append("<sitemap><loc>%s/%s</loc><lastmod>%s</lastmod></sitemap>" % (BASE, name, TODAY_ISO))
    idx.append("</sitemapindex>")
    write(os.path.join(OUT, "sitemap-index.xml"), "\n".join(idx) + "\n")
    return names


def ping_indexnow(urls):
    if os.environ.get("NO_PING"):
        print("IndexNow ping skipped (NO_PING set).")
        return
    payload = json.dumps({
        "host": "bbsr-ivfclinic.netlify.app",
        "key": INDEXNOW_KEY,
        "keyLocation": INDEXNOW_KEY_LOCATION,
        "urlList": urls[:10000],
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow", data=payload, method="POST",
        headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            print("IndexNow ping sent, HTTP", resp.status)
    except (urllib.error.URLError, urllib.error.HTTPError, OSError, ValueError) as e:
        print("IndexNow ping failed (non-fatal):", e)


# ----------------------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------------------
def main():
    if not os.path.exists(CSV_FILE):
        raise SystemExit("data.csv not found next to build.py")
    rows = load_rows()
    if not rows:
        raise SystemExit("data.csv has no usable rows")

    by_loc, by_svc, by_pin, by_area = {}, {}, {}, {}
    for r in rows:
        by_loc.setdefault(r["locality"], []).append(r)
        by_svc.setdefault(r["service"], []).append(r)
        by_pin.setdefault(r["pincode"], []).append(r)
        by_area.setdefault(r["area_slug"], (r["locality"], []))[1].append(r)
    loc_counts = {k: len(v) for k, v in by_loc.items()}

    os.makedirs(OUT, exist_ok=True)
    entries = [(url_home(), "1.0")]

    # Landing pages
    for i, r in enumerate(rows, 1):
        write(os.path.join(OUT, r["slug"], "index.html"), build_landing(r, by_loc, by_svc, loc_counts))
        if i % 1000 == 0:
            print("  landing pages:", i)

    # Locality hubs
    for a, (loc, rs) in sorted(by_area.items()):
        write(os.path.join(OUT, "area", a, "index.html"), build_area_hub(a, loc, rs))
        entries.append((url_area(a), "0.8"))

    # Pincode hubs
    for p in sorted(by_pin):
        write(os.path.join(OUT, "pincode", p, "index.html"), build_pin_hub(p, by_pin[p]))
        entries.append((url_pin(p), "0.8"))

    # Homepage
    write(os.path.join(OUT, "index.html"), build_home(rows, by_loc, by_pin))

    for r in rows:
        entries.append((url_page(r["slug"]), "0.6"))

    names = write_sitemaps(entries)

    write(os.path.join(OUT, "robots.txt"),
          "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap-index.xml\n" % BASE)
    write(os.path.join(OUT, "_headers"),
          "/*\n"
          "  X-Robots-Tag: index, follow\n"
          "  X-Content-Type-Options: nosniff\n"
          "  Referrer-Policy: strict-origin-when-cross-origin\n"
          "  Cache-Control: public, max-age=0, must-revalidate\n")
    write(os.path.join(OUT, INDEXNOW_KEY + ".txt"), INDEXNOW_KEY)

    print("Built %d landing pages, %d locality hubs, %d pincode hubs, 1 homepage."
          % (len(rows), len(by_area), len(by_pin)))
    print("Sitemaps:", ", ".join(names), "+ sitemap-index.xml | dateModified:", TODAY_ISO)

    ping_indexnow([u for u, _ in entries])


if __name__ == "__main__":
    main()
