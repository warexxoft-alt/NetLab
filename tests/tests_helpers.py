"""Shared numeric helpers for the tests."""
import math

def t_cdf(t, df, n=40000):
    """Student-t CDF at t>0 by Simpson integration of the density (independent of any statistics library)."""
    pdf = lambda x: math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2)) * (1 + x * x / df) ** (-(df + 1) / 2)
    h = t / n
    return 0.5 + h / 3 * (pdf(0) + pdf(t) + sum((4 if i % 2 else 2) * pdf(i * h) for i in range(1, n)))
