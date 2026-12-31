"""Independent exact quartic calculation and a polygonal chord stress test.

Map the disk by F(z)=z+t*z^3+t^2*(b*z^5+c*z^(k+1)), then normalize
area. For fixed coefficients and small t, sup|F'-1|<1 implies injectivity.
Two integrations by parts give the boundary energy proportional to
integral Re(dF(z)*conj(dF(w))) / |F(z)-F(w)|^s. The constant cancels
in the disk ratio. We integrate each Taylor coefficient exactly.
"""
from collections import defaultdict
from fractions import Fraction as F
from math import cos, pi, sin
from random import Random


# Keys encode powers of t, z, and v, where w=z*v, |z|=|v|=1.
ONE = {(0, 0, 0): 1}


def multiply(left, right):
    result = defaultdict(int)
    for (i, n, h), a in left.items():
        for (j, m, l), b in right.items():
            if i + j <= 4:
                result[i+j, n+m, h+l] += a*b
    return result


def binomial(increment, exponent):
    power, answer, coefficient = ONE, defaultdict(int, ONE), F(1)
    for i in range(1, 5):
        power = multiply(power, increment)
        coefficient *= (exponent-i+1)/i
        for term, value in power.items():
            answer[term] += coefficient*value
    return answer


def average(left, right, moments, shift):
    """Mean of left*conj(right)*v^shift with normalized gap weight."""
    series = [F(0)]*5
    for (i, n, h), a in left.items():
        for (j, m, l), b in right.items():
            if i+j <= 4 and n == m:
                series[i+j] += a*b*moments[abs(h-l+shift)]
    return {(i, 0, 0): value for i, value in enumerate(series)}


def conformal_check(s, b, c, k):
    derivative_z, derivative_w, chord = {}, {}, {}
    for i, n, coeff in ((1, 2, 1), (2, 4, b), (2, k, c)):
        derivative_z[i, n, 0] = derivative_w[i, n, n] = (n+1)*coeff
        for h in range(n+1):
            chord[i, n, h] = coeff  # (z^(n+1)-w^(n+1))/(z-w)

    # Normalized cosine moments of |1-exp(i*h)|^(-s). Integrating the
    # derivative of sin(h/2)^(1-s)*cos((j-1/2)*h) gives this recurrence.
    moments = [F(1)]
    for j in range(1, 4*k+2):
        moments.append(moments[-1]*(2*j-2+s)/(2*j-s))
    kernel_half = binomial(chord, -s/2)
    left = multiply(ONE | derivative_z, kernel_half)
    right = multiply(ONE | derivative_w, kernel_half)
    fractional = average(left, right, moments, -1)
    fractional = {key: val/moments[1] for key, val in fractional.items()}

    length_half = binomial(derivative_z, F(1, 2))
    length = average(length_half, length_half, moments, 0)
    # Orthogonality in the area integral of |F'|^2 on the unit disk.
    area_change = {(2, 0, 0): 3, (4, 0, 0): 5*b*b+(k+1)*c*c}
    length = multiply(length, binomial(area_change, F(-1, 2)))
    fractional = multiply(fractional, binomial(area_change, (s-2)/2))
    a = s*(s+2)/3
    assert length[0, 0, 0] == fractional[0, 0, 0] == 1
    assert length[2, 0, 0] == F(3, 4)
    for i in range(1, 4):
        assert fractional[i, 0, 0] == a*length[i, 0, 0]
    measured = (fractional[4, 0, 0]-a*length[4, 0, 0])/length[2, 0, 0]**2

    # In polar angle psi=theta+t*sin(2*theta)+O(t^2), the radius is
    # 1+t*cos(2*psi)+t^2*(5/2*sin(2*psi)^2+b*cos(4*psi)+c*cos(k*psi)).
    # Mean and area normalization leave the fourth harmonic b-5/4.
    beta = (s*s-6*s+72)/(16*(12-s))
    K = s*(s+2)*(1-s)*(288+34*s*s-5*s**3)/(144*(4-s)*(12-s))
    # Independent direct angular integral for the quadratic spectral gap.
    # |(1-v^j)/(1-v)|^2=j+2*sum_(l=1)^(j-1) (j-l)*cos(l*h).
    def gap(j):
        disk_ratio = j+2*sum((j-l)*moments[l] for l in range(1, j))
        return (a*(j*j-1)-s*(2-s)*(disk_ratio-1))/2

    loss = F(8, 9)*(gap(4)*(b-F(5, 4)-beta)**2 + gap(k)*c*c)
    assert gap(k) > 0 and measured == K-loss, (s, b, c, k, measured, K-loss)


def chord_checks(rng):
    # Sample the component estimate preceding (22). The constant-speed
    # parametrization is exact on each polygon edge. Directions can reverse.
    # Integrate the unit circle tangent along each edge in parameter space.
    reversed_cases = 0
    for _ in range(600):
        interval = 10**rng.uniform(-5, -0.8)
        start = rng.uniform(-pi, pi)
        disk_error = 10**rng.uniform(-7, -2)
        speed = 1+rng.uniform(-disk_error, disk_error)
        psi = start+interval/2+rng.uniform(-disk_error**0.5, disk_error**0.5)
        normal = complex(cos(psi), sin(psi))
        tangent = 1j*normal
        # Give a short edge an arbitrary direction, even backwards.
        directions = [rng.uniform(-0.3, 0.3), rng.uniform(-pi, pi),
                      rng.uniform(-0.3, 0.3)]
        reversed_cases += cos(directions[1]) < 0
        short = rng.uniform(0.005, 0.12)
        lengths = [interval*(1-short)/2, interval*short, interval*(1-short)/2]
        velocities = [speed*tangent*complex(cos(v), sin(v)) for v in directions]
        chord = sum(v*l for v, l in zip(velocities, lengths))/interval
        saving = interval*(speed-abs(chord))
        variance = sum(l*abs(v-chord)**2 for v, l in zip(velocities, lengths))
        assert abs(variance-saving*(speed+abs(chord))) <= 2e-15*interval
        assert (chord*tangent.conjugate()).real >= 0.5
        radial = (chord*normal.conjugate()).real
        position, error = start, 0
        for v, length in zip(velocities, lengths):
            mid = position+length/2
            displacement = 2*sin(length/2)*complex(-sin(mid), cos(mid))
            error += length*(speed**2+1)-2*(v*displacement.conjugate()).real
            position += length
        angle_bound = disk_error**0.5+interval/2
        charge = saving+interval*(radial**2+angle_bound**2+disk_error**2)
        assert error <= 40*charge + 2e-15*interval
    assert reversed_cases > 200
    return reversed_cases


if __name__ == "__main__":
    rng = Random(101203)
    count = 0
    for s in map(F, ("0.000001", "0.02", "0.2", "0.5", "0.83", "0.999999")):
        beta = (s*s-6*s+72)/(16*(12-s))
        for k in (3, 6, 13):
            for b, c in ((F(5, 4)+beta, 0), (0, 0),
                         (F(rng.randrange(-20, 21), 13), F(rng.choice([-3, 2]), 17))):
                conformal_check(s, b, c, k)
                count += 1
    print(f"{count} exact conformal quartic checks passed")
    print(f"600 polygonal chord checks passed, including {chord_checks(rng)} reversed edges")
