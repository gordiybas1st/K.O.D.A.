// Сборочный габарит стенда. Размеры в мм, ASSUMPTION, крепления после обмера.
base = [300,220,15];
post = [30,90,240];
hip_height = 195;
lever_length = 80;
module base_and_post() {
    color("silver") translate([-60,-110,-15]) cube(base);
    color("gray") translate([-45,-45,0]) cube(post);
}
module force_fixture() {
    translate([0,0,hip_height]) rotate([90,0,0]) cylinder(h=35,r=8,center=true,$fn=32);
    color("white") translate([0,-6,hip_height-5]) cube([lever_length,12,10]);
    color("orange") translate([lever_length-3,-3,25]) cube([6,6,hip_height-25]);
    color("gray") translate([lever_length-25,-25,0]) cube([50,50,25]);
}
base_and_post();
force_fixture();
