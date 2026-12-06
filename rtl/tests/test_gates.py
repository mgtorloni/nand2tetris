import cocotb
from cocotb.types import LogicArray
from cocotb.triggers import Timer
from itertools import islice, product
from collections.abc import Iterable
import random

all_16bit_ints = range(1 << 16)
rng = random.Random(42)
sample_a = rng.sample(all_16bit_ints, 20)
sample_b = rng.sample(all_16bit_ints, 20)
sample_c = rng.sample(all_16bit_ints, 20)
sample_d = rng.sample(all_16bit_ints, 20)
sample_e = rng.sample(all_16bit_ints, 20)
sample_f = rng.sample(all_16bit_ints, 20)
sample_g = rng.sample(all_16bit_ints, 20)
sample_h = rng.sample(all_16bit_ints, 20)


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


# --- gates.v ---


@cocotb.test()
@cocotb.parametrize(("case", [(0, 1), (1, 0)]))
async def test_NOT(dut, case: tuple[int, int]):
    a_val, expected_out = case
    dut.a.value = a_val
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out} when a = {a_val}, got {dut.y.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        "case",
        [
            (1, 0, 0),
            (0, 1, 0),
            (1, 1, 1),
            (0, 0, 0),
        ],
    )
)
async def test_AND(dut, case: tuple[int, int, int]):
    a_val, b_val, expected_out = case
    dut.a.value = a_val
    dut.b.value = b_val
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out} when a = {a_val} and b = {b_val}, got {dut.y.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        "case",
        [
            (1, 0, 1),
            (0, 1, 1),
            (1, 1, 1),
            (0, 0, 0),
        ],
    )
)
async def test_OR(dut, case: tuple[int, int, int]):
    a_val, b_val, expected_out = case
    dut.a.value = a_val
    dut.b.value = b_val
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out} when a = {a_val} and b = {b_val}, got {dut.y.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    ("case", [(v, int(v != 0)) for v in range(256)]),
)
async def test_OR8(dut, case):
    in_val, expected_out = case
    getattr(
        dut, "in"
    ).value = (
        in_val  # in is a special keyword so we need to do this instead of dut.in.value
    )
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out} when in = {in_val}, got {dut.y.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        "case",
        [
            (1, 0, 1),
            (0, 1, 1),
            (1, 1, 0),
            (0, 0, 0),
        ],
    )
)
async def test_XOR(dut, case: tuple[int, int, int]):
    a_val, b_val, expected_out = case
    dut.a.value = a_val
    dut.b.value = b_val
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out} when a = {a_val} and b = {b_val}, got {dut.y.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        "case",
        [
            (1, 0, 0, 1),
            (0, 1, 0, 0),
            (1, 1, 0, 1),
            (0, 0, 0, 0),
            # ============
            (1, 0, 1, 0),
            (0, 1, 1, 1),
            (1, 1, 1, 1),
            (0, 0, 1, 0),
        ],
    )
)
async def test_MUX(dut, case: tuple[int, int, int, int]):
    a_val, b_val, sel_val, expected_out = case
    dut.a.value = a_val
    dut.b.value = b_val
    dut.sel.value = sel_val
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out} when a = {a_val}, b = {b_val} and sel= {sel_val}, got {dut.y.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        "case",
        [
            (1, 0, 0, 0),
            (0, 1, 1, 0),
            (1, 1, 0, 1),
            (0, 0, 0, 0),
        ],
    )
)
async def test_DMUX(dut, case: tuple[int, int, int, int]):
    sel_val, in_val, a_out, b_out = case
    dut.sel.value = sel_val
    getattr(
        dut, "in"
    ).value = (
        in_val  # in is a special keyword so we need to do this instead of dut.in.value
    )
    await Timer(1, unit="ns")
    assert int(dut.a.value) == a_out and int(dut.b.value) == b_out, (
        f"Expected a = {a_out} and b = {b_out} when sel = {sel_val} and  in = {in_val}, got a = {dut.a.value} and b = {dut.b.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        (
            "case",
            exhaustive_cases(
                ((0, 1), (1, 0), (1, 1), (0, 0)),
                (0, 1),
                expression=lambda sel, in_val: (
                    (in_val, 0, 0, 0)
                    if (sel == (0, 0))
                    else (0, in_val, 0, 0)
                    if (sel == (0, 1))
                    else (0, 0, in_val, 0)
                    if (sel == (1, 0))
                    else (0, 0, 0, in_val)
                ),
            ),
        )
    )
)
async def test_DMUX4(dut, case):
    sel_val, in_val, out = case
    a_out, b_out, c_out, d_out = out
    dut.sel.value = LogicArray(sel_val)
    getattr(
        dut, "in"
    ).value = (
        in_val  # in is a special keyword so we need to do this instead of dut.in.value
    )
    await Timer(1, unit="ns")
    assert (
        int(dut.a.value) == a_out
        and int(dut.b.value) == b_out
        and int(dut.c.value) == c_out
        and int(dut.d.value) == d_out
    ), (
        f"Expected a = {a_out}, b = {b_out}, c = {c_out} and d = {d_out} when sel = {sel_val} and in = {in_val}, got a = {dut.a.value}, b = {dut.b.value}, c = {dut.c.value}, d = {dut.d.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        (
            "case",
            exhaustive_cases(
                (
                    (0, 0, 1),
                    (0, 1, 0),
                    (0, 1, 1),
                    (1, 0, 1),
                    (1, 0, 0),
                    (1, 1, 0),
                    (0, 0, 0),
                    (1, 1, 1),
                ),
                (0, 1),
                expression=lambda sel, in_val: (
                    (in_val, 0, 0, 0, 0, 0, 0, 0)
                    if (sel == (0, 0, 0))
                    else (0, in_val, 0, 0, 0, 0, 0, 0)
                    if (sel == (0, 0, 1))
                    else (0, 0, in_val, 0, 0, 0, 0, 0)
                    if (sel == (0, 1, 0))
                    else (0, 0, 0, in_val, 0, 0, 0, 0)
                    if (sel == (0, 1, 1))
                    else (0, 0, 0, 0, in_val, 0, 0, 0)
                    if (sel == (1, 0, 0))
                    else (0, 0, 0, 0, 0, in_val, 0, 0)
                    if (sel == (1, 0, 1))
                    else (0, 0, 0, 0, 0, 0, in_val, 0)
                    if (sel == (1, 1, 0))
                    else (0, 0, 0, 0, 0, 0, 0, in_val)
                ),
            ),
        )
    )
)
async def test_DMUX8(dut, case):
    sel_val, in_val, out = case
    a_out, b_out, c_out, d_out, e_out, f_out, g_out, h_out = out
    dut.sel.value = LogicArray(sel_val)
    getattr(
        dut, "in"
    ).value = (
        in_val  # in is a special keyword so we need to do this instead of dut.in.value
    )
    await Timer(1, unit="ns")
    assert (
        int(dut.a.value) == a_out
        and int(dut.b.value) == b_out
        and int(dut.c.value) == c_out
        and int(dut.d.value) == d_out
        and int(dut.e.value) == e_out
        and int(dut.f.value) == f_out
        and int(dut.g.value) == g_out
        and int(dut.h.value) == h_out
    ), (
        f"Expected a = {a_out}, b = {b_out}, c = {c_out}, d = {d_out}, e = {e_out}, f = {f_out}, g = {g_out}, h= {h_out} when sel = {sel_val} and in = {in_val}, got a = {dut.a.value}, b = {dut.b.value}, c = {dut.c.value}, d = {dut.d.value}, e = {dut.e.value}, f = {dut.f.value}, g = {dut.g.value}, h = {dut.h.value}"
    )


