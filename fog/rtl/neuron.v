// One neuron: adds one weighted input per clock
module neuron (
    input                clk,
    input                clear,     // start a new sum from the bias
    input                valid,     // add the current input
    input  signed [31:0] bias,      // Q16.16
    input  signed [15:0] x,         // Q8.8
    input  signed [3:0]  sh1, sh2,
    input                neg1, neg2, zero1, zero2,
    output reg signed [31:0] acc    // Q16.16
);
    wire signed [31:0] y1, y2;

    shift_mult term1 (.x(x), .sh(sh1), .neg(neg1), .zero(zero1), .y(y1));
    shift_mult term2 (.x(x), .sh(sh2), .neg(neg2), .zero(zero2), .y(y2));

    always @(posedge clk) begin
        if (clear)      acc <= bias;
        else if (valid) acc <= acc + y1 + y2;
    end
endmodule
