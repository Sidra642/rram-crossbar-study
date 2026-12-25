`timescale 1ns/1ns
module tb_neuron;
    reg clk = 0, clear = 0, valid = 0;
    reg signed [31:0] bias;
    reg signed [15:0] x;
    reg signed [3:0]  sh1, sh2;
    reg neg1, neg2, zero1, zero2;
    wire signed [31:0] acc;

    neuron dut (.clk(clk), .clear(clear), .valid(valid), .bias(bias), .x(x),
                .sh1(sh1), .sh2(sh2), .neg1(neg1), .neg2(neg2),
                .zero1(zero1), .zero2(zero2), .acc(acc));

    always #5 clk = ~clk;

    task send(input real xr, input integer a, input na, input za,
              input integer b, input nb, input zb);
        begin
            @(negedge clk);
            clear = 0; valid = 1; x = $rtoi(xr * 256);
            sh1 = a; neg1 = na; zero1 = za;
            sh2 = b; neg2 = nb; zero2 = zb;
        end
    endtask

    initial begin
        @(negedge clk); clear = 1; bias = 32768;    // bias = 0.5
        send( 2.0, -1, 0, 0,  -2, 0, 0);            // weight  0.75
        send( 4.0, -2, 1, 0,   0, 0, 1);            // weight -0.25
        send(-3.0,  0, 0, 0,   0, 0, 1);            // weight  1
        @(negedge clk); valid = 0;
        $display("sum = %f (expected -2.000000)", $itor(acc) / 65536.0);
        if (acc == -131072) $display("PASS");
        else                $display("FAIL");
        $finish;
    end
endmodule
