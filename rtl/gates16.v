`timescale 1ns / 1ps

module NOT16 (
    input  [15:0] a,
    output [15:0] y
);
  genvar i;
  generate
    for (i = 0; i < 16; i = i + 1) begin : gen_not
      NOT u_not (
          .a(a[i]),
          .y(y[i])
      );
    end
  endgenerate
endmodule

module AND16 (
    input  [15:0] a,
    input  [15:0] b,
    output [15:0] y
);
  genvar i;
  generate
    for (i = 0; i < 16; i = i + 1) begin : gen_and
      AND u_and (
          .a(a[i]),
          .b(b[i]),
          .y(y[i])
      );
    end
  endgenerate
endmodule

module OR16 (
    input  [15:0] a,
    input  [15:0] b,
    output [15:0] y
);
  genvar i;
  generate
    for (i = 0; i < 16; i = i + 1) begin : gen_or
      OR u_or (
          .a(a[i]),
          .b(b[i]),
          .y(y[i])
      );
    end
  endgenerate
endmodule

module XOR16 (
    input  [15:0] a,
    input  [15:0] b,
    output [15:0] y
);
  genvar i;
  generate
    for (i = 0; i < 16; i = i + 1) begin : gen_xor
      XOR u_xor (
          .a(a[i]),
          .b(b[i]),
          .y(y[i])
      );
    end
  endgenerate
endmodule

module MUX16 (
    input  [15:0] a,
    input  [15:0] b,
    input         sel,
    output [15:0] y
);
  genvar i;
  generate
    for (i = 0; i < 16; i = i + 1) begin : gen_mux16
      MUX u_mux (
          .a  (a[i]),
          .b  (b[i]),
          .sel(sel),
          .y  (y[i])
      );
    end
  endgenerate
endmodule

module MUX4_16 (
    input  [15:0] a,
    input  [15:0] b,
    input  [15:0] c,
    input  [15:0] d,
    input  [ 1:0] sel,
    output [15:0] y
);
  wire [15:0] ab_out;
  wire [15:0] cd_out;
  MUX16 u_ab (
      .a  (a),
      .b  (b),
      .sel(sel[0]),
      .y  (ab_out)
  );

  MUX16 u_cd (
      .a  (c),
      .b  (d),
      .sel(sel[0]),
      .y  (cd_out)
  );

  MUX16 u_out (
      .a  (ab_out),
      .b  (cd_out),
      .sel(sel[1]),
      .y  (y)
  );

endmodule

module MUX8_16 (
    input  [15:0] a,
    input  [15:0] b,
    input  [15:0] c,
    input  [15:0] d,
    input  [15:0] e,
    input  [15:0] f,
    input  [15:0] g,
    input  [15:0] h,
    input  [ 2:0] sel,
    output [15:0] y
);
  wire [15:0] abcd_out;
  wire [15:0] efgh_out;

  MUX4_16 u_abcd (
      .a  (a),
      .b  (b),
      .c  (c),
      .d  (d),
      .sel(sel[1:0]),
      .y  (abcd_out)
  );

  MUX4_16 u_efgh (
      .a  (e),
      .b  (f),
      .c  (g),
      .d  (h),
      .sel(sel[1:0]),
      .y  (efgh_out)
  );

  MUX16 u_out (
      .a  (abcd_out),
      .b  (efgh_out),
      .sel(sel[2]),
      .y  (y)
  );

endmodule


