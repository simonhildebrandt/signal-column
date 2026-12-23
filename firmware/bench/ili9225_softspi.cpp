// Bench check for the 2.0" ILI9225 board (pins VCC GND GND NC NC NC CLK SDA RS RST CS).
// Uses the TFT_22_ILI9225 library in software SPI: it toggles the pins by hand, so it doesn't depend
// on LovyanGFX or the ESP32's SPI hardware. Same wiring as the main bench test, RST on GPIO 14.
//
//   pio run -e bench9225 -t upload && pio device monitor
//
// Expected: the screen cycles red, green, blue, white, black (one second each), then shows a
// labelled colour test card for five seconds, and repeats. Slow to draw: software SPI is slow.

#include <Arduino.h>
#include <SPI.h>
#include "TFT_22_ILI9225.h"
#include "layout_pins.h"

static constexpr int TFT_RST_PIN = 14;
// LED 0 = no backlight pin (the library skips pin 0); this board's backlight is always on
#ifdef HW_SPI
// -DHW_SPI (env bench9225hw): the same library on the ESP32's SPI hardware, at its default 40 MHz
static TFT_22_ILI9225 tft(TFT_RST_PIN, PIN_DC, PIN_CS[0], 0);
#else
static TFT_22_ILI9225 tft(TFT_RST_PIN, PIN_DC, PIN_CS[0], PIN_MOSI, PIN_SCK, 0);
#endif

void setup() {
    Serial.begin(115200);
    delay(1500);
    Serial.printf("\nILI9225 check: CLK %d, SDA %d, RS %d, CS %d, RST %d\n", PIN_SCK, PIN_MOSI, PIN_DC,
                  PIN_CS[0], TFT_RST_PIN);
#ifdef HW_SPI
    // Start SPI on our pins first, with no MISO. The library's own SPI.begin() would use the S3's
    // default pins, which put MISO on GPIO 13: our RS/DC pin. Once started, its begin() is a no-op.
    SPI.begin(PIN_SCK, -1, PIN_MOSI, -1);
    Serial.println("Hardware SPI");
    tft.begin(SPI);
#else
    Serial.println("Software SPI");
    tft.begin();
#endif
    Serial.printf("Screen reports %d x %d\n", tft.maxX(), tft.maxY());
}

void loop() {
    struct { uint16_t c; const char *name; } fills[] = {
        {COLOR_RED, "red"}, {COLOR_GREEN, "green"}, {COLOR_BLUE, "blue"}, {COLOR_WHITE, "white"}, {COLOR_BLACK, "black"}};
    for (auto &f : fills) {
        Serial.printf("  fill %s\n", f.name);
        tft.fillRectangle(0, 0, tft.maxX() - 1, tft.maxY() - 1, f.c);
        delay(1000);
    }
    Serial.println("  test card");
    const int w = tft.maxX(), h = tft.maxY();
    tft.clear();
    const uint16_t bars[] = {COLOR_RED, COLOR_GREEN, COLOR_BLUE, COLOR_WHITE, COLOR_YELLOW, COLOR_CYAN, COLOR_MAGENTA};
    for (int i = 0; i < 7; i++) tft.fillRectangle(i * w / 7, h / 4, (i + 1) * w / 7 - 1, h * 3 / 4, bars[i]);
    tft.drawRectangle(0, 0, w - 1, h - 1, COLOR_WHITE);
    tft.setFont(Terminal11x16);
    tft.drawText(6, 6, "ILI9225 OK", COLOR_WHITE);
    tft.setFont(Terminal6x8);
    tft.drawText(6, h - 12, "R G B W Y C M", COLOR_WHITE);
    delay(5000);
}
