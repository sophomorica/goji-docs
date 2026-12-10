# Phase A home-test checklist

For Patrick's household, now through Christmas, on dev/beta builds. Plan: [`GTM_PLAN.md`](GTM_PLAN.md) §4, M4.
Goal: find what breaks in daily use before the image freeze (target end of December 2026), without other families and without a sealed image.

## What to watch

| Area | Watch for |
|---|---|
| Boot and Wi-Fi | Unit doesn't reach the Hub, slow boot, Wi-Fi drops, stays joined but offline, or reconnects only after a power-cycle |
| Lockdown | Any way out of the kiosk: desktop, terminal, another browser tab or window, keyboard shortcuts, plugging in a cable or USB drive and reaching the internet |
| Bluetooth and printing | Keyboard or mouse won't pair, drops or lags; printer not found, job stuck, bad print; Save to USB fails |
| Books and apps | A book or app crashes, freezes, won't open, or loses its place or saved work |
| Memory and slowness | Lag, stutter, the screen going blank, or the unit getting hot or rebooting by itself |
| OTA updates | An update arrives when someone is using it, work is lost after an update, the unit rolls back, or Settings → Software update shows something odd |
| Kid usability | Anything a child can't find, mis-taps, gets stuck on, or asks an adult about |

## How to log an issue

One line per issue, sent to Nephi:

```
date time ET · unit · build/version · what happened · repeats? (yes / no / sometimes)
```

Example:
```
12/12 4:40 PM ET · home Pi 5 · 1.6.3-dev.… · Reader froze on opening a book, fine after Back · sometimes
```

- Add a photo or short screen photo if it helps. No kids' names or faces in any photo.
- Nephi passes bugs to Engineer as one-sentence tickets.
- If the unit is stuck, note whether a power-cycle fixed it. Use Settings → Save logs to USB if you can, and say so in the line.
