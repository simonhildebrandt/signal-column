// Signal Column controller cards (OpenSCAD sketch)
//
// One card per node: a perfboard carrying an ESP32-S3 DevKitC-style board in female header
// strips and an Adafruit 4682 microSD breakout. Three cards are fixed to the spine with
// standoffs. Sizes are estimates until the real boards arrive (see the parameters).
//
//   part = "card"    one card on its own (the master's, with the 74AHCT125, resistor and LED connector)
//   part = "column"  three cards on the spine inside the column, with the skin, caps, tie rod,
//                    power board, and each screen's and LED's inside hardware from layout.json
//   part = "clash"   only where cards overlap something: empty means everything fits
//
// "column" and "clash" read layout.json, which needs the import-function feature: run with
// --enable=import-function on the command line, or tick it in Preferences > Features.
//
// Where the cards can go: every screen's inside hardware (washer, nut, nipple and the pigtail
// leaving it) points inward from the front 240° and fills the column down to about r = 20.
// The free space is the back wedge, about ±60° around the slot, plus a thin core round the
// tie rod. A horizontal card (USB end at the slot) reaches 63 mm forward and hits several
// screens, so the cards stand upright in the back wedge:
//   - long axis vertical, the ESP32's components facing the spine, the perfboard outside them
//   - the SD breakout on the perfboard's outer face (it doesn't fit between the header rows)
//   - two cards on the -x face of the spine, one on the +x face above the power board, which
//     sits by the cable hole in the bottom cap
//   - installed, the USB ports face up or down and can't be reached: flash on the bench first,
//     then update over Wi-Fi (OTA). Take the card out to reach USB
//
// Coordinates match end_cap.scad: front of the column is +Y, the back slot is -Y, z = 0 is
// the bottom of the skin.

part = "column"; // [card, column, clash]
show_shell = true;       // skin and caps in the column view; false for STL export (no transparency)

/* [Column] */
R = 40;                  // skin outer radius
skin_t = 1;
H = 150;                 // skin height
slot_w = 30;
cap_layer = 3;           // acrylic channel layer: its inner disc fills z 0-3 and 147-150
spine_t = 3;

/* [ESP32-S3 DevKitC-style board] */
esp_l = 63;   esp_w = 25.4;   pcb_t = 1.6;
row_pitch = 22.86;       // header rows, centre to centre
pins = 22;               // per row
module_l = 25.5; module_w = 18; module_h = 3.2;   // WROOM-1, antenna end flush with the board end
antenna_l = 6;
usb_w = 8.9;  usb_l = 7.3;  usb_h = 3.2;  usb_overhang = 1;
header_h = 8.5;          // female header strip

/* [microSD breakout (Adafruit 4682), measured from photos via the 2.54 mm pin pitch] */
sd_x = 21;               // across the pin row
sd_y = 24;               // along the pin row (9 pins: 3V GND CLK D0 CMD D3 D1 DAT2 DET)
sd_standoff = 2.5;       // male header plastic between the breakout and the perfboard
sock_w = 14; sock_l = 15; sock_h = 1.9;

/* [74AHCT125 LED level shifter, DIP-14, master card only] */
dip_l = 19.3;  dip_w = 6.35;  dip_h = 4.0;   // body; top of body 4.5 above the board with the seating standoff
dip_row = 7.62;                              // pin rows, centre to centre
dip_socket = 0;                              // 3 for a socket: 7.5 total, still under header_h
dip_x0 = 9;                                  // along the card, from the USB end
res_l = 6.3;   res_d = 2.5;                  // 330 ohm, 1/4 W axial, lying flat
/* [LED chain connector, JST PH 3-pin side entry, master card only (estimated sizes)] */
ph_w = 7.95;   ph_d = 7.6;   ph_h = 4.8;     // header housing: across the pins, depth, height
ph_plug = 6;                                 // mated plug sticking out of the opening
ph_x0 = 24;    ph_y0 = 17;                   // housing corner on the outer face; opens towards the USB end

/* [Card] */
card_l = 66;             // along the ESP32 (vertical when installed)
card_w = 26.2;           // across: the ESP32 plus a margin (radial when installed)
solder_side = 3;         // keep-out for solder joints and leads on the outer face
esp_y0 = 0.4;            // ESP32 offset from the card's back edge
sd_x0 = 38;              // SD breakout position along the card
sd_y0 = 4.5;             // and across it
card_back_y = -32.8;     // global y of the card's back edge. Fits between the skin (behind) and screen G (in front) with <1 mm to spare
card_gap_spine = 1.5;    // clearance between the ESP32 module and the spine face
// card bottoms (global z of the card's lower, USB end)
left_bottoms = [6, 78];  // two cards on the -x face
right_bottom = 78;       // one card on the +x face

