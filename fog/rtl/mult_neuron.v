// Same neuron with an 8-bit weight and a real multiplier
module mult_neuron (
    input                clk,
    input                clear,
    input                valid,
    input  signed [31:0] bias,
    input  signed [15:0] x,
    input  signed [7:0]  w,
    output reg signed [31:0] acc
);
    wire signed [23:0] product = x * w;

    always @(posedge clk) begin
        if (clear)      acc <= bias;
        else if (valid) acc <= acc + product;
    end
endmodule
