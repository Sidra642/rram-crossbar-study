`timescale 1ns/1ns
// Runs the 27-16-1 network on one shared neuron and compares with Python
module tb_network;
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

    integer w[0:447][0:5];          // 16*27 + 16 weights
    integer biases[0:16];
    integer in[0:26], h[0:15];
    integer fw, fb, fs, i, j, k, r, value, expected;
    integer total = 0, mismatches = 0, freezes = 0;

    task start(input integer b);
        begin
            @(negedge clk); clear = 1; valid = 0; bias = b;
        end
    endtask

    task send(input integer xv, input integer n);
        begin
            @(negedge clk); clear = 0; valid = 1; x = xv;
            sh1 = w[n][0]; neg1 = w[n][1]; zero1 = w[n][2];
            sh2 = w[n][3]; neg2 = w[n][4]; zero2 = w[n][5];
        end
    endtask

    initial begin
        fw = $fopen("data/weights.txt", "r");
        fb = $fopen("data/biases.txt", "r");
        fs = $fopen("data/samples.txt", "r");
        if (fw == 0 || fb == 0 || fs == 0) begin
            $display("Cannot open data files. Run export_rtl.py first."); $finish;
        end
        for (i = 0; i < 448; i = i + 1)
            for (k = 0; k < 6; k = k + 1) begin
                r = $fscanf(fw, "%d", value); w[i][k] = value;
            end
        for (i = 0; i < 17; i = i + 1) begin
            r = $fscanf(fb, "%d", value); biases[i] = value;
        end

        r = $fscanf(fs, "%d", value);
        while (r == 1) begin
            in[0] = value;
            for (i = 1; i < 27; i = i + 1) begin
                r = $fscanf(fs, "%d", value); in[i] = value;
            end
            r = $fscanf(fs, "%d", expected);

            for (j = 0; j < 16; j = j + 1) begin        // hidden layer
                start(biases[j]);
                for (i = 0; i < 27; i = i + 1) send(in[i], j*27 + i);
                @(negedge clk); valid = 0;
                value = (acc > 0) ? (acc >>> 8) : 0;    // ReLU, back to Q8.8
                h[j] = (value > 32767) ? 32767 : value;
            end

            start(biases[16]);                          // output neuron
            for (i = 0; i < 16; i = i + 1) send(h[i], 432 + i);
            @(negedge clk); valid = 0;

            total = total + 1;
            if (acc > 0) freezes = freezes + 1;
            if (acc !== expected) mismatches = mismatches + 1;
            r = $fscanf(fs, "%d", value);
        end

        $display("windows = %0d, freeze decisions = %0d, mismatches = %0d",
                 total, freezes, mismatches);
        if (total > 0 && mismatches == 0) $display("PASS"); else $display("FAIL");
        $finish;
    end
endmodule
