class InvestmentOptimizer:
    """Оптимизация инвестиционного портфеля методом динамического программирования."""

    # ---------- 1. Одномерное ДП (задача о рюкзаке) ----------
    def max_profit_1d(self, stocks, budget):
        """stocks: список (стоимость, прибыль); budget: бюджет.
        Возвращает (максимальная прибыль, список индексов выбранных акций)."""
        n = len(stocks)
        dp = [0] * (budget + 1)                 
        take = [[False] * (budget + 1) for _ in range(n)]

        for i, (cost, profit) in enumerate(stocks):
            for k in range(budget, cost - 1, -1):   
                if dp[k - cost] + profit > dp[k]:
                    dp[k] = dp[k - cost] + profit
                    take[i][k] = True

        selected, k = [], budget
        for i in range(n - 1, -1, -1):
            if take[i][k]:
                selected.append(i)
                k -= stocks[i][0]
        return dp[budget], selected[::-1]

    # ---------- 2. Двумерное ДП (акции + облигации, ограничение риска) ----------
    def max_profit_2d(self, stocks, bond_rate, total_budget, risk_limit):
        """stocks: [(стоимость, прибыль)]; bond_rate: доходность облигаций (доля);
        risk_limit: максимальная доля (или %) средств в акциях.
        Возвращает (прибыль, сумма в акциях, сумма в облигациях)."""
        limit = risk_limit / 100 if risk_limit > 1 else risk_limit
        max_stocks = int(limit * total_budget)   

        n = len(stocks)
        dp = [[0] * (max_stocks + 1) for _ in range(n + 1)]
        take = [[False] * (max_stocks + 1) for _ in range(n)]

        for i, (cost, profit) in enumerate(stocks):
            for j in range(max_stocks, cost - 1, -1):
                if dp[i][j - cost] + profit > dp[i + 1][j]:
                    dp[i + 1][j] = dp[i][j - cost] + profit
                    take[i][j] = True

        best_j, best_profit = 0, -1.0
        for j in range(max_stocks + 1):
            total = dp[n][j] + bond_rate * (total_budget - j)
            if total > best_profit:
                best_profit, best_j = total, j

        selected, j = [], best_j
        for i in range(n - 1, -1, -1):
            if take[i][j]:
                selected.append(i)
                j -= stocks[i][0]
        return best_profit, best_j, total_budget - best_j


    def max_profit_3d(self, assets, bond_rate, total_budget, risk_limit, horizon):
        """assets: [(стоимость, прибыль, срок владения в годах)].
        dp[i][j][t] — макс. прибыль по первым i активам, вложение в рисковые <= j,
        суммарный занятый срок <= t. Облигации приносят bond_rate в год весь горизонт."""
        limit = risk_limit / 100 if risk_limit > 1 else risk_limit
        max_stocks = int(limit * total_budget)
        n = len(assets)

        dp = [[[0] * (horizon + 1) for _ in range(max_stocks + 1)] for _ in range(n + 1)]
        take = [[[False] * (horizon + 1) for _ in range(max_stocks + 1)] for _ in range(n)]

        for i, (cost, profit, years) in enumerate(assets):
            for j in range(max_stocks + 1):
                for t in range(horizon + 1):
                    dp[i + 1][j][t] = dp[i][j][t]
                    if cost <= j and years <= t:
                        cand = dp[i][j - cost][t - years] + profit
                        if cand > dp[i + 1][j][t]:
                            dp[i + 1][j][t] = cand
                            take[i][j][t] = True

        best = (-1.0, 0, 0, [])
        for j in range(max_stocks + 1):
            for t in range(horizon + 1):
                total = dp[n][j][t] + bond_rate * (total_budget - j) * horizon
                if total > best[0]:
                    sel, jj, tt = [], j, t
                    for i in range(n - 1, -1, -1):
                        if take[i][jj][tt]:
                            sel.append(i)
                            jj -= assets[i][0]
                            tt -= assets[i][2]
                    best = (total, j, total_budget - j, sel[::-1])
        return best

    
    def greedy_1d(self, stocks, budget):
        """Жадно берём акции по убыванию прибыль/стоимость (целые акции)."""
        order = sorted(range(len(stocks)),
                       key=lambda i: stocks[i][1] / stocks[i][0], reverse=True)
        profit, cost, selected = 0, 0, []
        for i in order:
            c, p = stocks[i]
            if cost + c <= budget:
                selected.append(i)
                cost += c
                profit += p
        return profit, selected

    
    def plot_profit_vs_budget(self, stocks, max_budget,
                              filename='profit_vs_budget.png'):
        budgets = list(range(0, max_budget + 1, max(1, max_budget // 30)))
        opt = InvestmentOptimizer()
        dp_profit = [opt.max_profit_1d(stocks, b)[0] for b in budgets]
        greedy_profit = [opt.greedy_1d(stocks, b)[0] for b in budgets]

        import matplotlib.pyplot as plt
        plt.figure(figsize=(8, 5))
        plt.plot(budgets, dp_profit, 'o-', label='Динамическое программирование')
        plt.plot(budgets, greedy_profit, 's--', label='Жадный алгоритм')
        plt.xlabel('Бюджет B'); plt.ylabel('Максимальная прибыль')
        plt.title('Зависимость прибыли от бюджета')
        plt.legend(); plt.grid(alpha=0.3); plt.tight_layout()
        plt.savefig(filename, dpi=120); plt.close()


if __name__ == '__main__':
    opt = InvestmentOptimizer()
    stocks = [(100, 10), (200, 30), (150, 20)]
    B, RATE, RISK = 300, 0.05, 0.5

    profit, sel = opt.max_profit_1d(stocks, B)
    print('Одномерное ДП: прибыль', profit,
          '| акции:', [i + 1 for i in sel])

    profit2, s_amt, b_amt = opt.max_profit_2d(stocks, RATE, B, RISK)
    print(f'Двумерное ДП: stocks: {s_amt}, bonds: {b_amt}, profit: {profit2}')

    gp, gsel = opt.greedy_1d(stocks, B)
    print('Жадный: прибыль', gp, '| акции:', [i + 1 for i in gsel])

    assets = [(100, 10, 1), (200, 30, 2), (150, 20, 2)]  
    total, s_amt, b_amt, sel3 = opt.max_profit_3d(assets, RATE, B, RISK, 2)
    print(f'3D ДП (2 года): прибыль {total}, в акции {s_amt}, '
          f'в облигации {b_amt}, акции {[i + 1 for i in sel3]}')

    opt.plot_profit_vs_budget(stocks, 300)
