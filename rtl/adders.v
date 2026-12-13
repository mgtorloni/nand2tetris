module HALF_ADDER (
    input  a,
    input  b,
    output carry,
    output sum
);
  AND u_carry (
      .a(a),
      .b(b),
      .y(carry)
  );
  XOR u_sum (
      .a(a),
      .b(b),
      .y(sum)
  );

endmodule


module FULL_ADDER (
    input  a,
    input  b,
    input  c,
    output carry,
    output sum
);
  wire carry_ab;
  wire carry_abc;
  wire sum_ab;

  HALF_ADDER u_ab (
      .a(a),
      .b(b),
      .carry(carry_ab),
      .sum(sum_ab)
  );

  HALF_ADDER u_abc (
      .a(sum_ab),
      .b(c),
      .carry(carry_abc),
      .sum(sum)
  );

  OR u_carries (
      .a(carry_ab),
      .b(carry_abc),
      .y(carry)
  );

endmodule

module ADDER16 (
    input  [15:0] a,
    input  [15:0] b,
    output [15:0] sum

);
  wire [16:0] carry;
  assign carry[0] = 1'b0;

  genvar i;
  generate
    for (i = 0; i < 16; i = i + 1) begin : gen_add
      FULL_ADDER u_add (
          .a(a[i]),
          .b(b[i]),
          .c(carry[i]),
          .carry(carry[i+1]),
          .sum(sum[i])
      );
    end
  endgenerate
endmodule

module INCREMENTER (
    input  [15:0] in,
    output [15:0] y
);
  ADDER16 u_out (
      .a(in),
      .b(16'b0000000000000001),
      .sum(y)
  );
endmodule
