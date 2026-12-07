from time import perf_counter

import matplotlib.pyplot as graph


def count_naive(a: int, b: int, c: int) -> int:
    count = 0

    for y in range(b):
        residue = 1
        for _ in range(y):
            residue = (residue * a) % b

        if residue == c:
            count += 1

    return count


def count_fastpow(a: int, b: int, c: int) -> int:
    count = 0

    for y in range(b):
        residue = pow(a, y, b)
        if residue == c:
            count += 1

    return count


def count_iter(a: int, b: int, c: int) -> int:
    count = 0
    residue = 1

    for y in range(b):
        if residue == c:
            count += 1

        if y < b - 1:
            residue = (residue * a) % b

    return count


def task_6_1():
    cases = [
        (2, 7, 4, 2),
        (2, 7, 3, 0),
        (3, 11, 1, 3),
        (0, 7, 0, 6),
        (0, 7, 1, 1),
    ]

    for a, b, c, expected in cases:
        n_naive = count_naive(a, b, c)
        n_fastpow = count_fastpow(a, b, c)
        n_iter = count_iter(a, b, c)

        assert n_naive == n_fastpow == n_iter == expected


def task_6_2():
    b_values = [100, 300, 1000, 3000, 10000]
    funcs = [count_naive, count_fastpow, count_iter]
    time = {}

    for f in funcs:
        f_time = []
        for b in b_values:
            time_start = perf_counter()
            f(2, b, 1)
            diff_time = perf_counter() - time_start
            f_time.append(diff_time)

        time[f.__name__] = f_time
    graph.figure()
    for name, f_time in time.items():
        graph.loglog(b_values, f_time, marker="o", label=name)

    graph.xlabel("Модуль b")
    graph.ylabel("Время, с")
    graph.legend()
    graph.grid(True)
    graph.show()


def sensitivity(p, q, n, n_new):
    a, b, c = p
    a_new, b_new, c_new = q
    out = abs(n_new - n) / max(abs(n), 1)
    input = max(
        abs(a_new - a) / max(abs(a), 1),
        abs(b_new - b) / max(abs(b), 1),
        abs(c_new - c) / max(abs(c), 1),
    )
    return 0 if input == 0 else out / input


def task_7_kappa(a, b, c, func):
    p = (a, b, c)
    n = func(a, b, c)

    disturb = [
        ((a - 1) % b, b, c),
        ((a + 1) % b, b, c),
        (a, b, (c - 1) % b),
        (a, b, (c + 1) % b),
    ]

    if b > 2:
        disturb.append((a % (b - 1), b - 1, c % (b - 1)))

    disturb.append((a % (b + 1), b + 1, c % (b + 1)))

    cur_max = 0.0
    for q in disturb:
        if q != p:
            n_new = func(*q)
            s = sensitivity(p, q, n, n_new)
            # print(p, "->", q, "| N:", n, "->", n_new, "| S:", s)
            cur_max = max(cur_max, s)
    return cur_max


def task_7_2_1():
    jumps = []
    print("a | b | c | N | N(c_new)")
    for b in (7, 11, 13, 17):
        for a in (2, 3, 5):
            for c in range(b):
                c_new = (c + 1) % b
                n = count_iter(a, b, c)
                n_new = count_naive(a, b, c_new)
                print(a, b, c, n, n_new, sep=" | ")

                if n != n_new and len(jumps) < 3:
                    jumps.append((a, b, c, n, n_new))
    print("Пример 3 скачкообразных изменений")
    for jump in jumps:
        print(*jump, sep=" | ")


def task_7_2_2():
    print("a | b | c | N |a-1|a+1|b-1|b+1")
    for b in (7, 11, 13, 17):
        for a in (2, 3, 5):
            for c in range(b):
                n = count_iter(a, b, c)

                n_a_plus = count_naive(a + 1, b, c)
                n_a_minus = count_naive(a - 1, b, c)

                n_b_plus = count_naive(a % (b + 1), b + 1, c % (b + 1))
                n_b_minus = count_naive(a % (b - 1), b - 1, c % (b - 1))
                print(a, b, c, n, n_a_minus, n_a_plus, n_b_minus, n_b_plus, sep=" | ")


def task_7_2_3():
    cases = [
        (3, 4, 3),
        (3, 8, 2),
        (3, 5, 4),
        (2, 9, 1),
        (1, 2, 1),
        (0, 2, 0),
        (2, 3, 0),
        (9, 17, 9),
        (1, 15, 1),
        (0, 2, 1),
    ]
    kappa_max = -10
    max_case = None
    print("a | b | c | N | kappa")
    for a, b, c in cases:
        n = count_iter(a, b, c)
        kappa = task_7_kappa(a, b, c, count_naive)
        print(a, b, c, n, kappa, sep=" | ")

        if kappa > kappa_max:
            kappa_max = kappa
            max_case = (a, b, c)

    print(f"Max case: {max_case}, kappa: {kappa_max}")


def task_7_2_4():
    cases = [((2, 7, 3), (2, 7, 4)), ((2, 3, 0), (2, 3, 1)), ((3, 8, 2), (3, 8, 3))]

    print("     p    |     p'    |Np |Np'|S(p,p'-p)")
    for p, p_new in cases:
        n = count_iter(*p)
        n_new = count_iter(*p_new)
        s = sensitivity(p, p_new, n, n_new)
        print(p, p_new, n, n_new, s, sep=" | ")


