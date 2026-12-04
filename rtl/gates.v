`timescale 1ns / 1ps

module NOT (
    input  a,
    output y
);
  nand u0 (y, a, a);

endmodule

module AND (
    input  a,
    input  b,
    output y
);
  wire nand_out;
  nand (nand_out, a, b);

  NOT u0 (
      .a(nand_out),
      .y(y)
  );

endmodule

module OR (
    input  a,
    input  b,
    output y
);
  wire nota_out;
  wire notb_out;
  wire notab_out;

  NOT u_a (
      .a(a),
      .y(nota_out)
  );

  NOT u_b (
      .a(b),
      .y(notb_out)
  );

  AND u_ab (
      .a(nota_out),
      .b(notb_out),
      .y(notab_out)
  );

  NOT u0 (
      .a(notab_out),
      .y(y)
  );

endmodule

module OR8 (
    input  a,
    input  b,
    input  c,
    input  d,
    input  e,
    input  f,
    input  g,
    input  h,
    output y
);
  wire ab_out;
  wire cd_out;
  wire abcd_out;
  wire ef_out;
  wire gh_out;
  wire efgh_out;
  OR u_ab (
      .a(a),
      .b(b),
      .y(ab_out)
  );
  OR u_cd (
      .a(c),
      .b(d),
      .y(cd_out)
  );
  OR u_ef (
      .a(e),
      .b(f),
      .y(ef_out)
  );
  OR u_gh (
      .a(g),
      .b(h),
      .y(gh_out)
  );
  OR u_abcd (
      .a(ab_out),
      .b(cd_out),
      .y(abcd_out)
  );
  OR u_efgh (
      .a(ef_out),
      .b(gh_out),
      .y(efgh_out)
  );
  OR u_out (
      .a(abcd_out),
      .b(efgh_out),
      .y(y)
  );

endmodule

module XOR (
    input  a,
    input  b,
    output y
);
  wire nota_out;
  wire notb_out;
  wire nota_bout;
  wire notb_aout;


  NOT u_a (
      .a(a),
      .y(nota_out)
  );


  AND unota_b (
      .a(nota_out),
      .b(b),
      .y(nota_bout)
  );

  NOT u_b (
      .a(b),
      .y(notb_out)
  );

  AND unotb_a (
      .a(a),
      .b(notb_out),
      .y(notb_aout)
  );

  OR u0 (
      .a(nota_bout),
      .b(notb_aout),
      .y(y)
  );

endmodule


module MUX (
    input  a,
    input  b,
    input  sel,
    output y
);
  wire bsel_out;
  wire notsel_out;
  wire anotsel_out;

  AND u_bsel (
      .a(b),
      .b(sel),
      .y(bsel_out)
  );

  NOT u_notsel (
      .a(sel),
      .y(notsel_out)
  );

  AND u_anotsel (
      .a(a),
      .b(notsel_out),
      .y(anotsel_out)
  );


  OR u0 (
      .a(bsel_out),
      .b(anotsel_out),
      .y(y)
  );

endmodule

module DMUX (
    input  sel,
    input  in,
    output a,
    output b
);
  wire not_sel;

  NOT u_notsel (
      .a(sel),
      .y(not_sel)
  );

  AND u_notselin (
      .a(not_sel),
      .b(in),
      .y(a)
  );

  AND u_selin (
      .a(sel),
      .b(in),
      .y(b)
  );

endmodule

module DMUX4 (
    input [1:0] sel,
    input in,
    output a,
    output b,
    output c,
    output d
);
  wire lo_in;
  wire hi_in;
  DMUX u_split (
      .sel(sel[1]),
      .in (in),
      .a  (hi_in),
      .b  (lo_in)
  );

  DMUX u_ab (
      .sel(sel[0]),
      .in (hi_in),
      .a  (a),
      .b  (b)
  );
  DMUX u_cd (
      .sel(sel[0]),
      .in (lo_in),
      .a  (c),
      .b  (d)
  );

endmodule

module DMUX8 (
    input [2:0] sel,
    input in,
    output a,
    output b,
    output c,
    output d,
    output e,
    output f,
    output g,
    output h
);
  wire lo1_in;
  wire lo2_in;
  wire hi1_in;
  wire hi2_in;
  DMUX4 u_split (
      .sel(sel[2:1]),
      .in (in),
      .a  (hi1_in),
      .b  (hi2_in),
      .c  (lo1_in),
      .d  (lo2_in)
  );

  DMUX u_ab (
      .sel(sel[0]),
      .in (hi1_in),
      .a  (a),
      .b  (b)
  );
  DMUX u_cd (
      .sel(sel[0]),
      .in (hi2_in),
      .a  (c),
      .b  (d)
  );

  DMUX u_ef (
      .sel(sel[0]),
      .in (lo1_in),
      .a  (e),
      .b  (f)
  );
  DMUX u_gh (
      .sel(sel[0]),
      .in (lo2_in),
      .a  (g),
      .b  (h)
  );
endmodule
