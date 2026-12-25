`timescale 1ns/1ns
module tb_shift_mult;
    reg signed [15:0] x;
    reg signed [3:0]  sh;
    reg neg, zero;
    wire signed [31:0] y;
    integer errors = 0;

    shift_mult dut (.x(x), .sh(sh), .neg(neg), .zero(zero), .y(y));

    task check(input real xr, input integer s, input n, input z, input real expected);
        begin
            x = $rtoi(xr * 256); sh = s; neg = n; zero = z;
            #1;
            $display("x=%6.2f sh=%3d -> %8.4f (expected %8.4f)",
                     xr, s, $itor(y) / 65536.0, expected);
            if ($itor(y) / 65536.0 != expected) errors = errors + 1;
        end
    endtask

    initial begin
        check( 3.0, -2, 0, 0,  0.75);
        check( 3.0, -2, 1, 0, -0.75);
        check(-2.0,  1, 0, 0, -4.0);
        check( 5.0,  0, 0, 1,  0.0);
        check( 1.0, -8, 0, 0,  0.00390625);
        $display("errors = %0d", errors);
        $finish;
    end
endmodule
