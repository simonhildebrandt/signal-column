// Signal Column: bench test, one screen.
//
// Prints the board report, then drives one of this node's screens (TEST_SCREEN, an index into
// SCREENS for this node; node 1's 0 is screen B, the 2.0") with:
//   1. full-screen red, green, blue, white, black (1.5 s each, named on the monitor), then a test card for 5 s: colour bars, a 1-pixel white frame on the very edge, and corner labels.
//      Check: red/green/blue are the right colours, black is black, all four frame edges show.
//   2. a speed test: full-screen frames pushed from PSRAM over SPI, fps and MB/s on the serial monitor,
//      at 40, 60 and 80 MHz. This is the real video path (frames in PSRAM, DMA to the screen).
//   3. a paced demo: a bar sliding across at 12, 24, 30 and 60 fps (4 s each) at 80 MHz, to judge tearing.
// Then it repeats. The on-board RGB LED blinks green while it runs.

#include <Arduino.h>
#include "layout_pins.h"
#include "screens.h"

#ifndef TEST_SCREEN
#define TEST_SCREEN 0
#endif

static void printBoard() {
    Serial.printf("\n=== Signal Column node %d%s ===\n", NODE_ID, IS_MASTER ? " (master)" : "");
    Serial.printf("Chip:  %s rev %d, %d cores at %lu MHz\n", ESP.getChipModel(), ESP.getChipRevision(),
                  ESP.getChipCores(), (unsigned long)ESP.getCpuFreqMHz());
    Serial.printf("Flash: %lu MB\n", (unsigned long)(ESP.getFlashChipSize() >> 20));
    if (psramFound())
        Serial.printf("PSRAM: %lu KB, %lu KB free\n", (unsigned long)(ESP.getPsramSize() >> 10),
                      (unsigned long)(ESP.getFreePsram() >> 10));
    else
        Serial.println("PSRAM: NOT FOUND. Check board_build.arduino.memory_type in platformio.ini");
    Serial.printf("Heap:  %lu KB free\n", (unsigned long)(ESP.getFreeHeap() >> 10));

    Serial.printf("\nSPI bus: SCK %d, MOSI %d, DC %d\n", PIN_SCK, PIN_MOSI, PIN_DC);
    for (const ScreenDef &s : SCREENS)
        Serial.printf("  screen %c: %-7s %3dx%-3d%s  CS GPIO %d\n", s.id, s.controller, s.width, s.height,
                      s.round ? " round" : "      ", s.cs);
    Serial.printf("SD (4-bit): CLK %d, CMD %d, D0-D3 %d %d %d %d, detect %d\n", PIN_SD_CLK, PIN_SD_CMD,
                  PIN_SD_D0, PIN_SD_D1, PIN_SD_D2, PIN_SD_D3, PIN_SD_DET);
    if (IS_MASTER) Serial.printf("Frame tick out: GPIO %d. LED data out: GPIO %d\n", PIN_FRAME_TICK, PIN_LED_DATA);
    else           Serial.printf("Frame tick in: GPIO %d\n", PIN_FRAME_TICK);
}

static const ScreenDef &S = SCREENS[TEST_SCREEN];
static uint16_t *frames[2];   // two full-screen RGB565 frames in PSRAM
static int W, H;              // the screen's size as the driver reports it (an ILI9225 is 176x220 whatever the layout says)

static void testCard(ScreenGFX &d) {
    const int w = d.width(), h = d.height();
    d.fillScreen(TFT_BLACK);
    // uint16_t on purpose: LovyanGFX reads a uint32_t colour as 24-bit RGB888, not RGB565
    const uint16_t bars[] = {TFT_RED, TFT_GREEN, TFT_BLUE, TFT_WHITE, TFT_YELLOW, TFT_CYAN, TFT_MAGENTA, TFT_BLACK};
    const int n = sizeof(bars) / sizeof(bars[0]), bh = h / 2;
    for (int i = 0; i < n; i++) d.fillRect(i * w / n, h / 4, (i + 1) * w / n - i * w / n, bh, bars[i]);
    d.drawRect(0, 0, w, h, TFT_WHITE);                       // the very edge: all four sides must show
    d.setTextColor(TFT_WHITE);
    d.setTextSize(2);
    d.setTextDatum(lgfx::top_left);     d.drawString("TL", 4, 4);
    d.setTextDatum(lgfx::top_right);    d.drawString("TR", w - 4, 4);
    d.setTextDatum(lgfx::bottom_left);  d.drawString("BL", 4, h - 4);
    d.setTextDatum(lgfx::bottom_right); d.drawString("BR", w - 4, h - 4);
    d.setTextDatum(lgfx::middle_center);
    d.setTextSize(3);
    char label[24];
    snprintf(label, sizeof label, "%c %dx%d", S.id, w, h);
    d.drawString(label, w / 2, h / 8);
    d.setTextSize(1);
    d.drawString("R G B W Y C M K", w / 2, h * 7 / 8);
}

static void speedTest(uint32_t mhz) {
    ScreenGFX d(S, mhz);
    d.init();
    const int w = d.width(), h = d.height(), frameCount = 60;
    const uint32_t t0 = micros();
    for (int i = 0; i < frameCount; i++) {
        d.startWrite();
        d.pushImageDMA(0, 0, w, h, (lgfx::swap565_t *)frames[i & 1]);
        d.endWrite();   // waits for the DMA to finish
    }
    const float s = (micros() - t0) / 1e6f, fps = frameCount / s, mbps = fps * w * h * 2 / 1e6f;
    Serial.printf("  %2lu MHz: %5.1f fps, %4.2f MB/s (theoretical %4.2f MB/s)\n", (unsigned long)mhz, fps, mbps,
                  mhz / 8.0f);
}

