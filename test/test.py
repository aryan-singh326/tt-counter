import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge


@cocotb.test()
async def test_counter(dut):
    cocotb.start_soon(Clock(dut.clk, 20, unit="ns").start())  # 50 MHz

    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0

    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    await FallingEdge(dut.clk)
    assert dut.uo_out.value == 0, "counter should be 0 in reset"
    dut.rst_n.value = 1

    # 300 clocks also checks the wrap from 255 back to 0
    for i in range(1, 301):
        await FallingEdge(dut.clk)
        assert dut.uo_out.value == i % 256, f"wrong count at clock {i}"

@cocotb.test()
async def test_pause(dut):
    cocotb.start_soon(Clock(dut.clk, 20, unit="ns").start())

    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0

    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1

    # Count normally up to 10
    for _ in range(10):
        await FallingEdge(dut.clk)
    assert dut.uo_out.value == 10, "should have counted to 10"

    # Pause: the count must stay at 10 on every clock
    dut.ui_in.value = 1
    for _ in range(20):
        await FallingEdge(dut.clk)
        assert dut.uo_out.value == 10, "count changed while paused"

    # Resume: it must carry on from 10, not restart
    dut.ui_in.value = 0
    await FallingEdge(dut.clk)
    assert dut.uo_out.value == 11, "should resume from 10"