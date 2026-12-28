`default_nettype none

module tt_um_edgemac8 (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);

    // Opcode is given on uio_in[1:0]
    // 00 = LOAD_WEIGHT, 01 = MAC, 10 = ACTIVATE (ReLU), 11 = CLEAR
    wire [1:0] opcode = uio_in[1:0];

    reg signed [7:0]  weight;
    reg signed [15:0] acc;
    reg        [7:0]  result;

    wire signed [15:0] product = weight * $signed(ui_in);

    always @(posedge clk) begin
        if (!rst_n) begin
            weight <= 8'sd0;
            acc    <= 16'sd0;
            result <= 8'd0;
        end else if (ena) begin
            case (opcode)
                2'b00: weight <= $signed(ui_in);
                2'b01: acc    <= acc + product;
                2'b10: begin
                    if (acc < 0)
                        result <= 8'd0;
                    else if (acc > 255)
                        result <= 8'd255;
                    else
                        result <= acc[7:0];
                end
                2'b11: begin
                    acc    <= 16'sd0;
                    result <= 8'd0;
                end
            endcase
        end
    end

    assign uo_out  = result;
    assign uio_out = 8'b0;
    assign uio_oe  = 8'b0;

    wire _unused = &{uio_in[7:2], 1'b0};

endmodule
