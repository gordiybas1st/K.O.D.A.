// Компоновочный макет в миллиметрах. Без посадок, сверления и допуска к печати.
thigh = 85;
shin = 95;
offset = 35;
hip_angle = 25;
knee_angle = 50;
servo_box = [40,20,40]; // заменяется обмером партии
module link(length) {
    hull() for(z=[0,-length]) translate([0,0,z]) sphere(r=8,$fn=32);
}
color("black") cube(servo_box,center=true);
translate([0,offset,0]) rotate([0,-hip_angle,0]) {
    color("white") link(thigh);
    translate([0,0,-thigh]) rotate([0,knee_angle,0]) {
        color("gray") link(shin);
        translate([0,0,-shin]) color("black") sphere(r=13,$fn=32);
    }
}
