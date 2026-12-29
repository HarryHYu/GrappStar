// DRAW YOUR OWN ANCHOR. Free program: openscad.org
// Change ONLY the part called my_anchor(). F5 = look, F6 = make, F7 = save the STL.
// The knob, the hole for the thread and the ring marks are ready. It prints standing on the knob.
// Measures in millimetres. z = 0 is where your part starts, z = 75 is the tip (it goes into the sand).

module my_anchor() {
    // ---- change from here ------------------------------------------------
    cylinder(r = 5, h = 66, $fn = 40);                               // a stem
    for (a = [0, 120, 240]) rotate([0, 0, a])                        // three fins
        hull() {
            translate([0, -2.5, 20]) cube([6, 5, 36]);
            translate([0, -2.5, 34]) cube([14, 5, 22]);
        }
    translate([0, 0, 65.9]) cylinder(r1 = 5, r2 = 1.2, h = 9.1, $fn = 40);   // the point
    // ---- to here ---------------------------------------------------------
}

// ======================= do not change below ===============================
LEN = 75;  GRIP = 16;
module knob() difference() {
    union() {
        cylinder(r = 18, h = 4, $fn = 72);
        translate([0, 0, 3.95]) cylinder(r1 = 18, r2 = 7, h = 5.05, $fn = 72);
        translate([0, 0, 8.9]) cylinder(r = 7, h = GRIP - 8.85, $fn = 72);
    }
    translate([0, 0, -0.1]) cylinder(r1 = 11, r2 = 2, h = 8.6, $fn = 72);
    translate([0, 0, 12]) rotate([90, 0, 0]) cylinder(r = 1.8, h = 40, center = true, $fn = 32);
}
module neck() translate([0, 0, GRIP - 0.05]) cylinder(r1 = 7, r2 = 5, h = 3, $fn = 72);
// a ring mark every 10 mm: a shallow groove round whatever you drew
module marked() {
    difference() {
        my_anchor();
        for (k = [1 : 6]) translate([-60, -60, k * 10]) cube([120, 120, 0.8]);
    }
    for (k = [1 : 6]) translate([0, 0, k * 10 - 0.01]) linear_extrude(height = 0.82)
        offset(delta = -0.6) projection(cut = true) translate([0, 0, -(k * 10 + 0.4)]) my_anchor();
}
knob();
neck();
translate([0, 0, GRIP - 0.05]) marked();