#ifdef PIN_TEST
// -DPIN_TEST: no screen driver. Sets one signal pin high at a time, 4 s each, so a multimeter at the
// screen's own pins (black probe on the screen's GND) can check every wire end to end: the named pin
// should read about 3.3 V and the others about 0 V.
static void pinTest() {
    struct { int gpio; const char *name; } sig[] = {
        {PIN_SCK, "CLK / SCK / SCL"}, {PIN_MOSI, "SDA / SDI / MOSI"}, {PIN_DC, "RS / DC"}, {S.cs, "CS"},
#if TFT_RST >= 0
        {TFT_RST, "RST"},
#endif
    };
    for (auto &p : sig) { pinMode(p.gpio, OUTPUT); digitalWrite(p.gpio, LOW); }
    Serial.println("\nPin test: one signal high at a time. Measure at the screen's pins, black probe on its GND.");
    while (true)
        for (auto &p : sig) {
            digitalWrite(p.gpio, HIGH);
            Serial.printf("  GPIO %2d HIGH -> screen pin %-16s should read ~3.3 V, the others ~0 V\n", p.gpio, p.name);
            rgbLedWrite(RGB_LED_PIN, 0, 0, 24);
            delay(4000);
            digitalWrite(p.gpio, LOW);
            rgbLedWrite(RGB_LED_PIN, 0, 0, 0);
            delay(300);
        }
}
#endif

// Paced demo: a white bar sliding across a dark screen at a fixed frame rate, sent at 80 MHz.
// Closer to video than the speed test: each frame is like the last, so tearing shows as the bar
// looking split or kinked for a moment rather than as a jumble of two pictures.
static void pacedDemo(int fps, int seconds) {
    ScreenGFX d(S, 80);
    d.init();
    const uint16_t bg = (uint16_t)__builtin_bswap16(lgfx::color565(20, 24, 32));
    const uint16_t fg = 0xFFFF;
    const int barW = W / 8, speed = W;   // crosses the screen in about a second
    const uint32_t period = 1000000 / fps, t0 = micros();
    uint32_t next = t0;
    int late = 0;
    for (int i = 0; i < fps * seconds; i++) {
        uint16_t *f = frames[i & 1];
        const int x0 = (int)((uint64_t)(micros() - t0) * speed / 1000000) % (W + barW) - barW;
        for (int y = 0; y < H; y++) {
            uint16_t *row = f + y * W;
            for (int x = 0; x < W; x++) row[x] = (x >= x0 && x < x0 + barW) ? fg : bg;
        }
        d.startWrite();
        d.pushImageDMA(0, 0, W, H, (lgfx::swap565_t *)f);
        d.endWrite();
        next += period;
        const int32_t wait = (int32_t)(next - micros());
        if (wait > 0) delayMicroseconds(wait); else late++;
    }
    Serial.printf("  %2d fps for %d s%s\n", fps, seconds, late ? " (some frames late)" : "");
}

void setup() {
    Serial.begin(115200);
    delay(1500);   // time to open the monitor after a reset
    printBoard();
#ifdef PIN_TEST
    pinTest();
#endif

    {
        ScreenGFX d(S);
        d.init();   // the size is only known once the panel is set up
        W = d.width();
        H = d.height();
    }
    const size_t bytes = (size_t)W * H * 2;
    for (int f = 0; f < 2; f++) {
        frames[f] = (uint16_t *)heap_caps_malloc(bytes, MALLOC_CAP_SPIRAM);
        if (!frames[f]) { Serial.println("Couldn't allocate frame buffers in PSRAM"); while (true) delay(1000); }
        // two different gradients, so a stuck or skipped frame shows as flicker stopping
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                const uint8_t r = f ? x * 255 / W : 255 - x * 255 / W, g = y * 255 / H, b = f ? 64 : 192;
                const uint16_t c = lgfx::color565(r, g, b);
                frames[f][y * W + x] = (c >> 8) | (c << 8);   // stored byte-swapped (big-endian), as the panel takes it and as the slicer will write it
            }
    }
    Serial.printf("\nTesting screen %c (%dx%d as driven, CS GPIO %d, RST GPIO %d, card at %d MHz)\n", S.id, W, H, S.cs,
                  TFT_RST, SPI_MHZ);
}

void loop() {
    {
        ScreenGFX d(S);
        d.init();
        // full-screen fills first, named on the monitor: the easiest way to judge each colour
        struct { uint16_t c; const char *name; } fills[] = {   // uint16_t: LovyanGFX reads a uint32_t colour as 24-bit RGB
            {TFT_RED, "red"}, {TFT_GREEN, "green"}, {TFT_BLUE, "blue"}, {TFT_WHITE, "white"}, {TFT_BLACK, "black"}};
        for (auto &f : fills) {
            Serial.printf("  fill %s\n", f.name);
            d.fillScreen(f.c);
            delay(1500);
        }
        Serial.println("  test card");
        testCard(d);
    }
    rgbLedWrite(RGB_LED_PIN, 0, 24, 0);
    delay(5000);
    rgbLedWrite(RGB_LED_PIN, 0, 0, 0);

#ifdef NO_SPEED_TEST
    while (true) delay(1000);   // -DNO_SPEED_TEST: leave the test card up
#else
    Serial.println("Speed test (full-screen frames from PSRAM):");
    for (uint32_t mhz : {40u, 60u, 80u}) speedTest(mhz);
    Serial.println("Paced demo at 80 MHz (moving bar):");
    for (int fps : {12, 24, 30, 60}) pacedDemo(fps, 4);
#endif
}