# --- gates15.v ---


@cocotb.test()
@cocotb.parametrize(
    ("case", random_cases(sample_a, expression=lambda a: 0xFFFF - a))
)  # By the way this only works because sample_a is always unsigned. In this case we have that if a bit of a is 0 then 1-0 = 1 so we flipped from 0 to 1 and we flip from one to 0 similarly. If we know that a might be signed we could instead do 0xFFFF-(a & 0xFFFF) the masking here is necessary because python is unusual in a way that it will put an arbitrary amount of 1s in front of negative numbers, (-5 = ...111111011) so subtracting naively the way we are doing would add instead and lead to overflown bits. For 16 bits -5 becomes 1111_1111_1111_1011 and 1111_1111_1111_1111 - 1111_1111_1111_1011 = 0000_0000_0000_0100 = 4
async def test_NOT16(dut, case):
    a_val, expected_out = case
    dut.a.value = a_val
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out:b} when a = {a_val:b}, got {dut.y.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (("case", random_cases(sample_a, sample_b, expression=lambda a, b: a & b)))
)
async def test_AND16(dut, case):
    a_val, b_val, expected_out = case
    dut.a.value = a_val
    dut.b.value = b_val
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out:b} when a = {a_val:b} and b = {b_val:b}, got {dut.y.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (("case", random_cases(sample_a, sample_b, expression=lambda a, b: a | b)))
)
async def test_OR16(dut, case):
    a_val, b_val, expected_out = case
    dut.a.value = a_val
    dut.b.value = b_val
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out:b} when a = {a_val:b} and b = {b_val:b}, got {dut.y.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (("case", random_cases(sample_a, sample_b, expression=lambda a, b: a ^ b)))
)
async def test_XOR16(dut, case):
    a_val, b_val, expected_out = case
    dut.a.value = a_val
    dut.b.value = b_val
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out:b} when a = {a_val:b} and b = {b_val:b}, got {dut.y.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        (
            "case",
            random_cases(
                sample_a,
                sample_b,
                (0, 1),
                expression=lambda a, b, sel: a if (sel == 0) else b,
            ),
        )
    )
)
async def test_MUX16(dut, case):
    a_val, b_val, sel_val, expected_out = case
    dut.a.value = a_val
    dut.b.value = b_val
    dut.sel.value = sel_val
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out:b} when a = {a_val:b}, b = {b_val:b} and sel= {sel_val}, got {dut.y.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        (
            "case",
            random_cases(
                sample_a,
                sample_b,
                sample_c,
                sample_d,
                ((0, 0), (0, 1), (1, 0), (1, 1)),
                expression=lambda a, b, c, d, sel: (
                    a
                    if (sel == (0, 0))
                    else b
                    if (sel == (0, 1))
                    else c
                    if (sel == (1, 0))
                    else d
                ),
            ),
        )
    )
)
async def test_MUX4_16(dut, case):
    a_val, b_val, c_val, d_val, sel_val, expected_out = case
    dut.a.value = a_val
    dut.b.value = b_val
    dut.c.value = c_val
    dut.d.value = d_val
    dut.sel.value = LogicArray(sel_val)
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out:b} when a = {a_val:b}, b = {b_val:b}, c = {c_val:b}, d = {d_val:b} and sel= {sel_val}, got {dut.y.value}"
    )


