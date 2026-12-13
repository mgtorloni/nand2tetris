from itertools import product
import random
import cocotb
from cocotb.triggers import Timer


all_16bit_ints = range(1 << 16)
rng = random.Random(42)
sample_a = rng.sample(all_16bit_ints, 20)
sample_b = rng.sample(all_16bit_ints, 20)


def exhaustive_cases(*pools, expression):
    cases = []
    for inputs in product(*pools):
        cases.append((*inputs, expression(*inputs)))
    return cases


def random_cases(*pools, expression, count=200):
    cases = []
    for _ in range(count):
        inputs = [rng.choice(pool) for pool in pools]
        cases.append((*inputs, expression(*inputs)))
    return cases


@cocotb.test()
@cocotb.parametrize(
    (
        "case",
        [(0, 0, 0, 0), (0, 1, 0, 1), (1, 0, 0, 1), (1, 1, 1, 0)],
    )
)
async def test_HALF_ADDER(dut, case: tuple[int, int, int, int]):
    a_val, b_val, expected_carry, expected_sum = case
    dut.a.value = a_val
    dut.b.value = b_val

    await Timer(1, unit="ns")
    assert (
        int(dut.carry.value) == expected_carry
        and int(dut.sum.value) == expected_sum
        and len(dut.sum.value) == 1
    ), (
        f"Expected carry = {expected_carry} and sum = {expected_sum} when a = {a_val}, b = {b_val}, got carry = {dut.carry.value} and sum = {dut.sum.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        "case",
        [
            (0, 0, 0, 0, 0),
            (0, 0, 1, 0, 1),
            (0, 1, 0, 0, 1),
            (0, 1, 1, 1, 0),
            (1, 0, 0, 0, 1),
            (1, 0, 1, 1, 0),
            (1, 1, 0, 1, 0),
            (1, 1, 1, 1, 1),
        ],
    )
)
async def test_FULL_ADDER(dut, case: tuple[int, int, int, int, int]):
    a_val, b_val, c_val, expected_carry, expected_sum = case
    dut.a.value = a_val
    dut.b.value = b_val
    dut.c.value = c_val

    await Timer(1, unit="ns")
    assert (
        int(dut.carry.value) == expected_carry
        and int(dut.sum.value) == expected_sum
        and len(dut.carry.value) == 1
        and len(dut.sum.value) == 1
    ), (
        f"Expected carry = {expected_carry} and sum = {expected_sum} when a = {a_val}, b = {b_val}, c = {c_val}, got carry = {dut.carry.value} and sum = {dut.sum.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        "case",
        random_cases(sample_a, sample_b, expression=lambda a, b: a + b),
    )
)
async def test_ADDER16(dut, case: tuple[int, int, int]):
    a_val, b_val, expected_sum = case
    dut.a.value = a_val
    dut.b.value = b_val

    await Timer(1, unit="ns")
    assert int(dut.sum.value) == expected_sum & 0xFFFF and len(dut.sum.value) == 16, (
        f"Expected sum = {expected_sum} when a = {a_val}, b = {b_val}, got sum = {int(dut.sum.value)}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        "case",
        exhaustive_cases((range(1 << 16)), expression=lambda a: a + 1),
    )
)
async def test_INCREMENTER(dut, case: tuple[int, int]):
    in_val, expected_sum = case
    getattr(
        dut, "in"
    ).value = (
        in_val  # in is a special keyword so we need to do this instead of dut.in.value
    )

    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_sum & 0xFFFF and len(dut.y.value) == 16, (
        f"Expected sum = {expected_sum} when a = {in_val}, got and sum = {dut.y.value}"
    )
