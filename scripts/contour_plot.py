import numpy as np
import matplotlib.pyplot as plt

# First integral
def F(x, y):
    return 200*np.log(y) + 150*np.log(x) - 2*x - 4*y

# Required points
points = [
    (75, 100),
    (75, 150),
    (75, 200),
    (75, 250),
    (75, 300)
]

# Calculate C for each point
levels = [F(x, y) for x, y in points]
levels = sorted(levels)

# Grid
x = np.linspace(1, 149, 700)
y = np.linspace(1, 400, 700)

X, Y = np.meshgrid(x, y)
Z = F(X, Y)

# Plot contours
plt.figure(figsize=(8, 6))

CS = plt.contour(X, Y, Z, levels=levels)

plt.clabel(
    CS,
    inline=True,
    fontsize=8,
    fmt=lambda v: f"C={v:.1f}"
)

# Plot the given points
for px, py in points:
    plt.plot(px, py, 'o')
    plt.annotate(
        f"({px},{py})",
        (px, py),
        xytext=(6, 6),
        textcoords="offset points"
    )

plt.xlabel("x")
plt.ylabel("y")
plt.title(
    "Contour curves: "
    "200 ln(y) + 150 ln(x) - 2x - 4y = C"
)

plt.xlim(0, 150)
plt.ylim(0, 400)
plt.grid(True, alpha=0.25)

plt.tight_layout()
plt.show()