@cocotb.test()
@cocotb.parametrize(
    (
        (
            "case",
            random_cases(
                sample_a,
                sample_b,
                sample_c,
                sample_d,
                sample_e,
                sample_f,
                sample_g,
                sample_h,
                (
                    (0, 0, 1),
                    (0, 1, 0),
                    (0, 1, 1),
                    (1, 0, 1),
                    (1, 0, 0),
                    (1, 1, 0),
                    (0, 0, 0),
                    (1, 1, 1),
                ),
                expression=lambda a, b, c, d, e, f, g, h, sel: (
                    a
                    if (sel == (0, 0, 0))
                    else b
                    if (sel == (0, 0, 1))
                    else c
                    if (sel == (0, 1, 0))
                    else d
                    if (sel == (0, 1, 1))
                    else e
                    if (sel == (1, 0, 0))
                    else f
                    if (sel == (1, 0, 1))
                    else g
                    if (sel == (1, 1, 0))
                    else h
                ),
            ),
        )
    )
)
async def test_MUX8_16(dut, case):
    a_val, b_val, c_val, d_val, e_val, f_val, g_val, h_val, sel_val, expected_out = case
    dut.a.value = a_val
    dut.b.value = b_val
    dut.c.value = c_val
    dut.d.value = d_val
    dut.e.value = e_val
    dut.f.value = f_val
    dut.g.value = g_val
    dut.h.value = h_val
    dut.sel.value = LogicArray(sel_val)
    await Timer(1, unit="ns")
    assert int(dut.y.value) == expected_out, (
        f"Expected {expected_out:b} when a = {a_val:b}, b = {b_val:b}, c = {c_val:b}, d = {d_val:b}, e = {e_val:b}, f = {f_val:b}, g = {g_val:b}, h = {h_val:b} and sel= {sel_val}, got {dut.y.value}"
    )