/* [Screen hardware inside the skin] */
washer_d = 20; washer_t = 1.6;
nut_d = 19.6;  nut_t = 3;           // M10 thin nut, across corners
nipple_d = 10; nipple_in = 11;      // how far the 15 mm nipple reaches inside the skin
lead_d = 9;    lead_l = 8;          // pigtail + JST plug leaving the nipple, before it bends
led_d = 7;     led_depth = 8;       // LED clip, legs and capacitor

$fn = 48;
Ri = R - skin_t;
comp_h = header_h + pcb_t + module_h;            // component-side height above the perfboard
x_board = spine_t / 2 + card_gap_spine + comp_h; // global x of the perfboard's component face

// ---------- one card ----------
// ESP32, local frame: X along the board from its USB end, Y across, Z up from the perfboard
module esp32() {
    color("#1d1d1f") translate([0, 0, header_h]) cube([esp_l, esp_w, pcb_t]);
    translate([esp_l - module_l, (esp_w - module_w) / 2, header_h + pcb_t]) {    // WROOM-1 module
        color("#b8b8b8") cube([module_l - antenna_l, module_w, module_h]);        // shield can
        color("#2a2a2a") translate([module_l - antenna_l, 0, 0]) cube([antenna_l, module_w, 0.8]);   // antenna
    }
    for (yc = [esp_w / 2 - 6, esp_w / 2 + 6])                                     // two USB-C ports
        color("#d0d0d0") translate([-usb_overhang, yc - usb_w / 2, header_h + pcb_t]) cube([usb_l, usb_w, usb_h]);
    hx0 = (esp_l - pins * 2.54) / 2 - 2;
    for (yc = [(esp_w - row_pitch) / 2, (esp_w + row_pitch) / 2])                 // female header strips
        color("#111") translate([hx0, yc - 1.27, 0]) cube([pins * 2.54, 2.54, header_h]);
}

// SD breakout, local frame: X across the pin row (pins at the far edge), Y along it, Z up from its perfboard
module sd_breakout() {
    color("#1d1d1f") translate([0, 0, sd_standoff]) cube([sd_x, sd_y, pcb_t]);
    color("#111") translate([sd_x - 2.54, 0.5, 0]) cube([2.54, sd_y - 1, sd_standoff]);           // pin header
    color("#c8c8c8") translate([0, (sd_y - sock_w) / 2, sd_standoff + pcb_t]) cube([sock_l, sock_w, sock_h]);
    color("#3060c0") translate([-2, (sd_y - 11) / 2, sd_standoff + pcb_t + 0.5]) cube([13, 11, 0.8]);   // card
}

// card, local frame: X along the ESP32 from its USB end, Y across from the back edge,
// Z up from the perfboard's component face (towards the spine when installed)
// 74AHCT125, local frame as the card: lies under the ESP32 between its header rows, long axis
// along the card, clear of the SD breakout's pins (which come through further along)
module level_shifter() {
    y0 = (card_w - dip_w) / 2;
    if (dip_socket > 0) color("#222") translate([dip_x0 - 1, y0 - 1.4, 0]) cube([dip_l + 2, dip_w + 2.8, dip_socket]);
    translate([0, 0, dip_socket]) {
        color("#2b2b2b") translate([dip_x0, y0, 0.5]) cube([dip_l, dip_w, dip_h - 0.5]);
        for (i = [0:6], side = [-1, 1])                                            // legs
            color("#c0c0c0") translate([dip_x0 + 1.84 + i * 2.54 - 0.25, card_w / 2 + side * dip_row / 2 - 0.25, 0])
                cube([0.5, 0.5, 1.5]);
    }
    // 100 nF decoupling capacitor beside pin 14
    color("#d4a020") translate([dip_x0 + 1.84, card_w / 2 + dip_row / 2 + 2, 0]) cylinder(d = 2.5, h = 4);
    // 330 ohm data resistor from pin 3 (1Y) along the card, on the pin-1 side
    color("#c4a484") translate([dip_x0 + 8, card_w / 2 - dip_row / 2 - 3, res_d / 2]) rotate([0, 90, 0])
        cylinder(d = res_d, h = res_l);
}

// LED chain connector on the outer (solder) face, opening towards the USB end, with its plug
// and a lead stub: the plug can be reached once the card is out, and the wire runs down the card
module led_connector() {
    translate([0, 0, -pcb_t]) mirror([0, 0, 1]) {
        color("#f0f0f0") translate([ph_x0, ph_y0, 0]) cube([ph_d, ph_w, ph_h]);                  // header
        color("#e8e8e8") translate([ph_x0 - ph_plug, ph_y0 + 0.3, 0.3]) cube([ph_plug, ph_w - 0.6, ph_h - 0.6]); // plug
        color("#d02020") translate([ph_x0 - ph_plug, ph_y0 + ph_w / 2, ph_h / 2]) rotate([0, -90, 0])
            cylinder(d = 4, h = 8);                                                                 // 3 wires
    }
}

