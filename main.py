import random
import datetime
from collections import deque

class Stock:
    def __init__(self, symbol, initial_price):
        self.symbol = symbol
        self.price = initial_price
        self.history = deque(maxlen=100)  # Store recent prices
        self.history.append(self.price)

    def update_price(self):
        change = random.uniform(-0.05, 0.05)  # Price can fluctuate by +/- 5%
        self.price *= (1 + change)
        self.price = max(1, self.price)  # Price cannot be negative
        self.history.append(self.price)
        return self.price

    def get_recent_prices(self, n=10):
        return list(self.history)[-n:]

class Trader:
    def __init__(self, name, balance, strategy):
        self.name = name
        self.balance = balance
        self.strategy = strategy
        self.holdings = {}  # {symbol: quantity}

    def execute_trade(self, stock, quantity, action):
        cost = stock.price * quantity
        if action == "buy":
            if self.balance >= cost:
                self.balance -= cost
                if stock.symbol in self.holdings:
                    self.holdings[stock.symbol] += quantity
                else:
                    self.holdings[stock.symbol] = quantity
                print(f"{self.name} bought {quantity} shares of {stock.symbol} at {stock.price:.2f}")
                return True
            else:
                print(f"{self.name} cannot afford to buy {quantity} shares of {stock.symbol}")
                return False
        elif action == "sell":
            if stock.symbol in self.holdings and self.holdings[stock.symbol] >= quantity:
                self.balance += cost
                self.holdings[stock.symbol] -= quantity
                if self.holdings[stock.symbol] == 0:
                    del self.holdings[stock.symbol]
                print(f"{self.name} sold {quantity} shares of {stock.symbol} at {stock.price:.2f}")
                return True
            else:
                print(f"{self.name} does not have enough shares of {stock.symbol} to sell")
                return False
        else:
            print("Invalid action")
            return False

    def make_decision(self, stock, market_data):
        return self.strategy(self, stock, market_data)

# Example Strategies
def random_strategy(trader, stock, market_data):
    if random.random() < 0.1:  # 10% chance of trading
        action = random.choice(["buy", "sell"])
        quantity = random.randint(1, 10)
        return action, quantity
    return None, 0

def moving_average_strategy(trader, stock, market_data):
    prices = stock.get_recent_prices(20)
    if len(prices) < 20:
        return None, 0
    
    short_window = prices[-5:]
    long_window = prices

    short_mavg = sum(short_window) / len(short_window)
    long_mavg = sum(long_window) / len(long_window)

    if short_mavg > long_mavg and trader.balance > stock.price * 10:
        return "buy", 10
    elif short_mavg < long_mavg and stock.symbol in trader.holdings and trader.holdings[stock.symbol] >= 10:
        return "sell", 10
    return None, 0

def simulate_trading(stocks, traders, num_days=100):
    market_data = {}
    for day in range(num_days):
        print(f"Day {day + 1}:")
        market_data['day'] = day
        for stock in stocks:
            price = stock.update_price()
            market_data[stock.symbol] = price
            print(f"  {stock.symbol}: {price:.2f}")

            for trader in traders:
                action, quantity = trader.make_decision(stock, market_data)
                if action:
                    trader.execute_trade(stock, quantity, action)

        print("-" * 20)

if __name__ == "__main__":
    # Initialize stocks
    stock1 = Stock("ABC", 100)
    stock2 = Stock("XYZ", 50)
    stocks = [stock1, stock2]

    # Initialize traders
    trader1 = Trader("Alice", 10000, random_strategy)
    trader2 = Trader("Bob", 10000, moving_average_strategy)
    traders = [trader1, trader2]

    # Run the simulation
    simulate_trading(stocks, traders, num_days=30)

    # Print final portfolio values
    print("--- Final Results ---")
    for trader in traders:
        portfolio_value = trader.balance
        for symbol, quantity in trader.holdings.items():
            stock = next(s for s in stocks if s.symbol == symbol)
            portfolio_value += stock.price * quantity
        print(f"{trader.name}'s portfolio value: {portfolio_value:.2f}")