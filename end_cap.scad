// Signal Column end caps (OpenSCAD)
//
// Two caps, top and bottom, each with a circular channel the rolled skin slots into.
// The channel stops at the back slot, so the two ends of the skin butt against its
// ends and the slot comes out at exactly `slot_w` wide.
//
// Orientation: the front of the column is +Y and the back slot is -Y. The channel is
// cut into the +Z face. Print both caps channel-up, then flip the top cap over when
// assembling.
//
// Set `part` below (or use the Customizer), then F6 and File > Export > STL.
// Export "bottom", "top" and, before ordering, a cheap "test" segment to check the fit.

part = "bottom"; // [bottom, top, test, both]

/* [Column] */
column_od = 80;          // outside diameter of the skin (mm)
skin_t = 1.0;            // skin sheet thickness
slot_w = 30;             // back slot width, measured on the outer surface

/* [Cap] */
cap_t = 10;              // cap thickness
rim_wall = 3;            // solid wall outside the channel
channel_depth = 5;
channel_clearance = 0.4; // added to skin_t: 0.4 for printed nylon or PLA, 0.2-0.3 for resin
chamfer = 1.2;           // outer edge chamfer

/* [Tie rod: one M4 rod through the centre clamps both caps] */
rod_d = 4.4;             // M4 clearance hole
nut_af = 7.0;            // M4 nut, across flats
nut_h = 3.4;             // nut trap depth, on the outer face

/* [Spine socket: holds the ESP32 rack plate at the back] */
spine_t = 3.2;           // plate thickness + clearance
spine_len = 22;          // radial length of the socket
spine_r0 = 14;           // distance of the socket's inner end from the centre
spine_depth = 4;

/* [Bottom cap: power cable hole] */
cable_d = 7;
cable_pos = [12, -24];   // [x, y]; back half, beside the spine

/* [Top cap: vents over the ESP32s] */
vent_w = 2.5;
vent_y = [-33, -12];     // [from, to]
vent_x = [-15, -9, 9, 15]; // slot centres; the gap at x=0 leaves room for the spine socket

/* [Hidden] */
$fn = 180;
e = 0.01;
R = column_od / 2;
ch_w = skin_t + channel_clearance;
ch_mid = R - skin_t / 2;               // centre line of the skin wall
ch_in = ch_mid - ch_w / 2;
ch_out = ch_mid + ch_w / 2;
cap_r = ch_out + rim_wall;
slot_ang = slot_w / R * 180 / PI;      // ≈ 43° for 30 mm on Ø80

echo(str("Cap diameter ", 2 * cap_r, " mm; channel ", ch_w, " mm wide from Ø", 2 * ch_in, " to Ø", 2 * ch_out));

module body() {
    rotate_extrude()
        polygon([[0, 0], [cap_r - chamfer, 0], [cap_r, chamfer],
                 [cap_r, cap_t - chamfer], [cap_r - chamfer, cap_t], [0, cap_t]]);
}

module channel() {
    // runs from one edge of the back slot, round the front, to the other edge
    translate([0, 0, cap_t - channel_depth])
        rotate([0, 0, -90 + slot_ang / 2])
            rotate_extrude(angle = 360 - slot_ang)
                translate([ch_in, 0]) square([ch_w, channel_depth + e]);
}

module tie_rod() {
    translate([0, 0, -e]) cylinder(d = rod_d, h = cap_t + 2 * e, $fn = 32);
    translate([0, 0, -e]) cylinder(d = nut_af / cos(30), h = nut_h + e, $fn = 6);
}

module spine_socket() {
    translate([-spine_t / 2, -(spine_r0 + spine_len), cap_t - spine_depth])
        cube([spine_t, spine_len, spine_depth + e]);
}

module front_mark() {
    // small groove on the rim at the front centre, to line up with the template's front line
    translate([0, cap_r, -e]) cylinder(r = 0.8, h = cap_t + 2 * e, $fn = 16);
}

module cable_hole() {
    translate([cable_pos[0], cable_pos[1], -e]) cylinder(d = cable_d, h = cap_t + 2 * e, $fn = 48);
}

module vents() {
    for (x = vent_x)
        hull() for (y = vent_y)
            translate([x, y, -e]) cylinder(d = vent_w, h = cap_t + 2 * e, $fn = 24);
}

module cap(kind) {
    difference() {
        body();
        channel();
        tie_rod();
        spine_socket();
        front_mark();
        if (kind == "bottom") cable_hole();
        if (kind == "top") vents();
    }
}

if (part == "bottom") cap("bottom");
else if (part == "top") cap("top");
else if (part == "both") { translate([-(cap_r + 4), 0, 0]) cap("bottom"); translate([cap_r + 4, 0, 0]) cap("top"); }
else if (part == "test")
    // a 40° slice at the front: prints in minutes, checks the skin fit before ordering both caps
    intersection() {
        cap("bottom");
        rotate([0, 0, 70]) rotate_extrude(angle = 40) translate([ch_in - 6, 0]) square([cap_r - ch_in + 7, cap_t + 1]);
    }