module card(master = false) {
    color("#c8a060") translate([0, 0, -pcb_t]) cube([card_l, card_w, pcb_t]);                     // perfboard
    color("#c8a060", 0.25) translate([0, 0, -pcb_t - solder_side]) cube([card_l, card_w, solder_side]);
    translate([usb_overhang, esp_y0, 0]) esp32();
    if (master) { level_shifter(); led_connector(); }
    // SD breakout on the outer (solder) face, its pin row along the card. The pins come through
    // the perfboard between the ESP32's header rows, so the pin row is at the card's back edge
    translate([sd_x0, sd_y0, -pcb_t]) mirror([0, 0, 1]) translate([0, sd_x, 0]) rotate([0, 0, -90]) sd_breakout();
    // standoffs to the spine at the card's ends, clear of the header strips
    for (xc = [1.8, card_l - 1.8], yc = [8, 17])
        color("#eee") translate([xc, yc, 0]) cylinder(d = 3, h = comp_h + card_gap_spine);
}

// local -> global: X -> +z (USB end down), Y -> +y, Z -> -x (component side towards the spine)
module place_right(bottom) {
    multmatrix([[0, 0, -1, x_board], [0, 1, 0, card_back_y], [1, 0, 0, bottom], [0, 0, 0, 1]]) children();
}
module place_left(bottom) { mirror([1, 0, 0]) place_right(bottom) children(); }

module cards() {
    for (b = left_bottoms) place_left(b) card();
    place_right(right_bottom) card(master = true);   // node 1: on the +x side, nearest L0 (u -75, z 139)
}

// ---------- the column ----------
slot_half = asin(slot_w / 2 / R);                 // degrees either side of the back

module skin() {
    difference() {
        cylinder(r = R, h = H, $fn = 180);
        translate([0, 0, -1]) cylinder(r = Ri, h = H + 2, $fn = 180);
        rotate([0, 0, 270 - slot_half]) translate([0, 0, -1])
            rotate_extrude(angle = 2 * slot_half) square([R + 1, H + 2]);
    }
}
module caps() {
    for (z = [-cap_layer, H]) translate([0, 0, z]) cylinder(r = R + 3, h = cap_layer, $fn = 180);   // base discs
    for (z = [0, H - cap_layer]) translate([0, 0, z]) cylinder(r = Ri, h = cap_layer, $fn = 180);   // channel layers' inner discs
}
module spine() { translate([-spine_t / 2, -36, 0]) cube([spine_t, 22, H - 0.5]); }
module rod() { translate([0, 0, -cap_layer]) cylinder(d = 4, h = H + 2 * cap_layer); }
module power_board() { translate([4, -30, 5]) cube([14, 24, 60]); }   // placeholder: fuse, capacitor, terminals, 5 V feed

// screen and LED hardware, pointing inward from the skin
function L() = import("layout.json");
module radial(u, z) { translate([0, 0, z]) rotate([0, 0, u / R * 180 / PI]) children(); }   // +y = outward at u
module inward(r0, len, d, fn = 48) { translate([0, r0, 0]) rotate([90, 0, 0]) cylinder(d = d, h = len, $fn = fn); }
module screen_hw() {
    for (s = L().screens) radial(s.u, s.z) {
        inward(Ri, washer_t, washer_d);
        inward(Ri - washer_t, nut_t, nut_d, 6);
        inward(Ri, nipple_in, nipple_d);
        inward(Ri - nipple_in, lead_l, lead_d);
    }
}
module led_hw() { for (l = L().leds) radial(l.u, l.z) inward(Ri, led_depth, led_d); }
module outside() {   // anything beyond the skin's inner face, except through the back slot
    difference() {
        translate([-60, -60, -10]) cube([120, 120, H + 20]);
        translate([0, 0, -11]) cylinder(r = Ri, h = H + 22, $fn = 180);
        translate([-14, -60, -11]) cube([28, 30, H + 22]);
    }
}

if (part == "card") card(master = true);
else if (part == "column") {
    cards();
    color("#5a8", 0.8) power_board();
    color("#888") spine();
    color("#999") rod();
    color("#e04040") screen_hw();
    color("#ff9020") led_hw();
    if (show_shell) {
        color("#404040", 0.15) skin();
        color("#202020", 0.25) caps();
    }
}
else if (part == "clash")
    intersection() {
        cards();
        union() { screen_hw(); led_hw(); spine(); rod(); caps(); outside(); power_board(); }
    }
