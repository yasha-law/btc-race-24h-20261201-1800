import json
import sys


# Strategy parameters; values are deliberately grouped for reproducible sweeps.
FAST_EMA = 3
SLOW_EMA = 48
PULLBACK_THRESHOLD = 0.0015
ATR_FLOOR = 0.00008
POSITION_FRACTION = 0.35
STOP_ATR_MULTIPLE = 8
TARGET_ATR_MULTIPLE = 10
MAX_HOLD = 1440

# Optional entry/exit variants, enabled explicitly by the staged sweep.
TREND_BREAK_EXIT = False
RSI_ENTRY_MAX = 0                 # 0 disables the RSI filter
VOLATILITY_CAP = 0.0              # 0 disables the ATR/price cap
TRAILING_STOP_ATR = 0.0           # 0 disables the trailing stop


class Bot:
    def __init__(self):
        self.fast = self.slow = None
        self.atr = None
        self.prev = None
        self.count = 0
        self.held = False
        self.entry = self.entry_atr = 0.0
        self.age = 0
        self.pending = None
        self.n = 0
        self.closes = []
        self.high_since_entry = 0.0

    def batch(self, m):
        # The preceding decision's outcome arrives before the current decision.
        for fill in m["fills"]:
            if self.pending and fill["client_id"] == self.pending:
                action = self.pending.split("-")[0]
                self.pending = None
                if fill["status"] == "filled":
                    self.held = action == "buy"
                    if self.held:
                        self.entry = int(fill["price"]) / 100000
                        self.entry_atr = max(self.atr or 0.0, self.entry * ATR_FLOOR)
                        self.age = 0
                        self.high_since_entry = self.entry
        if not m["bars"]:
            return []
        b = m["bars"][0]
        c, h, l = (int(b[k]) / 100000 for k in ("c", "h", "l"))
        prev = self.prev if self.prev is not None else c
        tr = max(h-l, abs(h-prev), abs(l-prev))
        self.atr = tr if self.atr is None else (13*self.atr+tr)/14
        self.prev = c
        self.fast = c if self.fast is None else self.fast + 2/(FAST_EMA+1)*(c-self.fast)
        self.slow = c if self.slow is None else self.slow + 2/(SLOW_EMA+1)*(c-self.slow)
        self.count += 1
        self.closes.append(c)
        if len(self.closes) > 15:
            self.closes.pop(0)
        if self.pending:
            return []
        pos = m["account"]["positions"]
        if self.held and pos:
            self.age += 1
            self.high_since_entry = max(self.high_since_entry, c)
            stop = self.entry-STOP_ATR_MULTIPLE*self.entry_atr
            if TRAILING_STOP_ATR > 0:
                stop = max(stop, self.high_since_entry-TRAILING_STOP_ATR*self.entry_atr)
            trend_break = TREND_BREAK_EXIT and c < self.slow
            if c <= stop or c >= self.entry+TARGET_ATR_MULTIPLE*self.entry_atr or self.age >= MAX_HOLD or trend_break:
                self.n += 1
                cid = "sell-%d" % self.n
                self.pending = cid
                return [{"side":"sell","client_id":cid,"symbol":"CBBTC","qty":str(int(pos[0]["qty"])),"max_slippage_bps":10000}]
            return []
        if pos or self.count < SLOW_EMA or self.fast <= self.slow or c <= 0:
            return []
        pull = (self.fast-c)/self.fast if self.fast else 1
        rsi_ok = True
        if RSI_ENTRY_MAX > 0 and len(self.closes) >= 15:
            changes = [self.closes[i]-self.closes[i-1] for i in range(len(self.closes)-14, len(self.closes))]
            gains = sum(max(x, 0) for x in changes) / 14
            losses = sum(max(-x, 0) for x in changes) / 14
            rsi = 100.0 if losses == 0 else 100-100/(1+gains/losses)
            rsi_ok = rsi <= RSI_ENTRY_MAX
        vol_ok = VOLATILITY_CAP <= 0 or self.atr/c <= VOLATILITY_CAP
        if 0 <= pull <= PULLBACK_THRESHOLD and self.atr/c >= ATR_FLOOR and rsi_ok and vol_ok:
            cash = int(m["account"]["cash_quote_units"])
            amount = int(cash*POSITION_FRACTION)
            if amount >= 1000000:
                self.n += 1
                cid = "buy-%d" % self.n
                self.pending = cid
                return [{"side":"buy","client_id":cid,"symbol":"CBBTC","notional_quote_units":str(amount),"max_slippage_bps":10000}]
        return []


bot = Bot()
for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "batch":
        print(json.dumps({"type":"reply","seq":msg["seq"],"orders":bot.batch(msg)},separators=(",",":")), flush=True)
    elif msg["type"] == "done":
        break
