![NodeScope — Local system information and live telemetry viewer by Trueaminm](docs/images/banner.png)

# NodeScope — Local System Information & Telemetry Viewer

[توضیحات فارسی](#persian)

NodeScope is a lightweight, bilingual system information and live telemetry viewer with a Linux terminal aesthetic. It runs on Python's standard library with zero mandatory dependencies, providing both a Fastfetch-style CLI mode and a localhost-only web dashboard (`127.0.0.1`) with live charts, storage and network inspection, searchable processes, and diagnostic exports.

## Gallery

Preview illustrations rendered with bundled **Vazir 16.1.0** using sample workstation telemetry. Select any image to view it at full size.

| Matrix · Live Overview | Dracula · Persian RTL Layout |
| --- | --- |
| [![Matrix overview dashboard](docs/images/matrix.png)](docs/images/matrix.png) | [![Persian RTL layout in Dracula theme](docs/images/persian.png)](docs/images/persian.png) |
| **Amber · Storage Partitions** | **Cyan · Network & Hardware** |
| [![Storage partitions view](docs/images/amber.png)](docs/images/amber.png) | [![Network interfaces and hardware](docs/images/cyan.png)](docs/images/cyan.png) |

## Features

- **Zero-Dependency Python Core:** Collects OS/kernel identity, CPU usage and load average, RAM/Swap, disk partitions, network interfaces and RX/TX rates, GPU, battery, thermal zones, and running processes using Python's standard library (`psutil` is automatically used if installed).
- **Two Interfaces:** Run a live web dashboard on `127.0.0.1:8765` or print an ANSI-themed system summary card in your terminal (`--cli`, `--watch`, `--json`).
- **Real-Time Charts & Alerts:** Live Canvas sparklines for CPU %, RAM %, and network RX/TX rates with threshold badges for elevated utilization.
- **Process Explorer:** Search and sort active processes by memory %, CPU %, or PID.
- **Diagnostic Exports:** Download local snapshots as `.JSON`, `.MD`, or `.TXT` from the dashboard or CLI (`--export md`).
- **Mini Command Prompt & Shortcuts:** Control views, polling rate, theme, language, and exports directly from the `nodescope>` prompt.
- **Bilingual & Themed:** English (LTR) and Persian (RTL) with bundled offline **Vazir 16.1.0** WOFF2 fonts (`Light`, `Regular`, `Medium`, `Bold`), plus **Matrix**, **Amber**, **Cyan**, and **Dracula** themes persisted in browser storage.

## Technologies

- **Backend & CLI:** Python 3.8+ (standard library HTTP server, OS collectors, optional `psutil>=5.9.0`)
- **Web Interface:** HTML5, CSS3, Vanilla JavaScript, HTML5 Canvas
- **Typography:** Bundled local Vazir 16.1.0 (`Light`, `Regular`, `Medium`, `Bold`)

## Requirements

- Python 3.8 or newer
- Any modern web browser (for the dashboard interface)
- Optional: `psutil>=5.9.0` for richer cross-platform sensors, disk, and process telemetry

## Installation & Quick Start

1. Download and extract the repository files into a folder.
2. *(Optional)* Install `psutil` for richer cross-platform metrics:
   ```bash
   pip install -r requirements-optional.txt
   ```
3. Launch the local web dashboard:
   ```bash
   python3 nodescope.py --open
   ```
   *(On Windows, use `python nodescope.py --open`.)*
4. If your browser does not open automatically, visit `http://127.0.0.1:8765`.

## CLI Usage

```bash
python3 nodescope.py --cli                  # One-shot ANSI system card
python3 nodescope.py --cli --theme cyan     # Choose matrix, amber, cyan, or dracula
python3 nodescope.py --cli --no-color       # Plain text output without ANSI escapes
python3 nodescope.py --watch --interval 2   # Continuously refresh in terminal
python3 nodescope.py --json                 # Pipeable JSON snapshot
python3 nodescope.py --export md            # Markdown diagnostic report
python3 nodescope.py --export txt           # Plain-text snapshot report
python3 nodescope.py --port 9000            # Custom localhost port
```

## Keyboard Shortcuts

| Key | Action |
| --- | --- |
| `R` | Refresh telemetry now |
| `P` | Pause / resume live polling |
| `T` | Cycle themes (Matrix, Amber, Cyan, Dracula) |
| `L` | Switch language (English / Persian) |
| `1`–`5` | Switch workspace tabs |
| `/` | Focus process search |

## Project Structure

```text
├── nodescope.py              # CLI & localhost server entrypoint
├── nodescope/
│   ├── __init__.py           # Package version metadata
│   ├── collector.py          # Cross-platform system telemetry collectors
│   ├── cli.py                # Terminal card & watch loop renderer
│   ├── exporter.py           # JSON, Markdown, and plain-text exporters
│   └── server.py             # Localhost-only REST & static server
├── web/
│   ├── index.html            # Dashboard layout
│   ├── style.css             # Themes, RTL/LTR styles, and local Vazir fonts
│   ├── app.js                # Polling, sparklines, filters, CLI bar, shortcuts
│   ├── assets/icons/         # Geometric bat SVG favicon
│   └── fonts/                # Bundled Vazir 16.1.0 WOFF2 & LICENSE.txt
├── docs/images/              # Banner and theme preview illustrations
├── tests/test_nodescope.py   # Unit & integration test suite
├── requirements-optional.txt # Optional psutil enhancement
└── .gitignore                # Ignore caches and personal report exports
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## Security & Privacy

- The HTTP server binds strictly to `127.0.0.1` by default and sends `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, and a strict Content Security Policy.
- Static file serving restricts resolved paths strictly inside `web/` to prevent path traversal.
- Environment inspection exposes variable counts and non-sensitive shell metadata only; keys matching `KEY`, `TOKEN`, `SECRET`, `PASSWORD`, `AUTH`, `COOKIE`, `CREDENTIAL`, `PRIVATE`, `CERT`, or `API` are excluded from outputs and exports.
- Zero external network requests, CDNs, or analytics.

---

<a name="persian"></a>
<div dir="rtl" lang="fa">

<h2>NodeScope — نمایشگر محلی اطلاعات سیستم و تله‌متری زنده</h2>

<p><strong>NodeScope</strong> یک ابزار سبک، دوزبانه و آفلاین برای نمایش اطلاعات سخت‌افزار، سیستم‌عامل، پردازنده، حافظه، فضای ذخیره‌سازی، شبکه و پردازش‌های فعال با طراحی ترمینال لینوکس است. هسته برنامه بدون نیاز به نصب هیچ کتابخانه اجباری روی Python 3 اجرا می‌شود و هم‌زمان یک داشبورد وب محلی (<code>127.0.0.1</code>) و حالت ترمینالی (CLI) ارائه می‌دهد.</p>

<h3>امکانات اصلی</h3>
<ul>
  <li><strong>هسته Python بدون وابستگی اجباری:</strong> جمع‌آوری اطلاعات سیستم‌عامل و کرنل، مصرف و بار پردازنده، حافظه RAM و Swap، پارتیشن‌های دیسک، واسط‌ها و نرخ دریافت/ارسال شبکه، کارت گرافیک، باتری، سنسور دما و پردازش‌ها (در صورت نصب <code>psutil</code>، به‌صورت خودکار از آن استفاده می‌شود).</li>
  <li><strong>دو محیط اجرا (وب و ترمینال):</strong> اجرای داشبورد زنده روی <code>127.0.0.1:8765</code> یا نمایش کارت خلاصه رنگی داخل ترمینال با دستورهای <code>--cli</code>، <code>--watch</code> و <code>--json</code>.</li>
  <li><strong>نمودارهای زنده و هشدار آستانه:</strong> رسم لحظه‌ای نمودار مصرف CPU، RAM و نرخ شبکه با Canvas و نمایش وضعیت آستانه‌های مصرف.</li>
  <li><strong>مدیریت و جست‌وجوی پردازش‌ها:</strong> فیلتر بر اساس نام یا PID و مرتب‌سازی بر اساس مصرف حافظه، پردازنده یا شناسه.</li>
  <li><strong>خروجی گزارش تشخیصی:</strong> دانلود محلی گزارش سیستم در قالب‌های <code>.JSON</code>، <code>.MD</code> و <code>.TXT</code> از داخل رابط وب یا خط فرمان.</li>
  <li><strong>خط فرمان داخلی و میانبرها:</strong> تغییر تب‌ها، بازه تازه‌سازی، تم، زبان و گرفتن خروجی مستقیم از نوار <code dir="ltr">nodescope&gt;</code>.</li>
  <li><strong>دوزبانه و چهار تم رنگی:</strong> پشتیبانی کامل از انگلیسی (LTR) و فارسی (RTL) با فونت محلی <strong>Vazir 16.1.0</strong> و چهار تم <strong>Matrix</strong>، <strong>Amber</strong>، <strong>Cyan</strong> و <strong>Dracula</strong> با ذخیره انتخاب کاربر در مرورگر.</li>
</ul>

<h3>فناوری‌های استفاده‌شده</h3>
<ul>
  <li><strong>بک‌اند و CLI:</strong> پایتون ۳.۸ به بالا (کتابخانه استاندارد، سرور HTTP محلی و پشتیبانی اختیاری از <code>psutil&gt;=5.9.0</code>)</li>
  <li><strong>رابط وب:</strong> HTML5، CSS3، Vanilla JavaScript و HTML5 Canvas</li>
  <li><strong>تایپوگرافی:</strong> فونت محلی Vazir 16.1.0 (وزن‌های Light، Regular، Medium و Bold)</li>
</ul>

<h3>نصب و اجرای سریع</h3>
<ol>
  <li>فایل‌های پروژه را استخراج کنید و از نصب بودن Python 3.8 یا جدیدتر مطمئن شوید.</li>
  <li>در صورت تمایل به دریافت سنسورها و جزئیات بیشتر، وابستگی اختیاری را نصب کنید: <code dir="ltr">pip install -r requirements-optional.txt</code></li>
  <li>داشبورد محلی را با دستور <code dir="ltr">python3 nodescope.py --open</code> اجرا کنید (در ویندوز از <code dir="ltr">python</code> استفاده کنید).</li>
  <li>برای حالت ترمینالی می‌توانید دستور <code dir="ltr">python3 nodescope.py --cli --theme matrix</code> را اجرا کنید.</li>
</ol>

<h3>میانبرهای صفحه‌کلید</h3>
<ul>
  <li><code>R</code>: تازه‌سازی فوری اطلاعات</li>
  <li><code>P</code>: توقف یا ادامه به‌روزرسانی خودکار</li>
  <li><code>T</code>: تغییر تم رنگی (Matrix، Amber، Cyan، Dracula)</li>
  <li><code>L</code>: تغییر زبان (انگلیسی / فارسی)</li>
  <li><code>1</code> تا <code>5</code>: جابه‌جایی بین تب‌ها</li>
  <li><code>/</code>: رفتن سریع به جست‌وجوی پردازش‌ها</li>
</ul>

<h3>اجرای تست‌ها</h3>
<p>برای اجرای مجموعه تست‌های واحد و یکپارچگی:</p>
<pre dir="ltr"><code>python3 -m unittest discover -s tests -v</code></pre>

<h3>امنیت و حریم خصوصی</h3>
<p>سرور وب به‌صورت پیش‌فرض فقط روی <code>127.0.0.1</code> اجرا می‌شود، هدرهای امنیتی استاندارد و CSP را اعمال می‌کند، از دسترسی خارج از پوشه <code>web/</code> جلوگیری می‌کند و متغیرهای محیطی حساس (مانند توکن‌ها، کلیدها و گذرواژه‌ها) را از خروجی‌ها و گزارش‌ها حذف می‌کند. هیچ داده‌ای به اینترنت ارسال نمی‌شود.</p>

<p dir="ltr">Developed by <a href="https://github.com/Trueamin">Trueaminm</a></p>

</div>
