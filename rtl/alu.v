`timescale 1ns / 1ps

module ALU (
    input [15:0] x,
    input [15:0] y,
    input zx,
    input zy,
    input nx,
    input ny,
    input f,
    input no,
    output [15:0] out,
    output zr,
    output ng
);
  wire [15:0] x1_preset;
  wire [15:0] notx1_preset;
  wire [15:0] x2_preset;

  wire [15:0] y1_preset;
  wire [15:0] noty1_preset;
  wire [15:0] y2_preset;

  wire [15:0] preset_add;
  wire [15:0] preset_and;
  wire [15:0] add_or_and_xy;
  wire [15:0] not_add_or_and_xy;

  wire bus1_out_is_not_0;
  wire bus2_out_is_not_0;
  wire out_is_not_0;

  MUX16 u1_prex (
      .a  (x),
      .b  (16'b0),
      .sel(zx),
      .y  (x1_preset)
  );
  NOT16 u1_notprex (
      .a(x1_preset),
      .y(notx1_preset)
  );
  MUX16 u2_prex (
      .a  (x1_preset),
      .b  (notx1_preset),
      .sel(nx),
      .y  (x2_preset)
  );

  MUX16 u1_prey (
      .a  (y),
      .b  (16'b0),
      .sel(zy),
      .y  (y1_preset)
  );
  NOT16 u1_notprey (
      .a(y1_preset),
      .y(noty1_preset)
  );
  MUX16 u2_prey (
      .a  (y1_preset),
      .b  (noty1_preset),
      .sel(ny),
      .y  (y2_preset)
  );

  ADDER16 u_x2y2_add (
      .a  (x2_preset),
      .b  (y2_preset),
      .sum(preset_add)
  );
  AND16 u_x2y2_and (
      .a(x2_preset),
      .b(y2_preset),
      .y(preset_and)
  );
  MUX16 u_x2y2_add_and (
      .a(preset_and),
      .b(preset_add),
      .sel(f),  // if f is 0 we want to and since the book says if f then out = x+y
      .y(add_or_and_xy)
  );

  NOT16 u_not_add_or_and (
      .a(add_or_and_xy),
      .y(not_add_or_and_xy)
  );

  MUX16 u_post_set_out (
      .a  (add_or_and_xy),
      .b  (not_add_or_and_xy),
      .sel(no),
      .y  (out)
  );
  assign ng = out[15];

  OR8 u1_is_not_0 (
      .in(out[15:8]),
      .y (bus1_out_is_not_0)
  );
  OR8 u2_is_not_0 (
      .in(out[7:0]),
      .y (bus2_out_is_not_0)
  );

  OR u_is_not_0 (
      .a(bus1_out_is_not_0),
      .b(bus2_out_is_not_0),
      .y(out_is_not_0)
  );
  NOT u_out_is_0 (
      .in(out_is_not_0),
      .y (zr)
  );

endmodule
