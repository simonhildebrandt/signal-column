// Signal Column: one LovyanGFX display per screen, all on one shared SPI bus.
// Only CS differs between screens. RST and BL are tied to VCC at each screen, so there is no
// reset pin: the panels are reset by software command in init().
#pragma once
#define LGFX_USE_V1
#include <LovyanGFX.hpp>
#include "layout_pins.h"

// Build with -DFORCE_ILI9341 or -DFORCE_ILI9225 to drive the rectangular screens with that chip instead
// of ST7789. Wrong driver: white, blank or flickering screen. The ILI9225 is 176x220 whatever layout.json
// says (the 2.0" red boards with pins VCC GND GND NC NC NC CLK SDA RS RST CS carry one).

// Bench option -DTFT_RST=<gpio>: drive the screen's RST from a GPIO instead of tying it to VCC. The
// ILI9225 has no software reset, so it needs this; GPIO 14 is free and next to 13 on the same header row.
#ifndef TFT_RST
#define TFT_RST -1
#endif

#ifndef SPI_MHZ
#define SPI_MHZ 40   // start here; the bench test tries higher (ST7789 is rated 62.5 MHz, often runs at 80)
#endif

class ScreenGFX : public lgfx::LGFX_Device {
public:
    lgfx::Bus_SPI bus;
    lgfx::Panel_ST7789 st7789;
    lgfx::Panel_GC9A01 gc9a01;
    lgfx::Panel_ILI9341 ili9341;
    lgfx::Panel_ILI9225 ili9225;

    explicit ScreenGFX(const ScreenDef &s, uint32_t mhz = SPI_MHZ) {
        auto b = bus.config();
        b.spi_host = SPI2_HOST;
        b.spi_mode = 0;
        b.freq_write = mhz * 1000000;
        b.freq_read = 16000000;
        b.spi_3wire = true;            // no MISO: the screens are write-only here
        b.use_lock = true;
        b.dma_channel = SPI_DMA_CH_AUTO;
        b.pin_sclk = PIN_SCK;
        b.pin_mosi = PIN_MOSI;
        b.pin_miso = -1;
        b.pin_dc = PIN_DC;
        bus.config(b);

#if defined(FORCE_ILI9341)
        constexpr bool ili = true, i9225 = false;
#elif defined(FORCE_ILI9225)
        constexpr bool ili = false, i9225 = true;
#else
        constexpr bool ili = false, i9225 = false;
#endif
        lgfx::Panel_Device *p = s.round ? (lgfx::Panel_Device *)&gc9a01
                              : i9225   ? (lgfx::Panel_Device *)&ili9225
                              : ili     ? (lgfx::Panel_Device *)&ili9341 : (lgfx::Panel_Device *)&st7789;
        p->setBus(&bus);
        auto c = p->config();
        c.pin_cs = s.cs;
        c.pin_rst = TFT_RST;           // -1: tied to VCC at the screen (the column's design)
        c.pin_busy = -1;
        c.panel_width = s.width;
        c.panel_height = s.height;
        // The ST7789 has 240x320 of memory; smaller glass sits at an offset inside it
        c.memory_width = s.round ? 240 : 240;
        c.memory_height = s.round ? 240 : 320;
        c.offset_x = (240 - s.width) / 2;          // 135 wide: 52 (LovyanGFX rounds 52.5 down)
        c.offset_y = s.round ? 0 : (320 - s.height) / 2;   // 280 tall: 20; 240 tall: 40
        c.offset_rotation = 0;
        c.readable = false;
        c.invert = !ili && !i9225;     // ST7789 IPS panels need inversion, or black shows as white; the others don't
        c.rgb_order = false;
        c.dlen_16bit = false;
        c.bus_shared = true;
        if (!s.round && i9225) {       // its own size, no offsets
            c.memory_width = c.panel_width = 176;
            c.memory_height = c.panel_height = 220;
            c.offset_x = c.offset_y = 0;
        }
        p->config(c);
        setPanel(p);
    }
};
