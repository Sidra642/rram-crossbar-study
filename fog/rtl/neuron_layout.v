// Same logic as shift_mult.v + neuron.v, without "signed" declarations
module shift_mult (
    input  [15:0] x,
    input  [3:0]  sh,
    input         neg,
    input         zero,
    output [31:0] y
);
    wire [31:0] wide    = {{8{x[15]}}, x, 8'b0};        // sign-extend, Q16.16
    wire [3:0]  amount  = ~sh + 4'd1;                   // -sh
    wire [31:0] left    = wide << sh[2:0];
    wire [31:0] right   = $signed(wide) >>> amount;     // keeps the sign
    wire [31:0] shifted = sh[3] ? right : left;

    assign y = zero ? 32'd0 : (neg ? (32'd0 - shifted) : shifted);
endmodule

module neuron (
    input             clk,
    input             clear,
    input             valid,
    input      [31:0] bias,
    input      [15:0] x,
    input      [3:0]  sh1, sh2,
    input             neg1, neg2, zero1, zero2,
    output reg [31:0] acc
);
    wire [31:0] y1, y2;

    shift_mult term1 (.x(x), .sh(sh1), .neg(neg1), .zero(zero1), .y(y1));
    shift_mult term2 (.x(x), .sh(sh2), .neg(neg2), .zero(zero2), .y(y2));

    always @(posedge clk) begin
        if (clear)      acc <= bias;
        else if (valid) acc <= acc + y1 + y2;
    end
endmodule