def task_7_2_5():
    results = {}
    for b in range(2, 52):
        for a in range(b):
            counts = [0] * b
            residue = 1

            for y in range(b):
                counts[residue] += 1
                if y < b - 1:
                    residue = (residue * a) % b

            results[(a, b)] = counts

    def res_n(a, b, c):
        return results[(a, b)][c]

    frequency = {}
    max_kappa = -1
    max_point = None
    stable_point = None
    sensitive = {}

    for b in range(2, 51):
        sensitive_count = 0
        for a in range(b):
            for c in range(b):
                n = res_n(a, b, c)
                frequency[n] = frequency.get(n, 0) + 1

                kappa = task_7_kappa(a, b, c, res_n)

                if kappa > max_kappa:
                    max_kappa = kappa
                    max_point = (a, b, c)

                if b >= 3 and kappa == 0 and stable_point is None:
                    stable_point = (a, b, c)

                if kappa > 0:
                    sensitive_count += 1

        sensitive[b] = sensitive_count / (b * b)

    zero_count = frequency.get(0, 0)
    other_values_count = sum(count for n, count in frequency.items() if n >= 2)

    n_values = sorted(frequency)
    point_counts = [frequency[n] for n in n_values]

    graph.figure(figsize=(6.4, 4.8))
    graph.bar(n_values, point_counts)
    graph.yscale("log")
    graph.xlabel("Число решений N")
    graph.ylabel("Число точек")
    graph.show()

    b_values = sorted(sensitive)
    fractions = [sensitive[b] for b in b_values]

    graph.figure(figsize=(6.4, 4.8))
    graph.plot(b_values, fractions)
    graph.xlabel("b")
    graph.ylabel("Доля точек с изменением N")
    graph.show()

    graph.show()

    print(
        zero_count,
        other_values_count,
        (max_point, max_kappa),
        stable_point,
        frequency,
        sensitive,
    )


def gen_new_y_values(b: int) -> set[int]:
    k = 500
    return {i * (b - 1) // (k - 1) for i in range(k)}


def count_new_naive(a: int, b: int, c: int) -> int:
    count = 0

    for y in gen_new_y_values(b):
        residue = 1
        for _ in range(y):
            residue = (residue * a) % b

        if residue == c:
            count += 1

    return count


def count_new_fastpow(a: int, b: int, c: int) -> int:
    count = 0

    for y in gen_new_y_values(b):
        residue = pow(a, y, b)
        if residue == c:
            count += 1

    return count


def count_new_iter(a: int, b: int, c: int) -> int:
    y_new = gen_new_y_values(b)
    count = 0
    residue = 1

    for y in range(b):
        if y in y_new and residue == c:
            count += 1

        if y < b - 1:
            residue = (residue * a) % b

    return count


def task_8_3_1():
    sparse_cases = [
        (0, 1000, 0, 499),
        (1, 1000, 1, 500),
        (2, 1000, 1, 1),
        (2, 10_000, 0, 0),
        (2, 100_000, 1, 1),
        (1, 100_000, 1, 500),
    ]

    print("a |   b  | c |naive|fastp|iter")

    for a, b, c, expected in sparse_cases:
        n_naive = count_new_naive(a, b, c)
        n_fastpow = count_new_fastpow(a, b, c)
        n_iter = count_new_iter(a, b, c)

        assert n_naive == n_fastpow == n_iter == expected
        print(a, b, c, n_naive, n_fastpow, n_iter, sep=" | ")


def task_8_3_2():
    b_values = [10**3, 10**5, 10**7, 10**9, 10**12, 10**15]
    methods = [count_new_naive, count_new_fastpow, count_new_iter]
    last_time = {}

    print("b | count_sp_naive | count_sp_fastpow | count_sp_iter")

    for b in b_values:
        row = [str(b)]

        for method in methods:
            if method is not count_new_fastpow and method in last_time:
                old_b, old_time = last_time[method]
                estimate = old_time * b / old_b

                if estimate > 60:
                    row.append(
                        f"не выполнять, approximately {estimate:.3g}с (по b={old_b})"
                    )
                    continue

            start = perf_counter()
            method(2, b, 1)
            elapsed = perf_counter() - start

            last_time[method] = (b, elapsed)
            row.append(f"{elapsed:.6g}с")

        print(" | ".join(row))


def task_8_3_3():
    print("b | N_new | Число обусловленности")

    for b in (10**6, 10**9, 10**12):
        n = count_new_fastpow(2, b, 1)
        k_num = task_7_kappa(2, b, 1, count_new_fastpow)

        print(b, n, round(k_num, 3), sep=" | ")


def task_8_3_4():
    n = count_new_fastpow(1, 10**12, 1)
    print("Число решений при a=1, b=10**12, c=1:", n)


# task_7_2_5()
if __name__ == "__main__":
    task_6_1()
    task_6_2()
    task_7_2_1()
    task_7_2_2()
    task_7_2_3()
    task_7_2_4()
    task_7_2_5()
    task_8_3_1()
    task_8_3_2()
    task_8_3_3()
    task_8_3_4()
