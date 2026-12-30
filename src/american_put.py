
import math


def american_put_binomial(S0, K, r, sigma, T, N):
    """
    Price an American put option using the CRR binomial model.

    Parameters
    ----------
    S0 : float
        Initial share price.
    K : float
        Strike price.
    r : float
        Continuously compounded risk-free interest rate.
    sigma : float
        Annual volatility.
    T : float
        Time to maturity in years.
    N : int
        Number of binomial time steps.

    Returns
    -------
    dict
        Pricing parameters, stock tree, option tree,
        exercise decisions and initial option price.
    """

    # 1. Validate the inputs
    parameters = [S0, K, r, sigma, T]

    if not all(math.isfinite(x) for x in parameters):
        raise ValueError("All financial parameters must be finite.")

    if S0 <= 0 or K <= 0:
        raise ValueError("S0 and K must be positive.")

    if sigma <= 0 or T <= 0:
        raise ValueError("Sigma and T must be positive.")

    if isinstance(N, bool) or not isinstance(N, int) or N < 1:
        raise ValueError("N must be a positive integer.")

    # 2. Calculate CRR parameters
    dt = T / N
    u = math.exp(sigma * math.sqrt(dt))
    d = math.exp(-sigma * math.sqrt(dt))

    p = (math.exp(r * dt) - d) / (u - d)
    q = 1 - p
    discount = math.exp(-r * dt)

    if not (0 < p < 1):
        raise ValueError(
            "Risk-neutral probability is outside (0, 1). "
            "Check the parameters or increase the number of steps."
        )

    # 3. Construct the stock price tree
    stock_tree = []

    for i in range(N + 1):
        level = []

        for j in range(i + 1):
            stock_price = S0 * (u ** j) * (d ** (i - j))
            level.append(stock_price)

        stock_tree.append(level)

    # 4. Calculate the option payoff at maturity
    option_tree = [[] for _ in range(N + 1)]

    option_tree[N] = [
        max(K - stock_price, 0)
        for stock_price in stock_tree[N]
    ]

    # 5. Work backwards through the tree
    decision_tree = [[] for _ in range(N + 1)]
    tolerance = 1e-12

    for i in range(N - 1, -1, -1):
        level_values = []
        level_decisions = []

        for j in range(i + 1):
            exercise_value = max(K - stock_tree[i][j], 0)

            continuation_value = discount * (
                p * option_tree[i + 1][j + 1]
                + q * option_tree[i + 1][j]
            )

            if math.isclose(
                exercise_value,
                continuation_value,
                rel_tol=1e-10,
                abs_tol=tolerance
            ):
                option_value = exercise_value
                decision = "Indifferent"

            elif exercise_value > continuation_value:
                option_value = exercise_value
                decision = "Exercise"

            else:
                option_value = continuation_value
                decision = "Continue"

            level_values.append(option_value)
            level_decisions.append(decision)

        option_tree[i] = level_values
        decision_tree[i] = level_decisions

    # 6. Return the results
    return {
        "price": option_tree[0][0],
        "stock_tree": stock_tree,
        "option_tree": option_tree,
        "decision_tree": decision_tree,
        "dt": dt,
        "u": u,
        "d": d,
        "p": p,
        "q": q,
        "discount": discount
    }


if __name__ == "__main__":

    results = american_put_binomial(
        S0=100,
        K=100,
        r=0.05,
        sigma=0.20,
        T=1,
        N=3
    )

    print("AMERICAN PUT OPTION - CRR BINOMIAL MODEL")
    print("---------------------------------------")
    print(f"Initial option price: {results['price']:.6f}")
    print(f"Time step:            {results['dt']:.6f}")
    print(f"Up factor:            {results['u']:.6f}")
    print(f"Down factor:          {results['d']:.6f}")
    print(f"Risk-neutral p:       {results['p']:.6f}")
    print(f"Risk-neutral q:       {results['q']:.6f}")

    print("\nOption value tree:")
    for i, level in enumerate(results["option_tree"]):
        print(f"Step {i}: {[round(x, 4) for x in level]}")

    print("\nExercise decisions:")
    for i, level in enumerate(results["decision_tree"][:-1]):
        print(f"Step {i}: {level}")
