// Multiply x by +/- 2^sh using only a shift
module shift_mult (
    input  signed [15:0] x,     // Q8.8: real value x 256
    input  signed [3:0]  sh,    // exponent, -8 to 7
    input                neg,   // weight is negative
    input                zero,  // weight is zero
    output reg signed [31:0] y  // Q16.16: real value x 65536
);
    reg signed [31:0] wide, shifted;

    always @* begin
        wide = x;
        wide = wide <<< 8;                 // add 8 fraction bits
        if (sh >= 0) shifted = wide <<< sh;
        else         shifted = wide >>> (-sh);

        if (zero)     y = 0;
        else if (neg) y = -shifted;
        else          y = shifted;
    end
endmodule
